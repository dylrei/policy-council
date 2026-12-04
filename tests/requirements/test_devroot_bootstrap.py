"""Tests traced to the requirements in `requirements/devroot-bootstrap.md` (prefix ADR).

The `devroot-permissions` skill is instructions for an agent, so these tests check that its text
gives each instruction the requirements call for.
"""

import os
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SKILL_DIR = ROOT / ".agents" / "skills" / "devroot-permissions"


def text(name: str) -> str:
    """A file of the skill, with whitespace collapsed so phrases can span wrapped lines."""
    return " ".join((SKILL_DIR / name).read_text(encoding="utf-8").split())


def skill() -> str:
    return text("SKILL.md")


def section(heading: str) -> str:
    """The text of one `##` or `###` section of the skill, up to the next heading."""
    raw = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    match = re.search(
        rf"^#+ {re.escape(heading)}\n(.*?)(?=^#+ |\Z)", raw, re.MULTILINE | re.DOTALL
    )
    assert match, f"SKILL.md has no section {heading!r}"
    return " ".join(match.group(1).split())


def test_skill_has_frontmatter_naming_it():
    raw = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    front = re.match(r"---\n(.*?)\n---\n", raw, re.DOTALL)
    assert front, "SKILL.md has no frontmatter"
    assert "name: devroot-permissions" in front.group(1)
    assert "description: " in front.group(1)


@pytest.mark.requirement("ADR-REQ-0001")
def test_adr_req_0001_offered_after_bootstrap_and_at_primary_session_start():
    when = section("When to offer it")
    assert "Community Jefferson offers it" in when
    assert "first session started without reporting a failure" in when
    assert "Primary Agent's session start" in when
    assert "no `permissions:` entry" in when


@pytest.mark.requirement("ADR-REQ-0002")
def test_adr_req_0002_covers_settings_grant_sandbox_and_user_settings_writing_only_inside():
    text_ = skill()
    assert "Write only inside the DevRoot" in text_
    assert "tell the person exactly what to change" in text_
    assert "`.claude/settings.json`" in section("2. The DevRoot's settings")
    outside = section("3. Outside the DevRoot")
    assert "grant file" in outside
    assert "`~/.claude/settings.json`" in outside
    assert "sandbox" in outside


@pytest.mark.requirement("ADR-REQ-0003")
def test_adr_req_0003_covers_both_tools_equivalently():
    settings = section("2. The DevRoot's settings")
    assert "`.claude/settings.json`" in settings
    assert "`.vibe/config.toml`" in settings
    assert "the same rules in both files" in settings
    assert "Keep the tools equivalent" in skill()


@pytest.mark.requirement("ADR-REQ-0004")
def test_adr_req_0004_outcome_recorded_and_offer_not_repeated():
    record = section("7. Record it")
    assert "`permissions:` entry in `policy-council.yaml`" in record
    assert "status: configured" in record and "declined" in record
    assert (
        "Don't offer it again once `policy-council.yaml` records an outcome" in skill()
    )


@pytest.mark.requirement("ADR-REQ-0005")
def test_adr_req_0005_always_denied_whatever_the_preferences():
    rules = section("Ground rules")
    assert "always denied" in rules and "whatever the preferences" in rules
    for denied in (
        "force-pushing",
        "pushing to `main`",
        "changing git remotes or configuration",
        "reading credentials, secrets",
        "changing GitHub's settings",
    ):
        assert denied in rules, denied
    assert "deny rules for everything that's always denied" in section(
        "2. The DevRoot's settings"
    )


@pytest.mark.requirement("ADR-REQ-0006")
def test_adr_req_0006_checks_both_repositories_against_github_settings():
    check = section("5. GitHub settings")
    assert "public and private repositories" in check
    assert "`.policy-council/GITHUB-SETTINGS.md`" in check
    assert "person's preferences" in check
    assert "Report each difference" in check
    assert (ROOT / ".policy-council" / "GITHUB-SETTINGS.md").is_file()


@pytest.mark.requirement("ADR-REQ-0007")
def test_adr_req_0007_offers_test_workflow_when_public_repository_has_no_tests():
    tests = section("6. Tests")
    assert "public repository has no tests configured" in tests
    assert "offer to add the framework's `test` workflow" in tests
    assert "`.github/workflows/test.yml`" in tests
    assert (ROOT / ".github" / "workflows" / "test.yml").is_file()


@pytest.mark.requirement("ADR-REQ-0008")
def test_adr_req_0008_asks_about_administration_read_and_verifies_intent():
    assert (
        'Do you intend to grant the agent\'s GitHub App "Administration: Read-only"?'
        in (section("1. Preferences"))
    )
    admin = section("4. Administration read")
    assert "verify the grant matches the intent" in admin
    assert "offer to help remove it" in admin
    assert (
        "more permissive than the person intends, offer to help build the guardrail"
        in (section("5. GitHub settings"))
    )


@pytest.mark.requirement("ADR-REQ-0009")
def test_adr_req_0009_documents_tradeoffs_of_granting_and_not_granting():
    assert "`ADMINISTRATION-READ.md`" in section("1. Preferences")
    doc = (SKILL_DIR / "ADMINISTRATION-READ.md").read_text(encoding="utf-8")
    for heading in ("## Granting it", "## Not granting it"):
        part = doc.split(heading, 1)
        assert len(part) == 2, f"no {heading!r}"
        body = part[1].split("\n## ", 1)[0]
        assert "**What you gain:**" in body, heading
        assert "**What it costs:**" in body, heading


@pytest.mark.requirement("ADR-REQ-0010")
def test_adr_req_0010_community_jefferson_on_demand_and_primary_denied_settings(
    make_devroot,
):
    makefile = (ROOT / "devroot-template" / "Makefile").read_text("utf-8")
    recipe = makefile.split("\njefferson:\n", 1)[1].split("\n\n", 1)[0]
    assert "$(RUN) community" in recipe
    agents = " ".join((ROOT / "devroot-template" / "AGENTS.md").read_text().split())
    assert "`make jefferson` starts the Community Jefferson at any time" in agents
    assert "it alone edits `policy-council.yaml`" in agents
    assert "The Primary Agent never edits that file" in agents
    assert "run `make jefferson`" in agents
    root, _ = make_devroot()
    devroot = make_devroot.devroot
    env = devroot.community_environment({})
    assert env["POLICY_COUNCIL_ROLE"] == "community"
    # An agent in Advise mode isn't the Community Jefferson, even when it's Jefferson.
    advising = devroot.community_environment({}, "jefferson", role="advise")
    assert advising["POLICY_COUNCIL_ROLE"] == "advise"
    assert "POLICY_COUNCIL_TASK" not in advising
    assert env["POLICY_COUNCIL_TASK"] == "manage"
    setup_env = devroot.community_environment({}, task="setup")
    assert setup_env["POLICY_COUNCIL_TASK"] == "setup"
    assert (
        "community --task setup" in makefile.split("\nsetup:\n", 1)[1].split("\n\n")[0]
    )
    assert "community --task manage" in recipe
    # The Community Jefferson doesn't advise.
    data = devroot.settings.load(root / "policy-council.yaml")
    with pytest.raises(RuntimeError, match="Community agent"):
        devroot.advise_profile(root, data, "jefferson-community")
    command = devroot.launch_command(root, "alice", "claude", {"XDG_CONFIG_HOME": "/x"})
    denied = command[command.index("--disallowedTools") + 1]
    path = "/" + str((root / "policy-council.yaml").resolve())
    assert denied == f"Edit({path})"
    assert command[command.index("--disallowedTools") + 2].startswith("--")
    assert path.startswith("//")
    # The Community Jefferson's command has no such rule.
    assert "--disallowedTools" not in devroot.community_command(root, "claude")


@pytest.mark.requirement("ADR-REQ-0011")
def test_adr_req_0011_added_repositories_are_checked_and_clone_in_a_sandbox(
    make_devroot, tmp_path
):
    import subprocess

    import yaml

    root, _ = make_devroot()
    devroot = make_devroot.devroot
    path = root / "policy-council.yaml"
    data = yaml.safe_load(path.read_text())
    repositories = data["agents"]["alice"]["repositories"]
    repositories["tools"] = {"url": "https://github.com/example/tools"}
    devroot.settings.validate(data)
    paths = devroot.clone_paths(root, data, "alice")
    assert paths[root / "repos" / "tools"] == "https://github.com/example/tools"
    assert paths[root / "repos" / "primary" / "public"]
    for name in ("framework", "primary", "community", "../up", ".hidden"):
        bad = yaml.safe_load(path.read_text())
        bad["agents"]["alice"]["repositories"][name] = {"url": "https://github.com/e/x"}
        with pytest.raises(devroot.settings.SettingsError, match="folder in repos/"):
            devroot.settings.validate(bad)
    # The diagnostic reports an added repository that isn't cloned yet.
    path.write_text(yaml.safe_dump(data, sort_keys=False))
    results = {
        name: (passed, detail)
        for name, passed, detail in devroot.diagnose(
            root, {}, lambda agent, url: "t", subprocess.run
        )
    }
    assert results["clones"][0] is False and "repos/tools" in results["clones"][1]

    # In a Community Jefferson's session, the checks that need the key aren't run.
    def no_token(agent, url):
        raise AssertionError("the Community Jefferson never gets a token")

    community = {
        name: (passed, detail)
        for name, passed, detail in devroot.diagnose(
            root, {"POLICY_COUNCIL_ROLE": "community"}, no_token, subprocess.run
        )
    }
    for name in ("key", "tokens", "git access"):
        assert community[name] == (None, devroot.NOT_CHECKED)
    assert community["layout"][0] is True
    # The Community Jefferson has its own grant file, apart from the Primary Agent's
    # (ADR-DES-0017); a new repository gets no sample hooks.
    env = {"XDG_CONFIG_HOME": str(root / "config")}
    primary_grant = devroot.grant_file("alice", env)
    primary_grant.parent.mkdir(parents=True)
    primary_grant.write_text('{"sandbox": {"enabled": true}}')
    assert devroot.sandboxed(root, "alice", env)
    name = devroot.community_grant_name()
    assert name == "jefferson-community"
    assert not devroot.sandboxed(root, name, env)
    assert "--settings" not in devroot.community_command(root, "claude", env=env)
    grant = devroot.grant_file(name, env)
    grant.parent.mkdir(parents=True)
    grant.write_text('{"sandbox": {"enabled": true}}')
    assert devroot.sandboxed(root, name, env)
    command = devroot.community_command(root, "claude", env=env)
    assert command[command.index("--settings") + 1] == str(grant)
    assert str(primary_grant) not in command
    sandbox_env = devroot.sandbox_environment(root, {})
    template = Path(sandbox_env["GIT_TEMPLATE_DIR"])
    assert template == root / ".cache" / "git-template" and not any(template.iterdir())
    subprocess.run(
        ["git", "init", "-q", str(tmp_path / "new")],
        env={**os.environ, "GIT_TEMPLATE_DIR": str(template)},
        check=True,
    )
    hooks = tmp_path / "new" / ".git" / "hooks"
    assert not hooks.exists() or not any(hooks.iterdir())
