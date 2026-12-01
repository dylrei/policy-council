"""Tests for starting `make claude` and `make vibe` as a council agent (PC-DES-0019)."""

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Run make as if from a shell, not nested in a make that may be running the tests.
ENV = {
    key: value
    for key, value in os.environ.items()
    if key not in ("MAKEFLAGS", "MAKELEVEL", "MFLAGS", "AGENT")
}


def make(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["make", "-s", "--no-print-directory", *args],
        cwd=ROOT,
        env=ENV,
        capture_output=True,
        text=True,
        check=False,
    )


CORE = ".policy-council/CORE.md"
PROFILE = ".policy-council/jefferson/JEFFERSON.md"


def test_claude_loads_jefferson_by_default():
    result = make("-n", "claude")
    assert result.returncode == 0, result.stdout + result.stderr
    assert f'--append-system-prompt "$(cat {CORE} {PROFILE})"' in result.stdout


def test_claude_loads_the_named_agent_regardless_of_case():
    for name in ("jefferson", "Jefferson"):
        result = make("-n", "claude", f"AGENT={name}")
        assert f'--append-system-prompt "$(cat {CORE} {PROFILE})"' in result.stdout


def test_an_unknown_agent_stops_with_an_error():
    result = make("agent-profile", "AGENT=nobody")
    assert result.returncode != 0
    assert "no profile for AGENT=nobody" in result.stdout


def test_vibe_checks_the_agent_profile():
    assert make("agent-profile").returncode == 0
    result = make("-n", "vibe")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "vibe --trust --agent accept-edits" in result.stdout


def project_with_agents(tmp_path: Path, settings: str) -> Path:
    for name in ("Makefile", "Makefile.local"):
        (tmp_path / name).write_text(
            (ROOT / name).read_text(encoding="utf-8"), encoding="utf-8"
        )
    (tmp_path / "policy-council.env").write_text(settings, encoding="utf-8")
    for agent in ("Alice", "Bob", "Carol"):
        profile = tmp_path / ".policy-council" / agent / f"{agent.upper()}.md"
        profile.parent.mkdir(parents=True)
        profile.write_text(f"# {agent}\n", encoding="utf-8")
    return tmp_path


def claude_command(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["make", "-s", "--no-print-directory", "-n", "claude", *args],
        cwd=root,
        env=ENV,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def test_the_default_agent_comes_from_policy_council_env(tmp_path):
    root = project_with_agents(tmp_path, "AGENT=alice\n")
    assert '.policy-council/Alice/ALICE.md)"' in claude_command(root)


def test_each_agent_is_denied_the_other_agents_transcripts(tmp_path):
    root = project_with_agents(tmp_path, "AGENT=alice\n")
    (root / ".policy-council" / "minutes" / "alice").mkdir(parents=True)
    for name in ("bob", "BOB"):
        command = claude_command(root, f"AGENT={name}")
        assert '"Read(//**/.policy-council/minutes/alice/**)"' in command
        assert '"Read(//**/.policy-council/minutes/carol/**)"' in command
        assert "minutes/bob/" not in command
        assert "minutes/minutes/" not in command


def test_dotenv_then_the_command_line_override_the_default_agent(tmp_path):
    root = project_with_agents(tmp_path, "AGENT=alice\n")
    (root / ".env").write_text("AGENT=bob\n", encoding="utf-8")
    assert '.policy-council/Bob/BOB.md)"' in claude_command(root)
    assert '.policy-council/Carol/CAROL.md)"' in claude_command(root, "AGENT=carol")
