"""Tests traced to the requirements in `requirements/policy-council.md` (prefix PC)."""

import json
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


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
        "Bash(git push -u origin claude/*)",
        "Bash(git push origin claude/*)",
    } <= claude_permissions("allow")
    assert {
        "git commit",
        "git push -u origin claude/*",
        "git push origin claude/*",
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
