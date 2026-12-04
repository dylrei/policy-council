"""Tests for `scripts/agent_attribution.py` (PC-DES-0037, PC-DES-0038, LA-DES-0031)."""

import importlib.util
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "agent_attribution", ROOT / "scripts" / "agent_attribution.py"
)
attribution = importlib.util.module_from_spec(spec)
spec.loader.exec_module(attribution)

GOOD = "Agent-Attribution: Alice/1.2.0; Some Model/5.5"


@pytest.mark.parametrize(
    ("tags", "version"),
    [
        ([], "unversioned"),
        (["latest", "1.2", "v1", "release-1.0.0", "01.0.0"], "unversioned"),
        (["1.2.0", "v1.10.0", "1.9.9"], "1.10.0"),
        (["1.0.0", "v2.0.0-rc.1"], "1.0.0"),
        (["2.0.0-rc.1"], "unversioned"),
        (["1.0.0+build.5"], "1.0.0+build.5"),
    ],
)
def test_the_version_is_the_highest_release(tags, version):
    assert attribution.highest_release(tags) == version


def test_a_correct_line_passes_whatever_the_agents_case():
    assert attribution.problem([GOOD], "alice", "1.2.0") is None
    assert attribution.problem(["Refs: #1", GOOD], "Alice", "1.2.0") is None


@pytest.mark.requirement("LA-REQ-0025")
def test_the_line_names_the_operator_when_there_is_one():
    named = "Agent-Attribution: Alice/1.2.0 (example-op); Some Model/5.5"
    assert attribution.line("alice", "1.2.0", "Some Model/5.5", "example-op") == named
    assert attribution.line("alice", "1.2.0", "Some Model/5.5") == GOOD
    assert attribution.problem([named], "alice", "1.2.0", "example-op") is None
    assert attribution.problem([named], "alice", "1.2.0", "Example-Op") is None
    # With an operator, the line must name it; without one, it mustn't name any.
    assert "must name the operator" in attribution.problem(
        [GOOD], "alice", "1.2.0", "example-op"
    )
    assert "must name the operator" in attribution.problem(
        [named], "alice", "1.2.0", "someone"
    )
    assert "has none" in attribution.problem([named], "alice", "1.2.0")
    for malformed in (
        "Agent-Attribution: Alice/1.2.0 (); Some Model/5.5",
        "Agent-Attribution: Alice/1.2.0 (an op); Some Model/5.5",
        "Agent-Attribution: Alice/1.2.0(example-op); Some Model/5.5",
    ):
        assert "malformed" in attribution.problem(
            [malformed], "alice", "1.2.0", "example-op"
        )


@pytest.mark.parametrize(
    "trailers",
    [
        [],
        ["Refs: #1"],
        [GOOD, GOOD],
        [GOOD, "Refs: #1"],
        ["Agent-Attribution: Alice/1.2.0"],
        ["Agent-Attribution: Alice/1.2.0; Some Model"],
        ["Agent-Attribution: Alice; Some Model/5.5"],
        ["Agent-Attribution: Bob/1.2.0; Some Model/5.5"],
        ["Agent-Attribution: Alice/1.1.0; Some Model/5.5"],
        ["Agent-Attribution: Alice/unversioned; Some Model/5.5"],
    ],
)
def test_a_missing_malformed_or_wrong_line_is_refused(trailers):
    assert attribution.problem(trailers, "alice", "1.2.0")


def test_commits_are_attributed_with_the_repositorys_version(tmp_path):
    # Was PC-REQ-0011's test. LA-REQ-0025 replaces that requirement: an agent's
    # version will come from its own repository. Until that's built, this checks
    # the current behavior.
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith("GIT_")
        and key not in ("POLICY_COUNCIL_AGENT", "POLICY_COUNCIL_OPERATOR")
    }
    for role in ("AUTHOR", "COMMITTER"):
        env |= {f"GIT_{role}_NAME": "Test", f"GIT_{role}_EMAIL": "test@example.com"}
    env |= {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}

    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, env=env, check=True)

    def accepted(attribution: str, agent: str | None = "alice") -> bool:
        message = tmp_path / "message"
        message.write_text(f"Subject\n\nBody.\n\n{attribution}\n", encoding="utf-8")
        script = ROOT / "scripts" / "agent_attribution.py"
        result = subprocess.run(
            ["python3", str(script), "check-message", str(message)],
            cwd=tmp_path,
            env=env | ({"POLICY_COUNCIL_AGENT": agent} if agent else {}),
            capture_output=True,
            check=False,
        )
        return result.returncode == 0

    git("init", "-q", "-b", "main")
    git("commit", "-q", "--allow-empty", "-m", "One")
    assert accepted("Agent-Attribution: Alice/unversioned; Some Model/5.5")
    git("tag", "v1.2.0")
    git("tag", "v1.3.0-rc.1")
    git("checkout", "-q", "-b", "later")
    git("commit", "-q", "--allow-empty", "-m", "Two")
    git("tag", "2.0.0")
    git("checkout", "-q", "main")
    # Only a release that the current commit includes counts.
    assert accepted("Agent-Attribution: Alice/1.2.0; Some Model/5.5")
    for version in ("1.3.0-rc.1", "2.0.0", "unversioned"):
        assert not accepted(f"Agent-Attribution: Alice/{version}; Some Model/5.5")
    assert not accepted("Agent-Attribution: Bob/1.2.0; Some Model/5.5")
    assert not accepted("Co-Authored-By: Some Model <model@example.com>")
    # People's commits are unaffected.
    assert accepted("", agent=None)
    # The hook runs on commit messages, and every agent is told the rule.
    hooks = (ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8")
    assert "default_install_hook_types: [ pre-commit, commit-msg ]" in hooks
    assert "entry: uv run python scripts/agent_attribution.py check-message" in hooks
    core = (ROOT / ".policy-council" / "CORE.md").read_text(encoding="utf-8")
    instructions = core.split("\n## Standing instructions\n")[1].split("\n## ")[0]
    form = "`Agent-Attribution: <Agent>/<version> (<operator>); <Model>/<version>`"
    assert form in instructions
    assert 'agent="<Agent>/<version>" model="<Model>/<version>"' in instructions
