"""Tests traced to the requirements in `requirements/devroot-bootstrap.md` (prefix ADR).

The `devroot-permissions` skill is instructions for an agent, so these tests check that its text
gives each instruction the requirements call for.
"""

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
