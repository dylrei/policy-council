"""Tests for `scripts/minutes_release.py`, which releases council transcripts (PC-DES-0012)."""

import importlib.util
import os
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))  # minutes_release imports scripts/settings.py
spec = importlib.util.spec_from_file_location(
    "minutes_release", ROOT / "scripts" / "minutes_release.py"
)
minutes_release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(minutes_release)

GIT_ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("48h", timedelta(hours=48)),
        ("7d", timedelta(days=7)),
        ("90m", timedelta(minutes=90)),
        ("24", timedelta(hours=24)),
        ("0", timedelta(0)),
    ],
)
def test_parse_delay(text, expected):
    assert minutes_release.parse_delay(text) == expected


@pytest.mark.parametrize("text", ["", "2 days", "-1h", "1.5h", "1w"])
def test_parse_delay_rejects_other_forms(text):
    with pytest.raises(ValueError):
        minutes_release.parse_delay(text)


def test_delay_defaults_to_48_hours(tmp_path, monkeypatch):
    monkeypatch.delenv("REFLECTION_DELAY", raising=False)
    assert minutes_release.reflection_delay(tmp_path) == timedelta(hours=48)


def test_delay_is_read_from_dotenv(tmp_path, monkeypatch):
    monkeypatch.delenv("REFLECTION_DELAY", raising=False)
    (tmp_path / ".env").write_text("SECRET=x\nREFLECTION_DELAY=7d\n", encoding="utf-8")
    assert minutes_release.reflection_delay(tmp_path) == timedelta(days=7)


def test_delay_is_read_from_policy_council_env(tmp_path, monkeypatch):
    monkeypatch.delenv("REFLECTION_DELAY", raising=False)
    (tmp_path / "policy-council.env").write_text(
        "REFLECTION_DELAY=3d\n", encoding="utf-8"
    )
    assert minutes_release.reflection_delay(tmp_path) == timedelta(days=3)


def test_personal_dotenv_overrides_policy_council_env(tmp_path, monkeypatch):
    monkeypatch.delenv("REFLECTION_DELAY", raising=False)
    (tmp_path / "policy-council.env").write_text(
        "REFLECTION_DELAY=3d\n", encoding="utf-8"
    )
    (tmp_path / ".env").write_text("REFLECTION_DELAY=1h\n", encoding="utf-8")
    assert minutes_release.reflection_delay(tmp_path) == timedelta(hours=1)


def test_environment_overrides_dotenv(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text("REFLECTION_DELAY=7d\n", encoding="utf-8")
    monkeypatch.setenv("REFLECTION_DELAY", "1h")
    assert minutes_release.reflection_delay(tmp_path) == timedelta(hours=1)


def test_a_file_is_due_once_its_day_and_the_delay_have_passed():
    due = minutes_release.due_at("2026-12-01-dylrei--feature.md", timedelta(hours=48))
    assert due == datetime(2026, 12, 4, tzinfo=UTC)
    assert minutes_release.due_at("notes.md", timedelta(0)) is None


@pytest.mark.parametrize(
    "name",
    [
        "2026-12-01-dylrei.md",
        "2026-12-01-dylrei-feature.md",
        "2026-12-01-dylrei--Feature.md",
    ],
)
def test_a_file_without_a_session_name_is_never_due(name):
    assert minutes_release.due_at(name, timedelta(0)) is None


def test_handles_and_session_names_may_contain_single_hyphens():
    name = "2026-12-01-some-user--local-working-copy.md"
    assert minutes_release.due_at(name, timedelta(0)) == datetime(
        2026, 12, 2, tzinfo=UTC
    )


def git(*args, cwd):
    return subprocess.run(
        ["git", *args], cwd=cwd, env=GIT_ENV, capture_output=True, text=True, check=True
    ).stdout.strip()


def project(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    git("init", "-q", "-b", "main", cwd=root)
    (root / ".gitignore").write_text(
        ".policy-council/minutes/*/.pending/\n", encoding="utf-8"
    )
    (root / "work.txt").write_text("work\n", encoding="utf-8")
    git("add", "-A", cwd=root)
    git("commit", "-q", "-m", "start", cwd=root)
    git("checkout", "-q", "-b", "claude/feature", cwd=root)
    return root


def pend(root: Path, name: str, text: str) -> Path:
    path = root / ".policy-council" / "minutes" / "jefferson" / ".pending" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def run(root: Path, now: str, *extra: str, monkeypatch) -> int:
    monkeypatch.setenv("REFLECTION_DELAY", "48h")
    for key, value in GIT_ENV.items():
        monkeypatch.setenv(key, value)
    return minutes_release.main(
        ["--root", str(root), "--now", now, "--no-push", *extra]
    )


def test_release_commits_only_due_transcripts_to_the_minutes_branch(
    tmp_path, monkeypatch
):
    root = project(tmp_path)
    pend(root, "2026-12-01-dylrei--feature.md", "old day\n")
    pend(root, "2026-12-03-dylrei--feature.md", "recent day\n")
    (root / "work.txt").write_text("unfinished work\n", encoding="utf-8")

    assert run(root, "2026-12-04T00:00:01Z", monkeypatch=monkeypatch) == 0

    # The feature branch and the working tree are untouched.
    assert git("rev-parse", "--abbrev-ref", "HEAD", cwd=root) == "claude/feature"
    assert git("status", "--porcelain", cwd=root) == "M work.txt"
    # The minutes branch holds only the due transcript, on top of the feature branch.
    files = git("show", "--name-only", "--format=", "claude/feature-minutes", cwd=root)
    assert files == ".policy-council/minutes/jefferson/2026-12-01-dylrei--feature.md"
    assert (
        git(
            "merge-base",
            "--is-ancestor",
            "claude/feature",
            "claude/feature-minutes",
            cwd=root,
        )
        == ""
    )
    shown = git(
        "show",
        "claude/feature-minutes:.policy-council/minutes/jefferson/2026-12-01-dylrei--feature.md",
        cwd=root,
    )
    assert shown == "old day"


def test_release_commits_a_file_again_only_when_it_has_changed(tmp_path, monkeypatch):
    root = project(tmp_path)
    pending = pend(root, "2026-12-01-dylrei--feature.md", "first\n")
    assert run(root, "2026-12-05T00:00:00Z", monkeypatch=monkeypatch) == 0
    first = git("rev-parse", "claude/feature-minutes", cwd=root)

    assert run(root, "2026-12-05T00:00:00Z", monkeypatch=monkeypatch) == 0
    assert git("rev-parse", "claude/feature-minutes", cwd=root) == first

    pending.write_text("first\nsecond\n", encoding="utf-8")
    assert run(root, "2026-12-05T00:00:00Z", monkeypatch=monkeypatch) == 0
    assert git("rev-parse", "claude/feature-minutes~1", cwd=root) == first


def test_dry_run_changes_nothing(tmp_path, monkeypatch, capsys):
    root = project(tmp_path)
    pend(root, "2026-12-01-dylrei--feature.md", "old day\n")
    assert run(root, "2026-12-05T00:00:00Z", "--dry-run", monkeypatch=monkeypatch) == 0
    assert (
        "DUE   .policy-council/minutes/jefferson/.pending/2026-12-01-dylrei--feature.md"
        in (capsys.readouterr().out)
    )
    assert git("branch", "--list", "claude/feature-minutes", cwd=root) == ""


def test_release_refuses_to_run_on_main(tmp_path, monkeypatch, capsys):
    root = project(tmp_path)
    git("checkout", "-q", "main", cwd=root)
    pend(root, "2026-12-01-dylrei--feature.md", "old day\n")
    assert run(root, "2026-12-05T00:00:00Z", monkeypatch=monkeypatch) == 1
    assert "check out a feature branch first" in capsys.readouterr().out
