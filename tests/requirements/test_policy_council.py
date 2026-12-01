"""Tests traced to the requirements in `requirements/policy-council.md` (prefix PC)."""

import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import minutes_release


def council_profiles() -> list[Path]:
    """Every council agent's profile, relative to the project root."""
    return sorted(
        path.relative_to(ROOT)
        for path in (ROOT / ".policy-council").glob("*/*.md")
        if path.stem.lower() == path.parent.name.lower()
    )


def claude_command(agent: str) -> str:
    """What `make claude` would run for an agent."""
    # Run make as if from a shell, not nested in a make that may be running the tests.
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in ("MAKEFLAGS", "MAKELEVEL", "MFLAGS", "AGENT")
    }
    result = subprocess.run(
        ["make", "-s", "-n", "claude", f"AGENT={agent}"],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def claude_permissions(kind: str) -> set[str]:
    settings = json.loads(
        (ROOT / ".claude" / "settings.json").read_text(encoding="utf-8")
    )
    return set(settings["permissions"][kind])


def vibe_bash(kind: str) -> set[str]:
    config = tomllib.loads((ROOT / ".vibe" / "config.toml").read_text(encoding="utf-8"))
    return set(config["tools"]["bash"][kind])


def vibe_read_deny() -> set[str]:
    config = tomllib.loads((ROOT / ".vibe" / "config.toml").read_text(encoding="utf-8"))
    return set(config["tools"]["read_file"]["denylist"])


@pytest.mark.requirement("PC-REQ-0001")
def test_pc_req_0001_agents_push_working_branches_only():
    # Committing and pushing working branches are allowed in both tools.
    assert {
        "Bash(git commit *)",
        "Bash(git push -u origin agent/*)",
        "Bash(git push origin agent/*)",
    } <= claude_permissions("allow")
    assert {
        "git commit",
        "git push -u origin agent/*",
        "git push origin agent/*",
    } <= vibe_bash("allowlist")
    # A blanket push denial would override the allowance, so it must be gone.
    assert not {"Bash(git push)", "Bash(git push *)"} & claude_permissions("deny")
    assert "git push" not in vibe_bash("denylist")
    # Force-pushes, pushes to main, reconfiguration, credentials and the merge stay denied.
    assert {
        "Bash(git push --force *)",
        "Bash(git push -f *)",
        "Bash(git push --force-with-lease *)",
        "Bash(git push origin main)",
        "Bash(git push -u origin main)",
        "Bash(git remote *)",
        "Bash(git config *)",
        "Bash(git -c *)",
        "Bash(make pull-and-merge-template)",
        "Bash(make pull-and-merge-template *)",
        "Read(~/.ssh/**)",
        "Read(~/.config/gh/**)",
        "Read(**/.env)",
        "Read(**/.env.*)",
    } <= claude_permissions("deny")
    assert {
        "git push --force",
        "git push -f",
        "git push --force-with-lease",
        "git push origin main",
        "git push -u origin main",
        "git remote",
        "git config",
        "git -c",
        "make pull-and-merge-template",
    } <= vibe_bash("denylist")
    assert {
        "**/.ssh/**",
        "**/.config/gh/**",
        "**/.env",
        "**/.env.*",
    } <= vibe_read_deny()


@pytest.mark.requirement("PC-REQ-0002")
def test_pc_req_0002_agents_open_but_never_merge_pull_requests():
    assert {
        "Bash(gh pr create *)",
        "Bash(gh pr view *)",
        "Bash(gh api repos/dylrei/policy-council/pulls *)",
    } <= claude_permissions("allow")
    assert {
        "gh pr create",
        "gh pr view",
        "gh api repos/dylrei/policy-council/pulls",
    } <= vibe_bash("allowlist")
    # A blanket gh denial would override the allowance; merging and gh credentials stay denied.
    assert not {"Bash(gh)", "Bash(gh *)"} & claude_permissions("deny")
    assert "gh" not in vibe_bash("denylist")
    assert {"Bash(gh pr merge *)", "Bash(gh auth *)"} <= claude_permissions("deny")
    assert {"gh pr merge", "gh auth"} <= vibe_bash("denylist")
    # The pull request allowance must not reach the merge endpoint, which merges through PUT.
    assert {
        "Bash(gh api repos/dylrei/policy-council/pulls/*/merge)",
        "Bash(gh api repos/dylrei/policy-council/pulls/*/merge *)",
        "Bash(gh api -X PUT *)",
        "Bash(gh api --method PUT *)",
    } <= claude_permissions("deny")
    assert {
        "gh api repos/dylrei/policy-council/pulls/*/merge",
        "gh api -X PUT",
        "gh api --method PUT",
    } <= vibe_bash("denylist")


@pytest.mark.requirement("PC-REQ-0003")
def test_pc_req_0003_every_agent_starts_with_the_core_and_its_profile():
    profiles = council_profiles()
    assert len(profiles) >= 2
    for profile in profiles:
        loaded = f'--append-system-prompt "$(cat .policy-council/CORE.md {profile})"'
        assert loaded in claude_command(profile.parent.name.lower())
    core = (ROOT / ".policy-council" / "CORE.md").read_text(encoding="utf-8")
    for section in ("Capabilities", "Constraints", "Standing instructions"):
        assert f"\n## {section}\n" in core


@pytest.mark.requirement("PC-REQ-0004")
def test_pc_req_0004_each_agent_keeps_its_own_transcripts(tmp_path):
    name = "2026-12-01-dylrei--topic.md"
    agents = [profile.parent.name.lower() for profile in council_profiles()]
    for agent in agents:
        pending = tmp_path / minutes_release.MINUTES / agent / ".pending" / name
        pending.parent.mkdir(parents=True)
        pending.write_text(f"{agent}\n", encoding="utf-8")
        profile = next(p for p in council_profiles() if p.parent.name.lower() == agent)
        own = f".policy-council/minutes/{agent}/"
        assert own in (ROOT / profile).read_text(encoding="utf-8")
    # Files of the same name from different agents are all found, and released separately.
    found = minutes_release.pending_files(tmp_path)
    released = {str(minutes_release.released_path(path)) for path in found}
    assert released == {f".policy-council/minutes/{agent}/{name}" for agent in agents}


@pytest.mark.requirement("PC-REQ-0005")
def test_pc_req_0005_agents_are_denied_each_others_transcripts():
    agents = [profile.parent.name.lower() for profile in council_profiles()]
    assert len(agents) >= 2
    for agent in agents:
        command = claude_command(agent)
        for other in agents:
            rule = f'"Read(//**/.policy-council/minutes/{other}/**)"'
            assert (rule in command) == (other != agent)
    # The denial can't reach every command or script, so every agent is also told the rule.
    core = (ROOT / ".policy-council" / "CORE.md").read_text(encoding="utf-8")
    constraints = core.split("\n## Constraints\n")[1].split("\n## ")[0]
    assert "Don't read another agent's transcripts" in constraints


@pytest.mark.requirement("PC-REQ-0006")
def test_pc_req_0006_the_council_and_its_agents_name_no_vendor():
    council = ROOT / ".policy-council"
    definitions = [council / "CORE.md", council / "POLICY-COUNCIL.md"]
    definitions += [ROOT / profile for profile in council_profiles()]
    vendor = re.compile(r"claude|anthropic|mistral|vibe", re.IGNORECASE)
    for path in definitions:
        found = vendor.findall(path.read_text(encoding="utf-8"))
        assert not found, f"{path.name} names {found}"
    # Every tool approved in AGENTS.md has an adapter.
    agents_md = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    policy = agents_md.split("## Approved AI tools\n")[1].split("\n## ")[0]
    tools = re.findall(r"\*\*(.+?)\*\*", policy)
    assert tools
    for tool in tools:
        adapter = council / "adapters" / f"{tool.lower().replace(' ', '-')}.md"
        assert f"# Adapter: {tool}\n" in adapter.read_text(encoding="utf-8")


@pytest.mark.requirement("PC-REQ-0007")
def test_pc_req_0007_agents_are_told_not_to_change_recorded_transcripts():
    # Whether text was changed can't be checked here, so check that every agent is told the rule.
    core = (ROOT / ".policy-council" / "CORE.md").read_text(encoding="utf-8")
    instructions = core.split("\n## Standing instructions\n")[1].split("\n## ")[0]
    assert "Don't change text already in a transcript" in instructions
