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
- `advise`: start an agent in Advise mode, or ask it one question (LA-DES-0027). Run by
  `make advise`, which agents may run with a question.
- `diagnose`: check that the DevRoot works (LA-DES-0021). Run by `make diagnose`, which agents may
  run.

Needs PyYAML and python-dotenv, so it runs in the framework's environment.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRIMARY = re.compile(r"^Primary Agent:\s*`?([A-Za-z0-9]+)`?\s*$", re.MULTILINE)
NO_PRIMARY = re.compile(
    r"^No Primary Agent has been chosen yet\..*?(?:\n\n|\Z)", re.MULTILINE | re.DOTALL
)
TOOLS = ("claude", "vibe")
# The GitHub account operating the agent, for its attribution lines (LA-DES-0031).
OPERATOR_VARIABLE = "POLICY_COUNCIL_OPERATOR"
ENV_FILES = (".env", ".env.local")
COMMUNITY_AGENT = "jefferson"
# The Primary Agent's settings that may be given in the environment (LA-DES-0017), and the
# option each fills in.
PRIMARY_VARIABLES = {
    "POLICY_AGENT_PRIMARY_PUBLIC_URL": "public",
    "POLICY_AGENT_PRIMARY_PRIVATE_URL": "private",
}
# The system's certificate authorities, for `gh` inside Claude Code's sandbox on macOS, which
# can't reach the keychain's.
SYSTEM_CERTIFICATES = Path("/etc/ssl/cert.pem")


def load_module(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


settings = load_module("council_settings")
advise = load_module("advise")


def app_name(owner: str, agent: str) -> str:
    """A GitHub App's name in the settings: `<owner-account>-<agent>` (LA-DES-0013)."""
    return f"{owner}-{agent}".lower()


KEY_VARIABLE = "OWNER_GITHUB_APP_KEY"


def key_variable(app: str) -> str:
    """The variable that holds an app's key path: the same in every DevRoot, so
    `.env.local.example` can be a template rather than written per DevRoot."""
    return KEY_VARIABLE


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


def local_agents(root: Path) -> dict:
    """The LOCAL agents already listed in the DevRoot's settings, which configuring keeps, as
    they're listed by hand (LA-DES-0028)."""
    import yaml

    path = root / settings.FILE
    if not path.is_file():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    agents = data.get("agents") if isinstance(data, dict) else None
    return {
        name: agent
        for name, agent in (agents or {}).items()
        if isinstance(agent, dict) and agent.get("affiliation") == "LOCAL"
    }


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
    agents.update(local_agents(root))
    data = {
        "agents": agents,
        "primary_agent": options.agent,
        "operator": options.operator,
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
    if data.get("operator"):
        # Named in the agent's attribution lines (LA-DES-0031).
        env[OPERATOR_VARIABLE] = str(data["operator"])
    if data["agents"][agent].get("affiliation") == "OWNED":
        # Its version comes from its public repository's tags (LA-DES-0032).
        env["POLICY_COUNCIL_AGENT_REPO"] = str(root / "repos" / "primary" / "public")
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


def grant_file(agent: str, env: dict[str, str]) -> Path:
    """The person's grant file for the agent's Claude Code sessions, whether or not it exists."""
    base = env.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "policy-council" / agent / "claude-settings.json"


def sandboxed(root: Path, agent: str, env: dict[str, str]) -> bool:
    """Whether the agent's Claude Code sessions run in the sandbox: as the grant file says, else the
    DevRoot's local settings, else its shared settings (Claude Code's own order). A Community
    agent's grant file is under its settings key, e.g. `jefferson-community` (ADR-DES-0017)."""
    for path in (
        grant_file(agent, env),
        root / ".claude" / "settings.local.json",
        root / ".claude" / "settings.json",
    ):
        try:
            enabled = json.loads(path.read_text(encoding="utf-8")).get("sandbox", {})
        except OSError, ValueError, AttributeError:
            continue
        if isinstance(enabled, dict) and "enabled" in enabled:
            return bool(enabled["enabled"])
    return False


def sandbox_environment(root: Path, env: dict[str, str]) -> dict[str, str]:
    """Keep what the agent's tools need inside the DevRoot, so the sandbox needs few exceptions
    (ADR-DES-0007): uv's and pre-commit's caches, an empty global git configuration, and `gh`'s
    configuration, with the system's certificate authorities; and an empty template for new git
    repositories, so a clone copies no sample hooks into `.git/hooks`, which the sandbox protects
    (ADR-DES-0015). A value already set is kept."""
    cache = root / ".cache"
    (cache / "gh").mkdir(parents=True, exist_ok=True)
    (cache / "git-template").mkdir(parents=True, exist_ok=True)
    values = {
        "GIT_TEMPLATE_DIR": str(cache / "git-template"),
        "UV_CACHE_DIR": str(cache / "uv"),
        "PRE_COMMIT_HOME": str(cache / "pre-commit"),
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GH_CONFIG_DIR": str(cache / "gh"),
    }
    if SYSTEM_CERTIFICATES.is_file():
        values["SSL_CERT_FILE"] = str(SYSTEM_CERTIFICATES)
    return {**values, **env}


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
    # The Primary Agent never edits the DevRoot's settings; the Community Jefferson does
    # (ADR-DES-0014). `//` makes the rule's path absolute.
    command += ["--disallowedTools", *primary_agent_denials(root)]
    grant = grant_file(agent, env)
    if grant.is_file():
        command += ["--setting-sources", "project,local", "--settings", str(grant)]
    return command + ["--append-system-prompt", prompt]


def primary_agent_denials(root: Path) -> list[str]:
    """Claude Code's rule denying the Primary Agent's file tools the DevRoot's settings file: an
    `Edit` rule covers every tool that edits files, and `Write` or `NotebookEdit` rules never match."""
    return ["Edit(/" + str((root / settings.FILE).resolve()) + ")"]


def community_grant_name(agent: str = "jefferson") -> str:
    """The name a Community agent's grant file is kept under: its key in the settings
    (ADR-DES-0017)."""
    return agent + settings.COMMUNITY_SUFFIX


def community_command(
    root: Path,
    tool: str,
    agent: str = "jefferson",
    env: dict[str, str] | None = None,
) -> list[str]:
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
    command = ["claude", "--permission-mode", "acceptEdits"]
    # Its own grant file, apart from the Primary Agent's: no key, and it may write the settings
    # (ADR-DES-0017).
    grant = grant_file(community_grant_name(agent), os.environ if env is None else env)
    if grant.is_file():
        command += ["--setting-sources", "project,local", "--settings", str(grant)]
    return command + ["--append-system-prompt", prompt]


def community_environment(
    environ: dict[str, str],
    agent: str = "jefferson",
    role: str = "community",
    task: str = "manage",
    root: Path | None = None,
) -> dict[str, str]:
    """A Community agent is read-only (LA-DES-0019): it has no GitHub identity, and doesn't use
    the person's credentials or `gh` login."""
    env = git_config_env([("credential.https://github.com.helper", "")], environ)
    env["POLICY_COUNCIL_AGENT"] = agent
    # What the session is for: `community` for the Community Jefferson that manages the DevRoot
    # (ADR-DES-0013), `advise` for an agent in Advise mode, which changes nothing.
    env["POLICY_COUNCIL_ROLE"] = role
    if role == "community":
        # `setup` for `make setup`, which has nothing left to do once the diagnostic passes;
        # `manage` for `make jefferson`, for everything else it manages (ADR-DES-0013).
        env["POLICY_COUNCIL_TASK"] = task
    env["GH_TOKEN"] = "community-agents-are-read-only"
    if root is not None and role == "community":
        # Its version comes from its public repository's tags (LA-DES-0032).
        env["POLICY_COUNCIL_AGENT_REPO"] = str(root / "repos" / "community" / agent)
    return env


def community(options: argparse.Namespace) -> int:
    root = Path.cwd().resolve()
    tool = options.tool or "claude"
    env = community_environment(dict(os.environ), task=options.task, root=root)
    command = community_command(root, tool, env=env)
    if tool == "claude" and sandboxed(root, community_grant_name(), env):
        env = sandbox_environment(root, env)
    os.execvpe(command[0], command, env)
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
    if tool == "claude" and sandboxed(root, agent, env):
        env = sandbox_environment(root, env)
    identity = root / "repos" / "framework" / "scripts" / "agent_identity.py"
    subprocess.run([sys.executable, str(identity), "check"], env=env, check=True)
    command = launch_command(root, agent, tool, env)
    os.execvpe(command[0], command, env)
    return 0  # not reached


# --- advise -------------------------------------------------------------------------------


def advise_profile(root: Path, data: dict, agent: str) -> Path:
    """A council agent's profile: a LOCAL agent's from its path (LA-DES-0028), any other's as
    `make agent` finds it."""
    settings.agent(data, agent)
    agent_settings = data["agents"][agent]
    # Advise mode draws on an agent's work; the Community Jefferson provisions, and doesn't advise.
    if agent_settings["affiliation"] == "COMMUNITY":
        raise RuntimeError(f"{agent} is a Community agent, which doesn't advise")
    if agent_settings["affiliation"] == "LOCAL":
        found = advise.profile_in(root / agent_settings["path"], agent)
        if found is None:
            raise RuntimeError(f"no profile for {agent} in {agent_settings['path']}")
        return found
    return profile(root, agent)


def advise_command(
    root: Path, options: argparse.Namespace, environ: dict[str, str]
) -> int:
    """Start an agent in Advise mode (LA-DES-0027): the one named, or the Primary Agent."""
    data = settings.load(root / settings.FILE)
    agent = (options.agent or primary_agent(root, data)[0]).lower()
    framework = root / "repos" / "framework" / ".policy-council"
    prompt = advise.system_prompt(
        framework / "CORE.md",
        advise_profile(root, data, agent),
        framework / "ADVISE.md",
    )
    # An advising agent changes nothing, so it gets no GitHub identity (LA-REQ-0021).
    env = community_environment({**env_files(root), **environ}, agent, role="advise")
    return advise.run(prompt, options.question, options.session, env)


# --- diagnose -----------------------------------------------------------------------------

# The checks, in the order they're reported (LA-DES-0021).
CHECKS = (
    "layout",
    "settings",
    "primary agent",
    "clones",
    "key",
    "tokens",
    "git access",
    "profile",
    "tool",
)
LAYOUT = (
    "AGENTS.md",
    "Makefile",
    "policy-council.md",
    settings.FILE,
    ".policy-council/minutes/jefferson",
    "repos/framework",
    "repos/primary/public",
    "repos/primary/private",
)


# Checks that need the app's key, which the Community Jefferson never reads; in its sessions they're
# reported as not checked, rather than failed (ADR-DES-0018).
KEY_CHECKS = ("key", "tokens", "git access")
NOT_CHECKED = (
    "not checked: needs the Primary Agent's key, which the Community Jefferson never reads; "
    "run make diagnose in your own terminal"
)


class CheckFailed(RuntimeError):
    pass


def clone_paths(root: Path, data: dict, agent: str) -> dict[Path, str]:
    """Each clone the DevRoot should hold, and the URL its origin should have."""
    agent_settings = data["agents"][agent]["repositories"]
    paths = {
        root / "repos" / "framework": data["framework_repository"]["url"],
        root / "repos" / "primary" / "public": agent_settings["public"]["url"],
        root / "repos" / "primary" / "private": agent_settings["private"]["url"],
    }
    # Repositories added beside public and private, each in repos/<name> (ADR-DES-0016).
    for name, repository in agent_settings.items():
        if name not in settings.PRIMARY_FOLDERS:
            paths[root / "repos" / name] = repository["url"]
    for name, other in data["agents"].items():
        if other["affiliation"] == "COMMUNITY":
            folder = name.removesuffix(settings.COMMUNITY_SUFFIX)
            paths[root / "repos" / "community" / folder] = other["repositories"][
                "public"
            ]["url"]
    return paths


def diagnose(
    root: Path, environ: dict[str, str], token, run=subprocess.run
) -> list[tuple]:
    """Run every check (LA-REQ-0018); returns (check, passed, detail) for each, in order, where
    passed is None for a check not run in a Community Jefferson's session (ADR-DES-0018).

    token(agent, url) gets an installation token for one repository, or raises. Nothing here
    pushes, and no detail holds a variable's value or a token."""
    found: dict = {}
    results = []

    def need(*keys):
        missing = [key for key in keys if key not in found]
        if missing:
            raise CheckFailed(f"needs a passing {missing[0]} check")

    def layout():
        absent = [name for name in LAYOUT if not (root / name).exists()]
        community = root / "repos" / "community"
        if not community.is_dir() or not any(community.iterdir()):
            absent.append("repos/community/<agent>")
        if absent:
            raise CheckFailed("missing " + ", ".join(absent))
        return "all present"

    def settings_check():
        found["data"] = settings.load(root / settings.FILE)
        return "valid"

    def primary():
        need("data")
        agent, warnings = primary_agent(root, found["data"])
        if warnings:
            raise CheckFailed(warnings[0])
        found["agent"] = agent
        return f"{agent}, in both files"

    def clones():
        need("data", "agent")
        wrong = []
        for path, url in clone_paths(root, found["data"], found["agent"]).items():
            result = run(
                ["git", "-C", str(path), "config", "--get", "remote.origin.url"],
                capture_output=True,
                text=True,
                check=False,
            )
            if settings.slug(result.stdout.strip() or "x/x") != settings.slug(url):
                wrong.append(str(path.relative_to(root)))
        if wrong:
            raise CheckFailed(
                "origin doesn't match the settings in " + ", ".join(wrong)
            )
        return "every origin matches the settings"

    def key():
        need("data", "agent")
        apps = {
            repository["github_app"]
            for repository in found["data"]["agents"][found["agent"]][
                "repositories"
            ].values()
            if repository.get("github_app")
        }
        for app in sorted(apps):
            variable = found["data"]["github_apps"][app]["private_key_path_env"]
            value = environ.get(variable)
            if not value:
                raise CheckFailed(
                    f"{variable} isn't set in the environment, .env or .env.local"
                )
            path = Path(value).expanduser()
            if not path.is_file():
                raise CheckFailed(f"the file {variable} names doesn't exist")
            if path.stat().st_mode & 0o077:
                raise CheckFailed(
                    f"the file {variable} names is readable by others; chmod 600 it"
                )
        found["key"] = True
        return "set, and readable only by its owner"

    def tokens():
        need("data", "agent", "key")
        repositories = found["data"]["agents"][found["agent"]]["repositories"]
        failed = []
        for name, repository in repositories.items():
            if repository.get("github_app"):
                try:
                    token(found["agent"], repository["url"])
                except Exception as error:  # noqa: BLE001 - reported, not raised
                    failed.append(f"{name} ({type(error).__name__}: {error})")
        if failed:
            raise CheckFailed("no token with write access for " + "; ".join(failed))
        return "one per repository, with contents and pull requests write access"

    def git_access():
        need("data", "agent", "key")
        failed = []
        folders = {
            name: root / "repos" / "primary" / name
            if name in settings.PRIMARY_FOLDERS
            else root / "repos" / name
            for name, repository in found["data"]["agents"][found["agent"]][
                "repositories"
            ].items()
            if repository.get("github_app")
        }
        for folder, path in folders.items():
            result = run(
                [
                    "git",
                    "-C",
                    str(path),
                    "ls-remote",
                    "--quiet",
                    "origin",
                    "HEAD",
                ],
                capture_output=True,
                text=True,
                check=False,
                env={**environ, "GIT_TERMINAL_PROMPT": "0"},
            )
            if result.returncode != 0:
                failed.append(folder)
        if failed:
            raise CheckFailed("git can't reach " + ", ".join(failed) + " as the app")
        return "git authenticates as the app for every repository"

    def profile_check():
        need("agent")
        return str(profile(root, found["agent"]).relative_to(root))

    def tool():
        name = environ.get("TOOL") or "claude"
        if name not in TOOLS:
            raise CheckFailed(f"TOOL must be one of {', '.join(TOOLS)}, not {name}")
        if not shutil.which(name, path=environ.get("PATH")):
            raise CheckFailed(f"{name} isn't on the PATH")
        return name

    for name, check in zip(
        CHECKS,
        (
            layout,
            settings_check,
            primary,
            clones,
            key,
            tokens,
            git_access,
            profile_check,
            tool,
        ),
    ):
        if name in KEY_CHECKS and environ.get("POLICY_COUNCIL_ROLE") == "community":
            results.append((name, None, NOT_CHECKED))
            continue
        try:
            results.append((name, True, check()))
        except (CheckFailed, RuntimeError, OSError, KeyError) as error:
            results.append((name, False, str(error)))
    return redact(results, found.get("data"), environ)


def redact(
    results: list[tuple], data: dict | None, environ: dict[str, str]
) -> list[tuple]:
    """Replace the value of any variable the settings name with the variable's name."""
    variables = [
        app["private_key_path_env"]
        for app in ((data or {}).get("github_apps") or {}).values()
    ]
    clean = []
    for name, passed, detail in results:
        for variable in variables:
            if environ.get(variable):
                detail = detail.replace(environ[variable], f"<{variable}>")
        clean.append((name, passed, detail))
    return clean


def diagnose_command() -> int:
    root = Path.cwd().resolve()
    env = {**env_files(root), **os.environ}
    try:
        data = settings.load(root / settings.FILE)
        agent, _ = primary_agent(root, data)
        env = launch_environment(root, agent, data, env)
    except RuntimeError, OSError:
        pass  # the checks report what's wrong
    os.environ.update(env)  # agent_identity reads the settings and the key from here
    identity = load_module("agent_identity")

    def token(agent: str, url: str) -> str:
        return identity.installation_token(agent, repository=url)

    results = diagnose(root, env, token)
    labels = {True: "PASS", False: "FAIL", None: "SKIP"}
    for name, passed, detail in results:
        print(f"{labels[passed]}  {name}: {detail}")
    failures = sum(passed is False for _, passed, _ in results)
    skipped = sum(passed is None for _, passed, _ in results)
    summary = f"{failures} failed" if failures else "passed"
    if skipped:
        summary += f", {skipped} not checked"
    print(f"\nDevRoot Diagnostic: {summary}")
    return 1 if failures else 0


# --- command line -------------------------------------------------------------------------


def existing_identity(root: Path, agent: str) -> dict[str, str]:
    """An agent's app identifiers from the framework's `github-app.env`, if it has one."""
    from dotenv import dotenv_values

    path = root / "repos" / "framework" / ".policy-council" / agent / "github-app.env"
    return {k: v for k, v in dotenv_values(path).items() if v} if path.is_file() else {}


QUESTIONS = (
    ("operator", "the GitHub account of the person operating the Primary Agent"),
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
    community_parser.add_argument(
        "--task",
        choices=("setup", "manage"),
        default="manage",
        help="setup for make setup, manage for make jefferson",
    )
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
    commands.add_parser("diagnose", help="check that the DevRoot works (LA-DES-0021)")
    advise_parser = commands.add_parser(
        "advise", help="start an agent in Advise mode (LA-DES-0027)"
    )
    advise_parser.add_argument(
        "--agent", help="the agent; the Primary Agent by default"
    )
    advise_parser.add_argument("--question", help="answer this once, and exit")
    advise_parser.add_argument("--session", help="continue this session")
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
        if options.command == "advise":
            return advise_command(root, options, environ)
        if options.command == "diagnose":
            return diagnose_command()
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
