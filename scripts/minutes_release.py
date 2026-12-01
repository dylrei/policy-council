"""Release council transcripts that are older than the reflection delay (PC-DES-0012).

Transcripts are written to `.policy-council/minutes/<agent>/.pending/YYYY-MM-DD-<user>--<session>.md`
(PC-DES-0018), which git ignores, so they stay on the machine that recorded them. A pending file is due once the day it
covers has ended (UTC) and `REFLECTION_DELAY` more has passed. Releasing copies each due file that
has changed to `.policy-council/minutes/<agent>/` under the same name, on the minutes branch for the
current feature branch (`<branch>-minutes`, created from the feature branch if it doesn't exist),
commits only those files, and pushes the minutes branch. The working tree and the current branch
are left as they are: the commit is made in a temporary git worktree.

`REFLECTION_DELAY` is read from the environment, else from `.env` (only that one value is read),
else defaults to 48 hours. It's a whole number followed by `m`, `h` or `d` (minutes, hours, days),
or a bare number of hours; `0` means no delay.

Run from the project root: `make minutes-release`. Options: `--dry-run` lists what's due without
changing anything; `--no-push` commits without pushing; `--now` sets the current time (ISO 8601),
for testing.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent.parent
MINUTES = Path(".policy-council") / "minutes"
PENDING = ".pending"
DEFAULT_DELAY = "48h"
# YYYY-MM-DD-<github-user>--<session>.md. GitHub handles never contain "--", so the double hyphen
# separates the handle from the session name unambiguously.
FILE_NAME = re.compile(
    r"^(\d{4}-\d{2}-\d{2})-([A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)--([a-z0-9][a-z0-9._-]*)\.md$"
)
DELAY = re.compile(r"^(\d+)([mhd]?)$")
UNITS = {"m": "minutes", "h": "hours", "d": "days", "": "hours"}


def parse_delay(text: str) -> timedelta:
    """Turn a delay such as `48h`, `7d`, `90m`, `24` or `0` into a timedelta."""
    match = DELAY.match(text.strip())
    if not match:
        raise ValueError(
            f"REFLECTION_DELAY {text!r} isn't a whole number followed by m, h or d (e.g. 48h)"
        )
    amount, unit = match.groups()
    return timedelta(**{UNITS[unit]: int(amount)})


def reflection_delay(root: Path) -> timedelta:
    """Read REFLECTION_DELAY from the environment, else `.env`, else use the default."""
    value = os.environ.get("REFLECTION_DELAY")
    if value is None:
        env_file = root / ".env"
        if env_file.is_file():
            value = dotenv_values(env_file).get("REFLECTION_DELAY")
    return parse_delay(value or DEFAULT_DELAY)


def due_at(name: str, delay: timedelta) -> datetime | None:
    """When a transcript file is due: the end of its day (UTC) plus the delay."""
    match = FILE_NAME.match(name)
    if not match:
        return None
    day = date.fromisoformat(match.group(1))
    end_of_day = datetime(day.year, day.month, day.day, tzinfo=UTC) + timedelta(days=1)
    return end_of_day + delay


def pending_files(root: Path) -> list[Path]:
    """Every pending transcript file, for every agent."""
    minutes = root / MINUTES
    if not minutes.is_dir():
        return []
    return sorted(minutes.glob(f"*/{PENDING}/*.md"))


def released_path(pending: Path) -> Path:
    """Where a pending file is released to, relative to the project root."""
    agent = pending.parent.parent.name
    return MINUTES / agent / pending.name


def due_files(
    root: Path, now: datetime, delay: timedelta
) -> tuple[list[Path], list[str]]:
    """Pending files that are due; and warnings for files whose names don't follow the pattern."""
    due, warnings = [], []
    for path in pending_files(root):
        when = due_at(path.name, delay)
        if when is None:
            warnings.append(
                f"skipped {path.relative_to(root)}: not named YYYY-MM-DD-<user>--<session>.md"
            )
        elif now >= when:
            due.append(path)
    return due, warnings


def git(*args: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=False
    )


def checked(result: subprocess.CompletedProcess, what: str) -> str:
    if result.returncode != 0:
        raise RuntimeError(f"{what} failed:\n{result.stdout}{result.stderr}")
    return result.stdout.strip()


def minutes_branch(root: Path) -> tuple[str, str]:
    """The current feature branch and its minutes branch."""
    branch = checked(
        git("rev-parse", "--abbrev-ref", "HEAD", cwd=root), "finding the branch"
    )
    if branch in ("HEAD", "main", "master") or branch.endswith("-minutes"):
        raise RuntimeError(
            f"check out a feature branch first (current: {branch}); minutes branch from it"
        )
    return branch, f"{branch}-minutes"


def release(root: Path, files: list[Path], push: bool) -> str:
    """Commit the changed due files to the minutes branch; return a summary."""
    feature, target = minutes_branch(root)
    exists = git("rev-parse", "--verify", "--quiet", f"refs/heads/{target}", cwd=root)
    start = target if exists.returncode == 0 else feature
    with tempfile.TemporaryDirectory() as scratch:
        tree = Path(scratch) / "minutes"
        checked(
            git("worktree", "add", "--detach", str(tree), start, cwd=root),
            "worktree add",
        )
        try:
            changed = []
            for pending in files:
                dest = tree / released_path(pending)
                if dest.is_file() and dest.read_bytes() == pending.read_bytes():
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(pending, dest)
                changed.append(str(released_path(pending)))
            if not changed:
                return "nothing to release: every due transcript is already committed"
            checked(git("add", "--", *changed, cwd=tree), "git add")
            message = "Release council minutes\n\n" + "\n".join(
                f"- {c}" for c in changed
            )
            checked(git("commit", "-q", "-m", message, cwd=tree), "git commit")
            checked(
                git("branch", "-f", target, "HEAD", cwd=tree),
                "updating the minutes branch",
            )
        finally:
            git("worktree", "remove", "--force", str(tree), cwd=root)
    summary = f"released {len(changed)} file(s) to {target}: " + ", ".join(changed)
    if push:
        checked(git("push", "-q", "-u", "origin", target, cwd=root), "git push")
        summary += f"; pushed {target}"
    return summary


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--dry-run", action="store_true", help="list due files; change nothing"
    )
    parser.add_argument("--no-push", action="store_true", help="commit without pushing")
    parser.add_argument("--now", help="the current time, ISO 8601 (for testing)")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    now = datetime.fromisoformat(args.now) if args.now else datetime.now(UTC)
    if now.tzinfo is None:
        now = now.replace(tzinfo=UTC)
    try:
        delay = reflection_delay(args.root)
        due, warnings = due_files(args.root, now, delay)
        for warning in warnings:
            print(f"WARN  {warning}")
        if args.dry_run:
            for path in due:
                print(f"DUE   {path.relative_to(args.root)}")
            print(f"{len(due)} file(s) due (REFLECTION_DELAY {delay})")
            return 0
        if not due:
            print(f"nothing due (REFLECTION_DELAY {delay})")
            return 0
        print(release(args.root, due, push=not args.no_push))
    except (RuntimeError, ValueError) as error:
        print(f"FAIL  {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
