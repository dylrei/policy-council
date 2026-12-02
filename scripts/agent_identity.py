"""Act on GitHub as a council agent, through the agent's own GitHub App (PC-DES-0034, PC-DES-0035).

The agent is named by `POLICY_COUNCIL_AGENT`, which the launch targets set. The app's identifiers,
which aren't secret, are in `.policy-council/<agent>/github-app.env`. Its private key stays outside
the repository, in `~/.config/policy-council/<agent>/github-app.pem` (or under `XDG_CONFIG_HOME`).
The key signs a request for an installation token, which lasts an hour and is limited to this
repository's contents and pull requests. A new token is made each time one is needed, and is passed
only to `git` or `gh`.

Commands:
- `check`: check that the agent's identifiers and key are in place (run by the launch targets).
- `credential get`: a git credential helper for github.com.
- `gh <arguments>`: run the GitHub CLI as the agent, for the subcommands in `GH_ALLOWED` only.
- `gh pr merge <number> --model "<Model>/<version>"`: merge a pull request, for the Primary Agent
  only, and only one it opened whose latest commit a code owner has approved and that GitHub would
  merge without a bypass (PC-DES-0042). The merge commit ends with the agent's attribution line,
  naming the model given (PC-DES-0037).

Uses only the standard library and `openssl`, so it runs outside the project environment.
"""

from __future__ import annotations

import base64
import importlib.util
import json
import os
import ssl
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.github.com"
# The system's certificate authorities, for a Python that has none of its own (as on macOS).
SYSTEM_CERTIFICATES = Path("/etc/ssl/cert.pem")
KEYS = ("GITHUB_APP_ID", "GITHUB_APP_INSTALLATION_ID", "GITHUB_APP_LOGIN")
KEYS += ("GITHUB_APP_USER_ID", "GITHUB_REPOSITORY")
PERMISSIONS = {"contents": "write", "pull_requests": "write"}
# What agents may do with `gh`. Merging is handled apart, for the Primary Agent (PC-REQ-0012).
GH_ALLOWED = {
    ("pr", verb) for verb in ("checks", "create", "diff", "edit", "list", "view")
}


def agent_name() -> str:
    name = os.environ.get("POLICY_COUNCIL_AGENT", "").lower()
    if not name.isalnum():
        raise RuntimeError("POLICY_COUNCIL_AGENT doesn't name an agent")
    return name


def config(agent: str, root: Path = ROOT) -> dict[str, str]:
    """The app's identifiers, from the agent's `github-app.env`."""
    path = root / ".policy-council" / agent / "github-app.env"
    if not path.is_file():
        raise RuntimeError(f"no {path.relative_to(root)}")
    lines = path.read_text(encoding="utf-8").splitlines()
    values = dict(
        line.split("=", 1) for line in lines if "=" in line and not line.startswith("#")
    )
    missing = [key for key in KEYS if not values.get(key)]
    if missing:
        raise RuntimeError(f"{path.relative_to(root)} doesn't set {', '.join(missing)}")
    return values


def key_path(agent: str) -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "policy-council" / agent / "github-app.pem"


def check_key(agent: str) -> Path:
    """The private key's path, if only its owner can read it."""
    path = key_path(agent)
    if not path.is_file():
        raise RuntimeError(f"no private key at {path}")
    if path.stat().st_mode & 0o077:
        raise RuntimeError(f"{path} is readable by others; run: chmod 600 {path}")
    return path


def encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def app_jwt(app_id: str, key: Path, now: int) -> str:
    """A JSON Web Token that authenticates as the app, for under ten minutes."""
    claims = {"iat": now - 60, "exp": now + 540, "iss": app_id}
    parts = ({"alg": "RS256", "typ": "JWT"}, claims)
    unsigned = ".".join(encode(json.dumps(part).encode()) for part in parts)
    signature = subprocess.run(
        ["openssl", "dgst", "-sha256", "-sign", str(key)],
        input=unsigned.encode(),
        capture_output=True,
        check=True,
    ).stdout
    return f"{unsigned}.{encode(signature)}"


def tls_context() -> ssl.SSLContext:
    """Verify servers against Python's certificate authorities, and the system's if present."""
    context = ssl.create_default_context()
    if SYSTEM_CERTIFICATES.is_file():
        context.load_verify_locations(SYSTEM_CERTIFICATES)
    return context


def installation_token(agent: str, root: Path = ROOT) -> str:
    """A new installation token, limited to this repository and PERMISSIONS."""
    values = config(agent, root)
    jwt = app_jwt(values["GITHUB_APP_ID"], check_key(agent), int(time.time()))
    body = {
        "repositories": [values["GITHUB_REPOSITORY"].split("/")[1]],
        "permissions": PERMISSIONS,
    }
    installation = values["GITHUB_APP_INSTALLATION_ID"]
    request = urllib.request.Request(
        f"{API}/app/installations/{installation}/access_tokens",
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {jwt}",
            "Accept": "application/vnd.github+json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30, context=tls_context()) as response:
        return json.load(response)["token"]


def credential(operation: str, request: str) -> str:
    """Answer a git credential request; only `get`, and only for github.com over HTTPS."""
    fields = dict(line.split("=", 1) for line in request.splitlines() if "=" in line)
    if operation != "get":
        return ""
    if fields.get("protocol") != "https" or fields.get("host") != "github.com":
        return ""
    return f"username=x-access-token\npassword={installation_token(agent_name())}\n"


def primary_agent(root: Path = ROOT) -> str:
    """The repository's Primary Agent, from `policy-council.env`, or an empty string."""
    path = root / "policy-council.env"
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    values = [
        line.split("=", 1)[1] for line in lines if line.startswith("PRIMARY_AGENT=")
    ]
    return values[-1].strip().lower() if values else ""


def api_get(path: str, token: str) -> object:
    request = urllib.request.Request(
        f"{API}{path}",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(request, timeout=30, context=tls_context()) as response:
        return json.load(response)


def merge_refusal(pull: dict, reviews: list[dict], login: str) -> str | None:
    """Why the Primary Agent may not merge this pull request, if it may not."""
    head = pull["head"]["sha"]
    if pull["state"] != "open":
        return "it isn't open"
    if pull["user"]["login"] != login:
        return f"it was opened by {pull['user']['login']}, not {login}"
    if pull["base"]["ref"] != "main":
        return "it doesn't merge into main"
    if pull.get("mergeable_state") != "clean":
        state = pull.get("mergeable_state")
        return f"GitHub doesn't show it ready to merge (state: {state})"
    approved = [
        review
        for review in reviews
        if review["state"] == "APPROVED"
        and review["commit_id"] == head
        and review["user"]["login"] != login
    ]
    if not approved:
        return "no approval covers its latest commit"
    return None


def attribution_line(agent: str, model: str) -> str:
    """The attribution line for a commit the agent makes, as the commit hook checks it."""
    spec = importlib.util.spec_from_file_location(
        "agent_attribution", ROOT / "scripts" / "agent_attribution.py"
    )
    attribution = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(attribution)
    line = f"{attribution.TRAILER}: {agent.capitalize()}/{attribution.agent_version()}; {model}"
    if not attribution.VALUE.fullmatch(line.split(": ", 1)[1]):
        raise RuntimeError(
            f'give the model as --model "<Model>/<version>", not {model!r}'
        )
    return line


def merge(args: list[str]) -> int:
    """Merge one of the Primary Agent's own pull requests, once approved (PC-DES-0042)."""
    usage = 'usage: agent-gh pr merge <number> --model "<Model>/<version>"'
    if len(args) != 3 or not args[0].isdigit() or args[1] != "--model":
        raise RuntimeError(usage)
    agent = agent_name()
    if agent != primary_agent():
        raise RuntimeError(f"only the Primary Agent merges, and {agent} isn't it")
    values = config(agent)
    repository, login = values["GITHUB_REPOSITORY"], values["GITHUB_APP_LOGIN"]
    token = installation_token(agent)
    pull = api_get(f"/repos/{repository}/pulls/{args[0]}", token)
    reviews = api_get(
        f"/repos/{repository}/pulls/{args[0]}/reviews?per_page=100", token
    )
    refusal = merge_refusal(pull, reviews, login)
    if refusal:
        raise RuntimeError(f"won't merge #{args[0]}: {refusal}")
    # GitHub's default merge commit message, with the attribution line added (PC-DES-0037).
    body = f"{pull['title']}\n\n{attribution_line(agent, args[2])}"
    command = ["gh", "pr", "merge", args[0], "--merge", "--body", body]
    command += ["--match-head-commit", pull["head"]["sha"]]
    env = {**os.environ, "GH_TOKEN": token, "GH_REPO": repository}
    return subprocess.run(command, env=env, check=False).returncode


def run_gh(args: list[str]) -> int:
    if tuple(args[:2]) == ("pr", "merge"):
        return merge(args[2:])
    if tuple(args[:2]) not in GH_ALLOWED:
        allowed = ", ".join(sorted(" ".join(command) for command in GH_ALLOWED))
        raise RuntimeError(f"agents may run only: {allowed}")
    agent = agent_name()
    repository = config(agent)["GITHUB_REPOSITORY"]
    env = {**os.environ, "GH_TOKEN": installation_token(agent), "GH_REPO": repository}
    return subprocess.run(["gh", *args], env=env, check=False).returncode


def main(argv: list[str]) -> int:
    try:
        if argv == ["check"]:
            agent = agent_name()
            config(agent)
            check_key(agent)
            print(f"agent-identity: {agent} acts on GitHub as its own app")
            return 0
        if len(argv) == 2 and argv[0] == "credential":
            print(credential(argv[1], sys.stdin.read()), end="")
            return 0
        if argv[:1] == ["gh"]:
            return run_gh(argv[1:])
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        # Never prints the key or a token: errors hold only paths, statuses and messages.
        print(f"agent-identity: {error}", file=sys.stderr)
        return 1
    print("usage: agent_identity.py check | credential get | gh <arguments>")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
