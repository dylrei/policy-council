"""Read-only check that a project's tooling and agent configuration are set up correctly.

Prints PASS / WARN / FAIL lines and exits 1 if anything FAILs. Changes nothing.
Run from the project root: `make doctor`.
"""

import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = 0


def report(ok: bool, message: str, warn_only: bool = False) -> None:
    global failures
    if ok:
        print(f"PASS  {message}")
    elif warn_only:
        print(f"WARN  {message}")
    else:
        failures += 1
        print(f"FAIL  {message}")


def check_tooling() -> None:
    report(
        sys.version_info >= (3, 14),
        f"Python >= 3.14 (running {sys.version.split()[0]})",
    )
    report(shutil.which("uv") is not None, "uv is installed")
    lock = ROOT / "uv.lock"
    if not lock.exists():
        report(
            False, "uv.lock exists (run `make install` to create it)", warn_only=True
        )
    else:
        result = subprocess.run(
            ["uv", "lock", "--check"], cwd=ROOT, capture_output=True, check=False
        )
        report(result.returncode == 0, "uv.lock is up to date with pyproject.toml")


def check_git() -> None:
    git = ROOT / ".git"
    report(git.exists(), "project is a git repository (run `git init`)")
    hook = git / "hooks" / "pre-commit"
    report(
        hook.exists(),
        "pre-commit hook is installed (run `make install`)",
        warn_only=True,
    )
    config = ROOT / ".pre-commit-config.yaml"
    report(config.exists(), ".pre-commit-config.yaml exists", warn_only=True)


def check_agent_config() -> None:
    report((ROOT / "AGENTS.md").exists(), "AGENTS.md exists")
    claude_md = ROOT / "CLAUDE.md"
    first = claude_md.read_text().strip().splitlines()[:1] if claude_md.exists() else []
    report(first == ["@AGENTS.md"], "CLAUDE.md starts with `@AGENTS.md`")
    try:
        json.loads((ROOT / ".claude" / "settings.json").read_text())
        report(True, ".claude/settings.json parses")
    except (OSError, ValueError) as exc:
        report(False, f".claude/settings.json parses ({exc})")
    try:
        tomllib.loads((ROOT / ".vibe" / "config.toml").read_text())
        report(True, ".vibe/config.toml parses")
    except (OSError, ValueError) as exc:
        report(False, f".vibe/config.toml parses ({exc})")
    link = ROOT / ".claude" / "skills"
    target = ROOT / ".agents" / "skills"
    ok = link.is_symlink() and link.resolve() == target.resolve() and target.is_dir()
    report(
        ok,
        ".claude/skills is a symlink to .agents/skills (Windows: enable core.symlinks)",
    )


def main() -> int:
    check_tooling()
    check_git()
    check_agent_config()
    parity = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "agent_config_check.py")], check=False
    )
    if parity.returncode != 0:
        global failures
        failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
