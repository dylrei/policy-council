"""Read a council's `policy-council.yaml` (LA-DES-0011, LA-DES-0013).

The file holds no secrets: where one is needed, it names the environment variable that holds it.
Needs PyYAML, so it runs in policy-council's environment (`uv run --project <framework>`).
"""

from __future__ import annotations

import os
import re
from pathlib import Path

FILE = "policy-council.yaml"
# Names a settings file directly, in place of looking upward from the current directory.
SETTINGS_VARIABLE = "POLICY_COUNCIL_SETTINGS"
AFFILIATIONS = ("OWNED", "COMMUNITY", "HIRED", "SUPERVISED", "LOCAL")
SUPPORTED_AFFILIATIONS = ("OWNED", "COMMUNITY", "LOCAL")
COMMUNITY_SUFFIX = "-community"
APP_KEYS = ("app_id", "installation_id", "login", "user_id", "private_key_path_env")
FRAMEWORK = "framework"
# The Primary Agent's own repositories, in repos/primary/; any other it has is in repos/<name>
# (ADR-DES-0016), so its name must be a folder name the DevRoot doesn't already use.
PRIMARY_FOLDERS = ("public", "private")
RESERVED_FOLDERS = ("framework", "primary", "community")
FOLDER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
VARIABLE = re.compile(r"[A-Z_][A-Z0-9_]*")
# A GitHub account name: letters, digits and single hyphens, at most 39 characters.
ACCOUNT = re.compile(r"[A-Za-z0-9](?:-?[A-Za-z0-9]){0,38}")
GITHUB = re.compile(
    r"(?:https://github\.com/)?([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?"
)


class SettingsError(RuntimeError):
    """A settings file that's missing, malformed or incomplete."""


def find(
    start: Path | None = None, environ: dict[str, str] | None = None
) -> Path | None:
    """The settings file named by POLICY_COUNCIL_SETTINGS, or the nearest one at or above start."""
    environ = os.environ if environ is None else environ
    if environ.get(SETTINGS_VARIABLE):
        path = Path(environ[SETTINGS_VARIABLE]).expanduser()
        if not path.is_file():
            raise SettingsError(
                f"{SETTINGS_VARIABLE} names {path}, which doesn't exist"
            )
        return path
    start = (start or Path.cwd()).resolve()
    for directory in (start, *start.parents):
        if (directory / FILE).is_file():
            return directory / FILE
    return None


def slug(url: str) -> str:
    """`owner/name` for a GitHub repository's URL or path, in lowercase."""
    match = GITHUB.fullmatch(url.strip())
    if not match:
        raise SettingsError(f"not a GitHub repository: {url}")
    return f"{match[1]}/{match[2]}".lower()


def _mapping(value: object, where: str) -> dict:
    if not isinstance(value, dict) or not value:
        raise SettingsError(f"{where} must be a mapping with at least one entry")
    return value


def _repository(value: object, where: str, apps: dict) -> None:
    repository = _mapping(value, where)
    unknown = set(repository) - {"url", "github_app"}
    if unknown:
        raise SettingsError(f"{where} has unknown keys: {', '.join(sorted(unknown))}")
    if not isinstance(repository.get("url"), str):
        raise SettingsError(f"{where} needs a url")
    slug(repository["url"])
    app = repository.get("github_app")
    if app is not None and app not in apps:
        raise SettingsError(
            f"{where} names github_app {app}, which isn't in github_apps"
        )


def _local_path(value: object, where: str, base: Path | None) -> None:
    """A LOCAL agent's path: relative, and inside the council's directory (LA-REQ-0023)."""
    if not isinstance(value, str) or not value:
        raise SettingsError(f"{where} is LOCAL, so it needs a path")
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise SettingsError(f"{where}.path must stay inside the council's directory")
    if base is not None:
        resolved = (base / path).resolve()
        if not resolved.is_relative_to(base.resolve()):
            raise SettingsError(
                f"{where}.path must stay inside the council's directory"
            )


def validate(data: object, base: Path | None = None) -> dict:
    """The settings, if they're complete and consistent; otherwise a SettingsError. base is the
    directory that holds the file, against which LOCAL agents' paths are checked."""
    data = _mapping(data, FILE)
    apps = data.get("github_apps") or {}
    if apps:
        _mapping(apps, "github_apps")
    for name, app in apps.items():
        app = _mapping(app, f"github_apps.{name}")
        missing = [key for key in APP_KEYS if app.get(key) in (None, "")]
        if missing:
            raise SettingsError(f"github_apps.{name} doesn't set {', '.join(missing)}")
        if not VARIABLE.fullmatch(str(app["private_key_path_env"])):
            raise SettingsError(
                f"github_apps.{name}.private_key_path_env must name an environment variable"
            )
    agents = _mapping(data.get("agents"), "agents")
    for name, agent in agents.items():
        agent = _mapping(agent, f"agents.{name}")
        if agent.get("affiliation") not in AFFILIATIONS:
            raise SettingsError(
                f"agents.{name}.affiliation must be one of {', '.join(AFFILIATIONS)}"
            )
        if agent["affiliation"] == "LOCAL":
            # A path in place of a public repository; a private one is allowed (LA-DES-0028).
            _local_path(agent.get("path"), f"agents.{name}", base)
            repositories = agent.get("repositories") or {}
            if repositories:
                _mapping(repositories, f"agents.{name}.repositories")
            if "public" in repositories:
                raise SettingsError(
                    f"agents.{name} is LOCAL, so it has a path and no public repository"
                )
        else:
            repositories = _mapping(
                agent.get("repositories"), f"agents.{name}.repositories"
            )
        for key, repository in repositories.items():
            _repository(repository, f"agents.{name}.repositories.{key}", apps)
            if key not in PRIMARY_FOLDERS and (
                not FOLDER.fullmatch(str(key)) or key in RESERVED_FOLDERS
            ):
                raise SettingsError(
                    f"agents.{name}.repositories.{key} can't be a folder in repos/"
                )
            # Community agents are read-only (LA-REQ-0017).
            if agent["affiliation"] == "COMMUNITY" and repository.get("github_app"):
                raise SettingsError(
                    f"agents.{name}.repositories.{key} is a COMMUNITY agent's, so it can't "
                    f"have a github_app"
                )
    if data.get("primary_agent") not in agents:
        raise SettingsError("primary_agent must name one of the agents")
    # The GitHub account operating the council's agents, for their attribution lines (LA-DES-0031).
    if "operator" in data and not ACCOUNT.fullmatch(str(data["operator"])):
        raise SettingsError("operator must be a GitHub account name")
    _repository(data.get("framework_repository"), "framework_repository", apps)
    return data


def load(path: Path) -> dict:
    """Read and validate a settings file."""
    try:
        import yaml
    except ImportError as error:
        raise SettingsError(
            f"reading {path} needs PyYAML: run this through uv run --project <framework>"
        ) from error
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        raise SettingsError(f"{path} isn't valid YAML: {error}") from error
    return validate(data, path.parent)


def agent(data: dict, name: str) -> dict:
    """An agent's settings, if its affiliation is supported."""
    if name not in data["agents"]:
        raise SettingsError(f"{name} isn't one of the council's agents")
    settings = data["agents"][name]
    if settings["affiliation"] not in SUPPORTED_AFFILIATIONS:
        raise SettingsError(
            f"{name} is {settings['affiliation']}; only "
            f"{', '.join(SUPPORTED_AFFILIATIONS)} agents are supported so far"
        )
    return settings


def repositories(data: dict, name: str) -> dict[str, dict]:
    """The repositories an agent may use: its own, and the framework."""
    return {
        **(agent(data, name).get("repositories") or {}),
        FRAMEWORK: data["framework_repository"],
    }


def repository(data: dict, name: str, url: str) -> dict:
    """The settings for the agent's repository at url; an error if it isn't listed."""
    wanted = slug(url)
    for settings in repositories(data, name).values():
        if slug(settings["url"]) == wanted:
            return settings
    raise SettingsError(f"{wanted} isn't one of {name}'s repositories in {FILE}")
