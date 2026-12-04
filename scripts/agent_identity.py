"""Act on GitHub as a council agent, through the agent's own GitHub App (PC-DES-0034, PC-DES-0035).

The agent is named by `POLICY_COUNCIL_AGENT`, which the launch targets set. The app's identifiers
aren't secret. Its private key stays outside the repository. The key signs a request for an
installation token, which lasts an hour and is limited to one repository's contents and pull
requests. A new token is made each time one is needed, and is passed only to `git` or `gh`.

Where the settings come from:
- In a council with a `policy-council.yaml` (a DevRoot, LA-DES-0013), found upward from the current
  directory or named by `POLICY_COUNCIL_SETTINGS`: each of the agent's repositories names its GitHub
  App, the app names the environment variable that holds its key's path, and a token is given only
  for a repository listed there. The repository is the one git asks about, or the current clone's
  `origin`.
- Otherwise, as in policy-council itself until it has that file: the app's identifiers are in
  `.policy-council/<agent>/github-app.env`, which names the one repository, and the key is in
  `~/.config/policy-council/<agent>/github-app.pem` (or under `XDG_CONFIG_HOME`).

Commands:
- `check`: check that the agent's identifiers and key are in place (run by the launch targets).
- `credential get`: a git credential helper for github.com.
- `gh <arguments>`: run the GitHub CLI as the agent, for the subcommands in `GH_ALLOWED` only, and
  `gh api`, except for requests that merge a pull request (ADR-DES-0005).
- `gh pr merge <number> --model "<Model>/<version>"`: merge a pull request, for the Primary Agent
  only, and only one it opened, into `main` or an `agent/*` branch, whose latest commit a code
  owner has approved and that GitHub would merge without a bypass (PC-DES-0042, PC-DES-0044). Code
  owners are read from `main`'s CODEOWNERS file. The merge commit ends with the agent's attribution
  line, naming the model given (PC-DES-0037). When GitHub counts the pull request as part of a
  stack and refuses `gh pr merge`, it merges through GitHub's asynchronous REST merge instead, with
  the same message and head commit (PC-DES-0045).

Without a `policy-council.yaml`, it uses only the standard library and `openssl`, so it runs
outside the project environment. With one, it needs PyYAML (`uv run --project <framework>`).
"""

from __future__ import annotations

import base64
import importlib.util
import json
import os
import re
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.github.com"
# The system's certificate authorities, for a Python that has none of its own (as on macOS).
SYSTEM_CERTIFICATES = Path("/etc/ssl/cert.pem")
KEYS = ("GITHUB_APP_ID", "GITHUB_APP_INSTALLATION_ID", "GITHUB_APP_LOGIN")
KEYS += ("GITHUB_APP_USER_ID", "GITHUB_REPOSITORY")
PERMISSIONS = {"contents": "write", "pull_requests": "write"}
# What agents may do with `gh`. Merging is handled apart, for the Primary Agent (PC-REQ-0013).
GH_ALLOWED = {
    ("pr", verb) for verb in ("checks", "create", "diff", "edit", "list", "view")
}
# `gh api` requests that merge, which go only through `pr merge` (ADR-DES-0005): REST's merge
# endpoint, and GraphQL's mutations that merge or turn on auto-merge. The app's own permissions
# and the repository's rules still bound everything else `gh api` can do.
API_MERGE = re.compile(
    r"pulls/\d+/merge|mergePullRequest|enablePullRequestAutoMerge|mergeBranch",
    re.IGNORECASE,
)


def agent_name() -> str:
    name = os.environ.get("POLICY_COUNCIL_AGENT", "").lower()
    if not name.isalnum():
        raise RuntimeError("POLICY_COUNCIL_AGENT doesn't name an agent")
    return name


def settings_module():
    """`scripts/council_settings.py`, loaded from beside this script."""
    spec = importlib.util.spec_from_file_location(
        "council_settings", ROOT / "scripts" / "council_settings.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def council_settings():
    """The settings module and the council's settings, or None without a `policy-council.yaml`."""
    module = settings_module()
    path = module.find()
    return (module, module.load(path)) if path else None


def origin_url() -> str:
    """The current clone's `origin`."""
    result = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError("no repository given, and this isn't a clone with an origin")
    return result.stdout.strip()


def settings_config(
    agent: str, module, data: dict, repository: str | None
) -> dict[str, str]:
    """The identifiers for one of the agent's repositories, from `policy-council.yaml`."""
    settings = module.repository(data, agent, repository or origin_url())
    name = module.slug(settings["url"])
    if not settings.get("github_app"):
        raise RuntimeError(
            f"{name} has no github_app, so it's used without credentials"
        )
    app = data["github_apps"][settings["github_app"]]
    variable = app["private_key_path_env"]
    key = os.environ.get(variable, "")
    if not key:
        raise RuntimeError(
            f"set {variable} to the path of {settings['github_app']}'s private key (.env.local)"
        )
    return {
        "GITHUB_APP_ID": str(app["app_id"]),
        "GITHUB_APP_INSTALLATION_ID": str(app["installation_id"]),
        "GITHUB_APP_LOGIN": str(app["login"]),
        "GITHUB_APP_USER_ID": str(app["user_id"]),
        "GITHUB_REPOSITORY": name,
        "KEY_PATH": key,
    }


def config(
    agent: str, root: Path = ROOT, repository: str | None = None
) -> dict[str, str]:
    """The app's identifiers, from `policy-council.yaml` if there is one, else `github-app.env`."""
    found = council_settings()
    if found:
        return settings_config(agent, *found, repository)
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


def check_key(agent: str, path: str | None = None) -> Path:
    """The private key's path, if only its owner can read it."""
    path = Path(path).expanduser() if path else key_path(agent)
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


def installation_token(
    agent: str, root: Path = ROOT, repository: str | None = None
) -> str:
    """A new installation token, limited to one repository and PERMISSIONS."""
    values = config(agent, root, repository)
    key = check_key(agent, values.get("KEY_PATH"))
    jwt = app_jwt(values["GITHUB_APP_ID"], key, int(time.time()))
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
    agent, path = agent_name(), fields.get("path")
    # Git gives the repository's path when `credential.useHttpPath` is set, as a DevRoot does.
    token = (
        installation_token(agent, repository=path)
        if path
        else installation_token(agent)
    )
    return f"username=x-access-token\npassword={token}\n"


def primary_agent(root: Path = ROOT) -> str:
    """The Primary Agent, from `policy-council.yaml` or `policy-council.env`, or an empty string."""
    found = council_settings()
    if found:
        return str(found[1]["primary_agent"]).lower()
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


def api_send(method: str, path: str, token: str, body: dict) -> tuple[int, object]:
    """A JSON request to GitHub's API, and its status and response."""
    request = urllib.request.Request(
        f"{API}{path}",
        data=json.dumps(body).encode("utf-8"),
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=30, context=tls_context()) as response:
        return response.status, json.load(response)


# GitHub refuses `gh pr merge` for a pull request it counts as part of a stack, and asks for its
# asynchronous REST merge instead (PC-DES-0045).
STACKED = "must be merged using the asynchronous merge REST API"
MERGE_WAIT = 120  # seconds to wait for an asynchronous merge to finish


def merge_async(repository: str, pull: dict, title: str, body: str, token: str) -> int:
    """Merge through GitHub's asynchronous REST merge, with the same commit message and head."""
    number, head = pull["number"], pull["head"]["sha"]
    request = {
        "commit_title": title,
        "commit_message": body,
        "sha": head,
        "merge_method": "merge",
        "merge_action": "direct_merge",
        "bypass_rules": False,
    }
    path = f"/repos/{repository}/pulls/{number}/merge-async"
    _, result = api_send("PUT", path, token, request)
    deadline = time.monotonic() + MERGE_WAIT
    while result.get("status") == "pending" and time.monotonic() < deadline:
        time.sleep(2)
        result = api_get(f"{path}/{result['details']['uuid']}", token)
    state = result.get("status")
    if state == "merged":
        print(f"merged #{number} as {result['details'].get('sha', '')}")
        return 0
    message = (result.get("details") or {}).get("message", "")
    print(f"agent-identity: #{number} not merged ({state}): {message}", file=sys.stderr)
    return 1


# Where GitHub looks for a CODEOWNERS file, in its order.
CODEOWNERS_PATHS = (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS")


def code_owners(text: str) -> set[str]:
    """The users who own every file: those on the last `*` line of a CODEOWNERS file.

    Teams (`@org/team`) and email addresses are left out, so a team's approval doesn't count here.
    """
    owners: set[str] = set()
    for line in text.splitlines():
        fields = line.split("#", 1)[0].split()
        if fields and fields[0] == "*":
            owners = {
                field[1:].lower()
                for field in fields[1:]
                if field.startswith("@") and "/" not in field
            }
    return owners


def merge_refusal(
    pull: dict, reviews: list[dict], login: str, owners: set[str]
) -> str | None:
    """Why the Primary Agent may not merge this pull request, if it may not."""
    head = pull["head"]["sha"]
    base = pull["base"]["ref"]
    if pull["state"] != "open":
        return "it isn't open"
    if pull["user"]["login"] != login:
        return f"it was opened by {pull['user']['login']}, not {login}"
    if base != "main" and not base.startswith("agent/"):
        return f"it merges into {base}, not main or an agent/ branch"
    if pull.get("mergeable_state") != "clean":
        state = pull.get("mergeable_state")
        return f"GitHub doesn't show it ready to merge (state: {state})"
    approved = [
        review
        for review in reviews
        if review["state"] == "APPROVED"
        and review["commit_id"] == head
        and review["user"]["login"] != login
        and review["user"]["login"].lower() in owners
    ]
    if not approved:
        return "no code owner's approval covers its latest commit"
    return None


def main_code_owners(repository: str, token: str) -> set[str]:
    """Code owners from `main`'s CODEOWNERS file, which agents can't change without approval."""
    for path in CODEOWNERS_PATHS:
        try:
            content = api_get(f"/repos/{repository}/contents/{path}?ref=main", token)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                continue
            raise
        return code_owners(base64.b64decode(content["content"]).decode("utf-8"))
    return set()


def attribution_line(agent: str, model: str) -> str:
    """The attribution line for a commit the agent makes, as the commit hook checks it."""
    spec = importlib.util.spec_from_file_location(
        "agent_attribution", ROOT / "scripts" / "agent_attribution.py"
    )
    attribution = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(attribution)
    operator = os.environ.get(attribution.OPERATOR_VARIABLE, "")
    line = attribution.line(agent, attribution.agent_version(), model, operator)
    if not attribution.VALUE.fullmatch(line.split(": ", 1)[1]):
        raise RuntimeError(
            f'give the model as --model "<Model>/<version>", not {model!r}'
        )
    return line


def merge(args: list[str]) -> int:
    """Merge one of the Primary Agent's own approved pull requests (PC-DES-0042, PC-DES-0044)."""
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
    owners = main_code_owners(repository, token)
    refusal = merge_refusal(pull, reviews, login, owners)
    if refusal:
        raise RuntimeError(f"won't merge #{args[0]}: {refusal}")
    # GitHub's default merge commit message, with the attribution line added (PC-DES-0037).
    body = f"{pull['title']}\n\n{attribution_line(agent, args[2])}"
    command = ["gh", "pr", "merge", args[0], "--merge", "--body", body]
    command += ["--match-head-commit", pull["head"]["sha"]]
    env = {**os.environ, "GH_TOKEN": token, "GH_REPO": repository}
    result = subprocess.run(
        command, env=env, check=False, capture_output=True, text=True
    )
    sys.stdout.write(result.stdout or "")
    if result.returncode != 0 and STACKED in (result.stderr or ""):
        # The same conditions already hold; only the way GitHub takes the merge differs.
        source = (
            f"{pull['head']['repo']['full_name'].split('/')[0]}/{pull['head']['ref']}"
        )
        title = f"Merge pull request #{pull['number']} from {source}"
        return merge_async(repository, pull, title, body, token)
    sys.stderr.write(result.stderr or "")
    return result.returncode


def api_refusal(args: list[str]) -> None:
    """Refuse a `gh api` request that would merge, or whose GraphQL query can't be read here."""
    if any(API_MERGE.search(urllib.parse.unquote(arg)) for arg in args):
        raise RuntimeError("gh api doesn't merge; use agent-gh pr merge")
    from_file = [arg for arg in args if arg.startswith("--input") or "=@" in arg]
    if "graphql" in args and from_file:
        raise RuntimeError("give a GraphQL query inline, not from a file")


def run_gh(args: list[str]) -> int:
    if tuple(args[:2]) == ("pr", "merge"):
        return merge(args[2:])
    if args[:1] == ["api"]:
        api_refusal(args[1:])
    elif tuple(args[:2]) not in GH_ALLOWED:
        allowed = ", ".join(
            sorted(" ".join(command) for command in GH_ALLOWED | {("api",)})
        )
        raise RuntimeError(f"agents may run only: {allowed}")
    agent = agent_name()
    repository = config(agent)["GITHUB_REPOSITORY"]
    env = {**os.environ, "GH_TOKEN": installation_token(agent), "GH_REPO": repository}
    return subprocess.run(["gh", *args], env=env, check=False).returncode


def check(agent: str) -> None:
    """Check that the agent's identifiers and keys are in place, for each repository it pushes to."""
    found = council_settings()
    if not found:
        config(agent)
        check_key(agent)
        return
    module, data = found
    for settings in module.repositories(data, agent).values():
        if settings.get("github_app"):
            values = settings_config(agent, module, data, settings["url"])
            check_key(agent, values["KEY_PATH"])


def main(argv: list[str]) -> int:
    try:
        if argv == ["check"]:
            agent = agent_name()
            check(agent)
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
