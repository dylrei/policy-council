"""Start a council agent in Advise mode (LA-DES-0026, LA-DES-0027).

Run by `make advise`, in policy-council or in a DevRoot. Without a question, it starts an
interactive session for a person. With `--question`, it answers once and exits, so another agent
may run it: the answer goes to standard output, and the session's ID to standard error, as
`session: <id>`, to pass back with `--session` for a follow-up in the same conversation.

Advise mode is Claude Code only for now: Mistral Vibe has no documented way to add to its system
prompt.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Only the transcript may be written; nothing may be committed or pushed (LA-REQ-0021).
ALLOWED = ("Read", "Glob", "Grep", "Edit(./.policy-council/minutes/**)")
DISALLOWED = (
    "NotebookEdit",
    "Bash(git add *)",
    "Bash(git commit *)",
    "Bash(git push *)",
    "Bash(gh *)",
)


def profile_in(folder: Path, agent: str) -> Path | None:
    """An agent's profile in its folder: `<NAME>.md`, or `PROFILE.md` (LA-DES-0028)."""
    if not folder.is_dir():
        return None
    for path in sorted(folder.glob("*.md")):
        if path.stem.lower() == agent.lower():
            return path
    profile = folder / "PROFILE.md"
    return profile if profile.is_file() else None


def system_prompt(core: Path, profile: Path, advise: Path) -> str:
    return "\n".join(
        path.read_text(encoding="utf-8") for path in (core, profile, advise)
    )


def command(
    prompt: str, question: str | None = None, session: str | None = None
) -> list[str]:
    """The Claude Code command for an agent in Advise mode."""
    command = ["claude", "--append-system-prompt", prompt]
    command += ["--allowedTools", *ALLOWED, "--disallowedTools", *DISALLOWED]
    if question is None:
        return command
    command += ["--print", "--output-format", "json"]
    if session:
        command += ["--resume", session]
    return command + [question]


def answer(output: str) -> tuple[str, str]:
    """The answer and session ID from Claude Code's JSON output."""
    data = json.loads(output)
    return str(data.get("result", "")), str(data.get("session_id", ""))


def run(
    prompt: str, question: str | None, session: str | None, env: dict[str, str]
) -> int:
    argv = command(prompt, question, session)
    if question is None:
        os.execvpe(argv[0], argv, env)
    result = subprocess.run(argv, env=env, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        print(result.stderr.strip() or result.stdout.strip(), file=sys.stderr)
        return result.returncode
    text, session_id = answer(result.stdout)
    print(text)
    print(f"session: {session_id}", file=sys.stderr)
    return 0


def main(argv: list[str]) -> int:
    """policy-council's `make advise`: profiles are in `.policy-council/<agent>/`."""
    parser = argparse.ArgumentParser(prog="advise.py", description=__doc__)
    parser.add_argument(
        "--agent", help="the agent to consult; the Primary Agent by default"
    )
    parser.add_argument("--primary", required=True, help="the council's Primary Agent")
    parser.add_argument("--question", help="answer this once, and exit")
    parser.add_argument(
        "--session", help="continue this session, from an earlier answer"
    )
    options = parser.parse_args(argv)
    agent = (options.agent or options.primary).lower()
    council = ROOT / ".policy-council"
    profile = profile_in(council / agent, agent)
    if profile is None or not re.fullmatch(r"[a-z0-9-]+", agent):
        print(
            f"advise: no profile for {agent} in .policy-council/{agent}/",
            file=sys.stderr,
        )
        return 1
    prompt = system_prompt(council / "CORE.md", profile, council / "ADVISE.md")
    env = {**os.environ, "POLICY_COUNCIL_AGENT": agent}
    return run(prompt, options.question, options.session, env)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
