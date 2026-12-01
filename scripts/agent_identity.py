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

Uses only the standard library and `openssl`, so it runs outside the project environment.
"""

from __future__ import annotations

import base64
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
# What agents may do with `gh`. Merging is the owner's (PC-REQ-0002), so it isn't here.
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


def run_gh(args: list[str]) -> int:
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
