"""Set up and start a Learning Agent's DevRoot (LA-DES-0010 to LA-DES-0013).

Commands:
- `create`: make a directory a DevRoot. Writes `AGENTS.md`, `CLAUDE.md`, `policy-council.md`,
  `policy-council.yaml`, `.env.local.example`, `.gitignore` and a `Makefile` from the templates in
  `.policy-council/devroot/`, then clones the framework, public and private repositories into
  `repos/`. Existing files and clones are left alone unless `--force` is given for files. Options
  that aren't given are asked for when run in a terminal.
- `launch`: start the DevRoot's Primary Agent, from the DevRoot. Run by its `make agent`.
- `community`: start the Community Jefferson that sets up a DevRoot, from the DevRoot. Run by its
  `make setup` (LA-DES-0014).

Needs PyYAML, so it runs in policy-council's environment.
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / ".policy-council" / "devroot"
DEFAULT_FRAMEWORK = "https://github.com/dylrei/policy-council"
PRIMARY = re.compile(r"^Primary Agent:\s*`?([A-Za-z0-9]+)`?\s*$", re.MULTILINE)
TOOLS = ("claude", "vibe")
# Template file, and the name it's written under in the DevRoot.
FILES = {
    "AGENTS.md": "AGENTS.md",
    "CLAUDE.md": "CLAUDE.md",
    "policy-council.md": "policy-council.md",
    "Makefile": "Makefile",
    "gitignore": ".gitignore",
}


def load_module(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


settings = load_module("council_settings")


def app_name(owner: str, agent: str) -> str:
    """A GitHub App's name in the settings: `<owner-account>-<agent>` (LA-DES-0013)."""
    return f"{owner}-{agent}".lower()


def key_variable(app: str) -> str:
    """The variable that holds an app's key path, e.g. DYLREI_JEFFERSON_GITHUB_APP_KEY."""
    return re.sub(r"[^A-Z0-9]+", "_", app.upper()) + "_GITHUB_APP_KEY"


def build_settings(options: argparse.Namespace) -> dict:
    """The DevRoot's `policy-council.yaml`, as data; validated before it's written."""
    owner = settings.slug(options.public).split("/")[0]
    app = app_name(owner, options.agent)
    data = {
        "agents": {
            options.agent: {
                "affiliation": "OWNED",
                "repositories": {
                    "public": {"url": options.public, "github_app": app},
                    "private": {"url": options.private, "github_app": app},
                },
            }
        },
        "primary_agent": options.agent,
        "framework_repository": {"url": options.framework},
        "github_apps": {
            app: {
                "app_id": int(options.app_id),
                "installation_id": int(options.installation_id),
                "login": options.login,
                "user_id": int(options.user_id),
                "private_key_path_env": key_variable(app),
            }
        },
    }
    return settings.validate(data)


def env_example(data: dict) -> str:
    """`.env.local.example`: every variable the settings name, and the local defaults."""
    lines = [
        "# Copy to .env.local and fill in. .env.local is never committed (LA-REQ-0007).",
        "# Paths to private keys, never the keys themselves:",
    ]
    for name, app in data["github_apps"].items():
        lines.append(f"# {name}: the GitHub App's private key")
        lines.append(f"{app['private_key_path_env']}=")
    lines += ["# The tool `make agent` starts: claude or vibe.", "TOOL=claude"]
    return "\n".join(lines) + "\n"


def write(path: Path, text: str, force: bool) -> str:
    if path.exists() and not force:
        return f"kept {path.name} (exists)"
    path.write_text(text, encoding="utf-8")
    return f"wrote {path.name}"


def read_env_file(path: Path) -> dict[str, str]:
    """Plain KEY=value lines from a file like `.env.local`."""
    if not path.is_file():
        return {}
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip("'\"")
    return values


def identity_git_config(framework: Path) -> list[tuple[str, str]]:
    """Git settings that get tokens from the agent's app, one repository at a time (LA-REQ-0010)."""
    helper = (
        f'!uv run --quiet --project "{framework}" python '
        f'"{framework / "scripts" / "agent_identity.py"}" credential'
    )
    return [
        ("credential.https://github.com.helper", ""),
        ("credential.https://github.com.helper", helper),
        ("credential.https://github.com.useHttpPath", "true"),
        ("url.https://github.com/.insteadOf", "git@github.com:"),
        ("url.https://github.com/.insteadOf", "ssh://git@github.com/"),
    ]


def git_config_env(
    pairs: list[tuple[str, str]], environ: dict[str, str]
) -> dict[str, str]:
    """Add git settings to an environment, after any it already has."""
    env = dict(environ)
    start = int(env.get("GIT_CONFIG_COUNT", "0") or 0)
    for offset, (key, value) in enumerate(pairs):
        env[f"GIT_CONFIG_KEY_{start + offset}"] = key
        env[f"GIT_CONFIG_VALUE_{start + offset}"] = value
    env["GIT_CONFIG_COUNT"] = str(start + len(pairs))
    return env


def clone(url: str, target: Path, env: dict[str, str]) -> str:
    if target.exists():
        return f"kept {target} (exists)"
    target.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["git", "clone", "--quiet", url, str(target)],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"couldn't clone {url} into {target}: {result.stderr.strip()}"
        )
    return f"cloned {url} into {target}"


def create(options: argparse.Namespace) -> list[str]:
    """Make options.dev_root a DevRoot; returns what was done."""
    root = Path(options.dev_root).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    data = build_settings(options)
    import yaml

    values = {
        "agent": options.agent,
        "agent_title": options.agent.capitalize(),
        "framework_url": options.framework,
    }
    done = []
    for template, name in FILES.items():
        text = Template((TEMPLATES / template).read_text(encoding="utf-8"))
        done.append(write(root / name, text.safe_substitute(values), options.force))
    header = "# Settings for this council's scripts. Never secrets, only their variables' names.\n"
    text = header + yaml.safe_dump(data, sort_keys=False)
    done.append(write(root / settings.FILE, text, options.force))
    done.append(write(root / ".env.local.example", env_example(data), options.force))

    repos = root / "repos"
    public_env = {key: value for key, value in os.environ.items()}
    done.append(clone(options.framework, repos / "framework", public_env))
    done.append(clone(options.public, repos / "public", public_env))
    # The private repository needs the agent's app: its key path comes from .env.local.
    private_env = {
        **os.environ,
        **read_env_file(root / ".env.local"),
        "POLICY_COUNCIL_AGENT": options.agent,
        settings.SETTINGS_VARIABLE: str(root / settings.FILE),
    }
    private_env = git_config_env(identity_git_config(repos / "framework"), private_env)
    try:
        done.append(clone(options.private, repos / "private", private_env))
    except RuntimeError as error:
        variables = ", ".join(
            app["private_key_path_env"] for app in data["github_apps"].values()
        )
        raise RuntimeError(
            f"{error}\nThe other files and clones are in place. Check that the app is installed on "
            f"the private repository and that .env.local sets {variables}, then run this again."
        ) from error
    return done


# --- launch -------------------------------------------------------------------------------


def primary_agent(root: Path, data: dict) -> tuple[str, list[str]]:
    """The Primary Agent, with policy-council.md authoritative (LA-REQ-0012), and any warnings."""
    path = root / "policy-council.md"
    named = PRIMARY.findall(path.read_text(encoding="utf-8")) if path.is_file() else []
    from_yaml = str(data["primary_agent"]).lower()
    if len(named) != 1:
        raise RuntimeError("policy-council.md must name exactly one Primary Agent")
    agent = named[0].lower()
    warnings = []
    if agent != from_yaml:
        warnings.append(
            f"policy-council.md names {agent} as Primary Agent and policy-council.yaml names "
            f"{from_yaml}; using {agent}, since policy-council.md is authoritative"
        )
    return agent, warnings


def profile(root: Path, agent: str) -> Path:
    """The agent's profile: from its public repository once it's there, else from the framework."""
    public = root / "repos" / "public" / "PROFILE.md"
    if public.is_file():
        return public
    folder = root / "repos" / "framework" / ".policy-council" / agent
    for path in sorted(folder.glob("*.md")) if folder.is_dir() else []:
        if path.stem.lower() == agent:
            return path
    raise RuntimeError(f"no profile for {agent} in repos/public or repos/framework")


def launch_environment(
    root: Path, agent: str, data: dict, environ: dict
) -> dict[str, str]:
    """The session's environment: the agent's GitHub identity, and the DevRoot's settings."""
    env = {**environ, **read_env_file(root / ".env.local")}
    env["POLICY_COUNCIL_AGENT"] = agent
    env[settings.SETTINGS_VARIABLE] = str(root / settings.FILE)
    apps = [
        repository["github_app"]
        for repository in settings.repositories(data, agent).values()
        if repository.get("github_app")
    ]
    if not apps:
        return env
    app = data["github_apps"][apps[0]]
    email = f"{app['user_id']}+{app['login']}@users.noreply.github.com"
    for role in ("AUTHOR", "COMMITTER"):
        env[f"GIT_{role}_NAME"] = str(app["login"])
        env[f"GIT_{role}_EMAIL"] = email
    # Plain `gh` fails instead of using the owner's login; agents use scripts/agent-gh.
    env["GH_TOKEN"] = "use-scripts/agent-gh"
    return git_config_env(identity_git_config(root / "repos" / "framework"), env)


def launch_command(root: Path, agent: str, tool: str, env: dict[str, str]) -> list[str]:
    framework = root / "repos" / "framework"
    if tool == "vibe":
        # Mistral Vibe has no documented option for adding to its system prompt yet.
        return ["vibe", "--trust", "--agent", "accept-edits"]
    prompt = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (framework / ".policy-council" / "CORE.md", profile(root, agent))
    )
    command = ["claude", "--permission-mode", "acceptEdits"]
    base = env.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    grant = Path(base) / "policy-council" / agent / "claude-settings.json"
    if grant.is_file():
        command += ["--setting-sources", "project,local", "--settings", str(grant)]
    return command + ["--append-system-prompt", prompt]


def community_command(root: Path, tool: str, agent: str = "jefferson") -> list[str]:
    """The command that starts a Community agent, e.g. the Community Jefferson that sets up a
    DevRoot (LA-DES-0014): the framework's core and the profile from its public repository."""
    if tool == "vibe":
        # Mistral Vibe has no documented option for adding to its system prompt yet.
        return ["vibe", "--trust", "--agent", "accept-edits"]
    profile_path = root / "repos" / "community" / agent / "PROFILE.md"
    if not profile_path.is_file():
        raise RuntimeError(
            f"no profile for the community {agent}: repos/community/{agent}/PROFILE.md is missing"
        )
    core = root / "repos" / "framework" / ".policy-council" / "CORE.md"
    prompt = "\n".join(
        path.read_text(encoding="utf-8") for path in (core, profile_path)
    )
    return [
        "claude",
        "--permission-mode",
        "acceptEdits",
        "--append-system-prompt",
        prompt,
    ]


def community_environment(
    environ: dict[str, str], agent: str = "jefferson"
) -> dict[str, str]:
    """A Community agent is read-only (LA-DES-0019): it has no GitHub identity, and doesn't use
    the person's credentials or `gh` login."""
    env = git_config_env([("credential.https://github.com.helper", "")], environ)
    env["POLICY_COUNCIL_AGENT"] = agent
    env["GH_TOKEN"] = "community-agents-are-read-only"
    return env


def community(options: argparse.Namespace) -> int:
    root = Path.cwd().resolve()
    tool = options.tool or "claude"
    command = community_command(root, tool)
    os.execvpe(command[0], command, community_environment(dict(os.environ)))
    return 0  # not reached


def launch(options: argparse.Namespace) -> int:
    root = Path.cwd().resolve()
    path = root / settings.FILE
    if not path.is_file():
        raise RuntimeError(f"no {settings.FILE} here; run make agent from the DevRoot")
    data = settings.load(path)
    agent, warnings = primary_agent(root, data)
    for warning in warnings:
        print(f"devroot: {warning}", file=sys.stderr)
    env = launch_environment(root, agent, data, dict(os.environ))
    tool = options.tool or env.get("TOOL") or "claude"
    if tool not in TOOLS:
        raise RuntimeError(f"TOOL must be one of {', '.join(TOOLS)}, not {tool}")
    identity = root / "repos" / "framework" / "scripts" / "agent_identity.py"
    subprocess.run([sys.executable, str(identity), "check"], env=env, check=True)
    command = launch_command(root, agent, tool, env)
    os.execvpe(command[0], command, env)
    return 0  # not reached


# --- command line -------------------------------------------------------------------------


def existing_identity(agent: str) -> dict[str, str]:
    """An agent's app identifiers from policy-council's own `github-app.env`, as defaults."""
    path = ROOT / ".policy-council" / agent / "github-app.env"
    return read_env_file(path)


QUESTIONS = (
    ("agent", "Agent's name"),
    ("public", "Public repository URL"),
    ("private", "Private repository URL"),
    ("dev_root", "DevRoot directory (DEV_ROOT)"),
    ("framework", "Framework repository URL"),
    ("app_id", "GitHub App ID"),
    ("installation_id", "GitHub App installation ID"),
    ("login", "GitHub App's bot login"),
    ("user_id", "GitHub App's bot user ID"),
)


def complete(options: argparse.Namespace, interactive: bool) -> argparse.Namespace:
    """Fill in defaults, and ask for what's still missing when run in a terminal."""
    if options.agent:
        options.agent = options.agent.lower()
        known = existing_identity(options.agent)
        options.app_id = options.app_id or known.get("GITHUB_APP_ID")
        options.installation_id = options.installation_id or known.get(
            "GITHUB_APP_INSTALLATION_ID"
        )
        options.login = options.login or known.get("GITHUB_APP_LOGIN")
        options.user_id = options.user_id or known.get("GITHUB_APP_USER_ID")
    options.framework = options.framework or DEFAULT_FRAMEWORK
    for name, question in QUESTIONS:
        if not getattr(options, name):
            if not interactive:
                raise RuntimeError(f"missing --{name.replace('_', '-')}")
            setattr(options, name, input(f"{question}: ").strip())
            if name == "agent":
                return complete(options, interactive)
    return options


def parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="devroot.py")
    commands = parser.add_subparsers(dest="command", required=True)
    create_parser = commands.add_parser("create", help="make a directory a DevRoot")
    for name, question in QUESTIONS:
        create_parser.add_argument(f"--{name.replace('_', '-')}", help=question)
    create_parser.add_argument(
        "--force", action="store_true", help="overwrite existing files"
    )
    launch_parser = commands.add_parser("launch", help="start the Primary Agent")
    launch_parser.add_argument("--tool", choices=TOOLS)
    community_parser = commands.add_parser(
        "community", help="start the Community Jefferson that sets up a DevRoot"
    )
    community_parser.add_argument("--tool", choices=TOOLS)
    return parser


def main(argv: list[str]) -> int:
    options = parser().parse_args(argv)
    try:
        if options.command == "create":
            options = complete(options, sys.stdin.isatty())
            for line in create(options):
                print(f"devroot: {line}")
            return 0
        if options.command == "community":
            return community(options)
        return launch(options)
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        print(f"devroot: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
