"""Tests for `scripts/council_settings.py`, a council's `policy-council.yaml` (LA-DES-0013)."""

import copy
import importlib.util
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "council_settings", ROOT / "scripts" / "council_settings.py"
)
settings = importlib.util.module_from_spec(spec)
spec.loader.exec_module(settings)

EXAMPLE = """
agents:
  alice:
    affiliation: OWNED
    repositories:
      public:
        url: https://github.com/example/alice
        github_app: example-alice
      private:
        url: https://github.com/example/alice-private.git
        github_app: example-alice
  carol:
    affiliation: HIRED
    repositories:
      public:
        url: https://github.com/elsewhere/carol

primary_agent: alice

framework_repository:
  url: https://github.com/example/policy-council

github_apps:
  example-alice:
    app_id: 123
    installation_id: 456
    login: example-alice[bot]
    user_id: 789
    private_key_path_env: EXAMPLE_ALICE_GITHUB_APP_KEY
"""


def example() -> dict:
    return yaml.safe_load(EXAMPLE)


def test_a_complete_file_loads(tmp_path):
    path = tmp_path / "policy-council.yaml"
    path.write_text(EXAMPLE, encoding="utf-8")
    data = settings.load(path)
    assert data["primary_agent"] == "alice"
    assert data["github_apps"]["example-alice"]["installation_id"] == 456


def test_the_nearest_file_is_found_unless_one_is_named(tmp_path):
    (tmp_path / "policy-council.yaml").write_text(EXAMPLE, encoding="utf-8")
    clone = tmp_path / "repos" / "public"
    clone.mkdir(parents=True)
    assert settings.find(clone, environ={}) == tmp_path / "policy-council.yaml"
    assert settings.find(tmp_path.parent, environ={}) is None
    named = tmp_path / "other.yaml"
    named.write_text(EXAMPLE, encoding="utf-8")
    assert (
        settings.find(clone, environ={settings.SETTINGS_VARIABLE: str(named)}) == named
    )
    with pytest.raises(settings.SettingsError, match="doesn't exist"):
        settings.find(clone, environ={settings.SETTINGS_VARIABLE: str(tmp_path / "x")})


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/Example/Alice",
        "https://github.com/example/alice.git",
        "https://github.com/example/alice/",
        "example/alice.git",
    ],
)
def test_repositories_are_matched_by_owner_and_name(url):
    assert settings.slug(url) == "example/alice"


def test_an_agent_may_use_its_own_repositories_and_the_framework():
    data = settings.validate(example())
    assert set(settings.repositories(data, "alice")) == {
        "public",
        "private",
        "framework",
    }
    private = settings.repository(data, "alice", "example/alice-private.git")
    assert private["github_app"] == "example-alice"
    for unlisted in ("example/other", "elsewhere/carol"):
        with pytest.raises(settings.SettingsError, match="isn't one of alice's"):
            settings.repository(data, "alice", unlisted)
    with pytest.raises(
        settings.SettingsError, match="isn't one of the council's agents"
    ):
        settings.repositories(data, "dave")


def test_only_owned_agents_are_supported_so_far():
    data = settings.validate(example())
    with pytest.raises(settings.SettingsError, match="carol is HIRED"):
        settings.repositories(data, "carol")


def broken(change) -> dict:
    data = copy.deepcopy(example())
    change(data)
    return data


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda d: d["agents"]["alice"].update(affiliation="FRIEND"), "affiliation"),
        (lambda d: d.update(primary_agent="dave"), "primary_agent"),
        (lambda d: d["github_apps"]["example-alice"].pop("login"), "doesn't set login"),
        (
            lambda d: d["github_apps"]["example-alice"].update(
                private_key_path_env="-----BEGIN PRIVATE KEY-----"
            ),
            "must name an environment variable",
        ),
        (
            lambda d: d["agents"]["alice"]["repositories"]["public"].update(
                github_app="nobody"
            ),
            "isn't in github_apps",
        ),
        (
            lambda d: d["agents"]["alice"]["repositories"]["public"].update(token="x"),
            "unknown keys",
        ),
        (lambda d: d.pop("framework_repository"), "framework_repository"),
        (lambda d: d["framework_repository"].update(url="ftp://x"), "not a GitHub"),
        (lambda d: d.update(operator="not an account"), "operator"),
        (lambda d: d.update(operator="-leading"), "operator"),
    ],
)
def test_incomplete_or_inconsistent_settings_are_refused(change, message):
    with pytest.raises(settings.SettingsError, match=message):
        settings.validate(broken(change))


def test_the_operator_is_a_github_account():
    # The GitHub account operating the council's agents, for attribution (LA-DES-0031).
    data = copy.deepcopy(example())
    data["operator"] = "example-op"
    assert settings.validate(data)["operator"] == "example-op"
