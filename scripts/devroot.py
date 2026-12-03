"""Configure and start a DevRoot's agents (LA-DES-0014 to LA-DES-0021).

Run from the DevRoot, through its framework clone. A DevRoot is first bootstrapped with
policy-council's `make bootstrap-devroot` (`scripts/bootstrap_devroot.py`). Commands:

- `community`: start the Community Jefferson that sets up the DevRoot. Run by `make setup`.
- `configured`: show the Primary Agent's settings already given in the environment or the
  DevRoot's `.env` and `.env.local`, which aren't secret, so the Community Jefferson can confirm
  them with the person (LA-DES-0022).
- `configure`: run by the Community Jefferson with the person's answers. Writes
  `policy-council.yaml`, the Primary Agent in `policy-council.md` and `.env.local.example`, then
  clones the Primary Agent's repositories into `repos/primary/` with its GitHub App.
- `launch`: start the Primary Agent. Run by `make agent`.

Needs PyYAML and python-dotenv, so it runs in the framework's environment.
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRIMARY = re.compile(r"^Primary Agent:\s*`?([A-Za-z0-9]+)`?\s*$", re.MULTILINE)
NO_PRIMARY = re.compile(
    r"^No Primary Agent has been chosen yet\..*?(?:\n\n|\Z)", re.MULTILINE | re.DOTALL
)
TOOLS = ("claude", "vibe")
ENV_FILES = (".env", ".env.local")
COMMUNITY_AGENT = "jefferson"
# The Primary Agent's settings that may be given in the environment (LA-DES-0017), and the
# option each fills in.
PRIMARY_VARIABLES = {
    "POLICY_AGENT_PRIMARY_PUBLIC_URL": "public",
    "POLICY_AGENT_PRIMARY_PRIVATE_URL": "private",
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


def origin(clone: Path) -> str:
    result = subprocess.run(
        ["git", "-C", str(clone), "config", "--get", "remote.origin.url"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"{clone} isn't a clone; was this DevRoot bootstrapped?")
    return result.stdout.strip()


def build_settings(root: Path, options: argparse.Namespace) -> dict:
    """The DevRoot's `policy-council.yaml`, as data; validated before it's written."""
    owner = settings.slug(options.public).split("/")[0]
    app = app_name(owner, options.agent)
    agents = {
        options.agent: {
            "affiliation": "OWNED",
            "repositories": {
                "public": {"url": options.public, "github_app": app},
                "private": {"url": options.private, "github_app": app},
            },
        }
    }
    community = root / "repos" / "community"
    for clone in sorted(community.iterdir()) if community.is_dir() else []:
        # Community agents are read-only, and keyed apart from owned ones (LA-DES-0019).
        agents[clone.name + settings.COMMUNITY_SUFFIX] = {
            "affiliation": "COMMUNITY",
            "repositories": {"public": {"url": origin(clone)}},
        }
    data = {
        "agents": agents,
        "primary_agent": options.agent,
        "framework_repository": {"url": origin(root / "repos" / "framework")},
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


def env_example(data: dict, tool: str) -> str:
    """`.env.local.example`: every variable the settings name, and the local defaults."""
    lines = [
        "# Copy to .env.local and fill in. .env.local is never committed (LA-REQ-0007).",
        "# Paths to private keys, never the keys themselves:",
    ]
    for name, app in data["github_apps"].items():
        lines.append(f"# {name}: the GitHub App's private key")
        lines.append(f"{app['private_key_path_env']}=")
    lines += ["# The tool `make agent` starts: claude or vibe.", f"TOOL={tool}"]
    return "\n".join(lines) + "\n"


def env_files(root: Path) -> dict[str, str]:
    """The values set in the DevRoot's `.env` and `.env.local`, `.env.local` winning
    (LA-DES-0016). Read by scripts only, never into a conversation."""
    from dotenv import dotenv_values

    values: dict[str, str] = {}
    for name in ENV_FILES:
        path = root / name
        if path.is_file():
            values.update({k: v for k, v in dotenv_values(path).items() if v})
    return values


def configured(root: Path, environ: dict[str, str]) -> dict[str, str]:
    """The Primary Agent's settings already given, which aren't secret (LA-DES-0022)."""
    values = {**env_files(root), **{k: v for k, v in environ.items() if v}}
    return {name: values[name] for name in PRIMARY_VARIABLES if values.get(name)}


def name_primary_agent(text: str, agent: str) -> str:
    """policy-council.md, naming agent as the Primary Agent (LA-DES-0012)."""
    line = f"Primary Agent: {agent}\n"
    if PRIMARY.search(text):
        return PRIMARY.sub(line.rstrip("\n"), text)
    if NO_PRIMARY.search(text):
        return NO_PRIMARY.sub(line + "\n", text, count=1)
    return text.rstrip("\n") + "\n\n" + line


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


def configure(
    root: Path, options: argparse.Namespace, environ: dict[str, str]
) -> list[str]:
    """Configure the bootstrapped DevRoot at root for its Primary Agent; returns what was done."""
    import yaml

    for name in ("framework", "community"):
        if not (root / "repos" / name).is_dir():
            raise RuntimeError(f"no repos/{name}; bootstrap the DevRoot first")
    data = build_settings(root, options)
    done = []
    header = "# Settings for this council's scripts. Never secrets, only their variables' names.\n"
    (root / settings.FILE).write_text(
        header + yaml.safe_dump(data, sort_keys=False), encoding="utf-8"
    )
    done.append(f"wrote {settings.FILE}")
    md = root / "policy-council.md"
    md.write_text(
        name_primary_agent(md.read_text(encoding="utf-8"), options.agent),
        encoding="utf-8",
    )
    done.append(f"named {options.agent} as Primary Agent in policy-council.md")
    (root / ".env.local.example").write_text(
        env_example(data, options.tool), encoding="utf-8"
    )
    done.append("wrote .env.local.example")

    # The Primary Agent's repositories are cloned with its app; the key's path comes from the
    # DevRoot's env files. Only this script and git see the key and the tokens.
    env = {
        **env_files(root),
        **environ,
        "POLICY_COUNCIL_AGENT": options.agent,
        settings.SETTINGS_VARIABLE: str(root / settings.FILE),
    }
    env = git_config_env(identity_git_config(root / "repos" / "framework"), env)
    primary = root / "repos" / "primary"
    try:
        for name in ("public", "private"):
            done.append(clone(getattr(options, name), primary / name, env))
    except RuntimeError as error:
        variables = ", ".join(
            app["private_key_path_env"] for app in data["github_apps"].values()
        )
        raise RuntimeError(
            f"{error}\nThe settings are written. Check that the app is installed on both "
            f"repositories and that .env.local sets {variables}, then run this again."
        ) from error
    return done


def complete(
    root: Path, options: argparse.Namespace, environ: dict[str, str]
) -> tuple[argparse.Namespace, list[str]]:
    """Fill in what the person didn't give, and say where it came from. What the person gives
    prevails over the environment (LA-DES-0022); the URLs have no defaults (LA-REQ-0016)."""
    notes = []
    options.agent = (options.agent or "").lower()
    for variable, value in configured(root, environ).items():
        name = PRIMARY_VARIABLES[variable]
        if not getattr(options, name):
            setattr(options, name, value)
            notes.append(f"{name} URL from {variable}: {value}")
    if options.agent:
        known = existing_identity(root, options.agent)
        for name, key in (
            ("app_id", "GITHUB_APP_ID"),
            ("installation_id", "GITHUB_APP_INSTALLATION_ID"),
            ("login", "GITHUB_APP_LOGIN"),
            ("user_id", "GITHUB_APP_USER_ID"),
        ):
            if not getattr(options, name) and known.get(key):
                setattr(options, name, known[key])
                notes.append(
                    f"{name} from the framework's {options.agent}/github-app.env"
                )
    missing = [name for name, _ in QUESTIONS if not getattr(options, name)]
    if missing:
        raise RuntimeError(
            "missing " + ", ".join(f"--{name.replace('_', '-')}" for name in missing)
        )
    return options, notes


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
    public = root / "repos" / "primary" / "public" / "PROFILE.md"
    if public.is_file():
        return public
    folder = root / "repos" / "framework" / ".policy-council" / agent
    for path in sorted(folder.glob("*.md")) if folder.is_dir() else []:
        if path.stem.lower() == agent:
            return path
    raise RuntimeError(
        f"no profile for {agent} in repos/primary/public or repos/framework"
    )


def launch_environment(
    root: Path, agent: str, data: dict, environ: dict
) -> dict[str, str]:
    """The session's environment: the agent's GitHub identity, and the DevRoot's settings."""
    env = {**env_files(root), **environ}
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


def existing_identity(root: Path, agent: str) -> dict[str, str]:
    """An agent's app identifiers from the framework's `github-app.env`, if it has one."""
    from dotenv import dotenv_values

    path = root / "repos" / "framework" / ".policy-council" / agent / "github-app.env"
    return {k: v for k, v in dotenv_values(path).items() if v} if path.is_file() else {}


QUESTIONS = (
    ("agent", "the Primary Agent's name"),
    ("public", "the Primary Agent's public repository URL"),
    ("private", "the Primary Agent's private repository URL"),
    ("app_id", "its GitHub App's ID"),
    ("installation_id", "the app's installation ID"),
    ("login", "the app's bot login"),
    ("user_id", "the app's bot user ID"),
    ("tool", "the tool for the Primary Agent's sessions: claude or vibe"),
)


def parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="devroot.py")
    commands = parser.add_subparsers(dest="command", required=True)
    community_parser = commands.add_parser(
        "community", help="start the Community Jefferson that sets up the DevRoot"
    )
    community_parser.add_argument("--tool", choices=TOOLS)
    commands.add_parser(
        "configured", help="show the Primary Agent's settings already given"
    )
    configure_parser = commands.add_parser(
        "configure", help="configure the DevRoot for its Primary Agent"
    )
    for name, help_text in QUESTIONS:
        kwargs = {"choices": TOOLS} if name == "tool" else {}
        configure_parser.add_argument(
            f"--{name.replace('_', '-')}", help=help_text, **kwargs
        )
    launch_parser = commands.add_parser("launch", help="start the Primary Agent")
    launch_parser.add_argument("--tool", choices=TOOLS)
    return parser


def main(argv: list[str]) -> int:
    options = parser().parse_args(argv)
    root = Path.cwd().resolve()
    environ = dict(os.environ)
    try:
        if options.command == "community":
            return community(options)
        if options.command == "configured":
            values = configured(root, environ)
            for name in PRIMARY_VARIABLES:
                print(f"{name}={values.get(name, '')}")
            return 0
        if options.command == "configure":
            options, notes = complete(root, options, environ)
            for line in notes + configure(root, options, environ):
                print(f"devroot: {line}")
            return 0
        return launch(options)
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        print(f"devroot: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
