"""Bootstrap a DevRoot: the first of the two phases of setting one up (LA-DES-0014).

Run by a person, from a policy-council working copy, with `make bootstrap-devroot`. It:

1. checks that it's run from a working copy whose `origin` URL contains "policy-council"
   (LA-REQ-0013);
2. asks for `DEV_ROOT`, and checks that it exists and is empty, apart from `.env`, `.env.local` and the
   operating system's metadata files and `.idea` (LA-REQ-0019);
3. reads its settings from the environment and `DEV_ROOT`'s `.env.local` and `.env`, in that order
   of precedence (LA-REQ-0015);
4. clones the framework at its branch into `repos/framework`, and checks it has a DevRoot template;
5. clones the community Jefferson, without credentials, into `repos/community/jefferson`;
6. asks which tool to use for the setup session;
7. copies the template into `DEV_ROOT`; and
8. advises the person to start the Community Jefferson there, which configures the DevRoot
   (the second phase), with more help on request.

No agent reads `.env` or `.env.local`; this script does.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from dotenv import dotenv_values

# Settings, and their defaults when neither the environment nor the env files set them
# (LA-DES-0016).
DEFAULTS = {
    "POLICY_FRAMEWORK_URL": "https://github.com/dylrei/policy-council",
    "POLICY_FRAMEWORK_BRANCH": "main",
    "POLICY_AGENT_JEFFERSON_URL": "https://github.com/dylrei/jefferson",
}
ENV_FILES = (".env", ".env.local")
# The operating system's metadata files, which don't stop a directory being empty.
METADATA = {".DS_Store", ".localized", "Thumbs.db", "desktop.ini"}
# Folders an IDE makes when the directory is opened in it (LA-DES-0024).
IDE_FOLDERS = {".idea"}
TEMPLATE = "devroot-template"
REQUIRED = ("Makefile", "AGENTS.md", "policy-council.md")
TOOLS = {"claude": "Claude Code", "vibe": "Mistral Vibe"}


class BootstrapError(RuntimeError):
    pass


def origin_url(directory: Path) -> str:
    """The `origin` URL of the working copy at directory, or "" if there isn't one."""
    result = subprocess.run(
        ["git", "-C", str(directory), "config", "--get", "remote.origin.url"],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def check_working_copy(directory: Path) -> None:
    """Refuse to run anywhere but a policy-council working copy (LA-REQ-0013)."""
    if "policy-council" not in origin_url(directory):
        raise BootstrapError(
            "run this from a working copy of policy-council; for now, that's the only way to "
            "bootstrap a DevRoot"
        )


def check_eligible(dev_root: Path) -> None:
    """Refuse a DEV_ROOT holding anything but env, metadata and IDE files (LA-REQ-0019)."""
    if not dev_root.exists():
        raise BootstrapError(
            f"{dev_root} doesn't exist; make it first, then run this again"
        )
    if not dev_root.is_dir():
        raise BootstrapError(f"{dev_root} isn't a directory")
    others = sorted(
        path.name
        for path in dev_root.iterdir()
        if path.name not in ENV_FILES
        and path.name not in METADATA
        and path.name not in IDE_FOLDERS
        and not path.name.startswith("._")
    )
    if others:
        raise BootstrapError(
            f"{dev_root} isn't empty, so it can't become a DevRoot. It may hold only .env, "
            f".env.local, metadata files such as .DS_Store and .idea, but it holds: {', '.join(others)}"
        )


def read_settings(dev_root: Path, environ: dict[str, str]) -> dict[str, str]:
    """The bootstrap's settings (LA-REQ-0015): environment, then .env.local, then .env, then
    the defaults. Only DEV_ROOT's env files are read."""
    files: dict[str, str] = {}
    for name in ENV_FILES:  # .env.local is read last, so it overrides .env.
        path = dev_root / name
        if path.is_file():
            files.update(
                {key: value for key, value in dotenv_values(path).items() if value}
            )
    return {
        key: environ.get(key) or files.get(key) or default
        for key, default in DEFAULTS.items()
    }


def anonymous_env(environ: dict[str, str]) -> dict[str, str]:
    """An environment in which git uses no credentials and never prompts for them."""
    env = dict(environ)
    start = int(env.get("GIT_CONFIG_COUNT", "0") or 0)
    env[f"GIT_CONFIG_KEY_{start}"] = "credential.helper"
    env[f"GIT_CONFIG_VALUE_{start}"] = ""
    env["GIT_CONFIG_COUNT"] = str(start + 1)
    env["GIT_TERMINAL_PROMPT"] = "0"
    return env


def clone(
    url: str, target: Path, env: dict[str, str], branch: str | None = None
) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    command = ["git", "clone", "--quiet"]
    command += ["--branch", branch] if branch else []
    result = subprocess.run(
        [*command, url, str(target)],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        where = f" (branch {branch})" if branch else ""
        raise BootstrapError(
            f"couldn't clone {url}{where} into {target}: {result.stderr.strip()}"
        )


def check_template(framework: Path, url: str, branch: str) -> Path:
    template = framework / TEMPLATE
    missing = [name for name in REQUIRED if not (template / name).is_file()]
    if missing:
        raise BootstrapError(
            f"the framework cloned from {url} (branch {branch}) has no DevRoot template: "
            f"{TEMPLATE}/ is missing {', '.join(missing)}. Check POLICY_FRAMEWORK_URL and "
            f"POLICY_FRAMEWORK_BRANCH in .env.local or .env."
        )
    return template


def copy_template(template: Path, dev_root: Path) -> list[str]:
    copied = []
    for path in sorted(template.iterdir()):
        target = dev_root / path.name
        if path.is_dir():
            shutil.copytree(path, target)
        else:
            shutil.copy2(path, target)
        copied.append(path.name)
    return copied


def bootstrap(
    dev_root: Path, ask_tool, environ: dict[str, str]
) -> tuple[str, list[str]]:
    """Prepare dev_root; returns the chosen tool and what was done."""
    check_eligible(dev_root)
    try:
        return prepare(dev_root, ask_tool, environ)
    except BootstrapError as error:
        raise BootstrapError(
            f"{error}\nWhat was done so far is left in {dev_root}. Empty it, apart from .env and "
            f".env.local, before running this again."
        ) from error


def prepare(dev_root: Path, ask_tool, environ: dict[str, str]) -> tuple[str, list[str]]:
    values = read_settings(dev_root, environ)
    env = anonymous_env(environ)
    done = []
    framework = dev_root / "repos" / "framework"
    url, branch = values["POLICY_FRAMEWORK_URL"], values["POLICY_FRAMEWORK_BRANCH"]
    clone(url, framework, env, branch)
    done.append(f"cloned {url} (branch {branch}) into repos/framework")
    template = check_template(framework, url, branch)
    jefferson = values["POLICY_AGENT_JEFFERSON_URL"]
    clone(jefferson, dev_root / "repos" / "community" / "jefferson", env)
    done.append(f"cloned {jefferson} into repos/community/jefferson")
    tool = ask_tool()
    copied = copy_template(template, dev_root)
    done.append(f"copied {', '.join(copied)} from repos/framework/{TEMPLATE}")
    (dev_root / ".policy-council" / "minutes" / "jefferson").mkdir(
        parents=True, exist_ok=True
    )
    done.append("made .policy-council/minutes/jefferson/")
    return tool, done


def advice(dev_root: Path, tool: str) -> str:
    tool_arg = "" if tool == "claude" else f" TOOL={tool}"
    return (
        f"Next, start the Community Jefferson that sets up this DevRoot, with {TOOLS[tool]}:\n\n"
        f"    cd {dev_root} && make setup{tool_arg}\n"
    )


MORE_HELP = """\
The Community Jefferson guides you through choosing and configuring the DevRoot's Primary Agent
(LA-DES-0014). Have ready:
- the Primary Agent's public and private repository URLs; there are no defaults (LA-DES-0017);
- whether the Primary Agent has a GitHub App installed on both repositories, and its identifiers;
- which tool you'll use for the Primary Agent's sessions.

It keeps its transcripts in .policy-council/minutes/jefferson/, uncommitted (LA-DES-0023), and
its task is done when the DevRoot Diagnostic passes (LA-DES-0021).
"""


def ask(question: str, choices: tuple[str, ...], default: str) -> str:
    while True:
        answer = input(f"{question} [{'/'.join(choices)}, default {default}]: ").strip()
        answer = answer.lower() or default
        if answer in choices:
            return answer
        print(f"Please answer one of: {', '.join(choices)}")


def parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bootstrap_devroot.py", description=__doc__)
    parser.add_argument("--dev-root", help="the directory to make a DevRoot")
    parser.add_argument("--tool", choices=tuple(TOOLS), help="the tool for setting up")
    return parser


def main(argv: list[str]) -> int:
    options = parser().parse_args(argv)
    interactive = sys.stdin.isatty()
    try:
        check_working_copy(Path.cwd())
        dev_root = options.dev_root
        if not dev_root:
            if not interactive:
                raise BootstrapError("missing --dev-root")
            dev_root = input("Directory to make a DevRoot (DEV_ROOT): ").strip()
        dev_root = Path(dev_root).expanduser().resolve()

        def ask_tool() -> str:
            if options.tool:
                return options.tool
            if not interactive:
                return "claude"
            return ask(
                "Set up with Claude Code or Mistral Vibe?", tuple(TOOLS), "claude"
            )

        tool, done = bootstrap(dev_root, ask_tool, dict(os.environ))
    except BootstrapError as error:
        print(f"bootstrap: {error}", file=sys.stderr)
        return 1
    for line in done:
        print(f"bootstrap: {line}")
    print()
    print(advice(dev_root, tool))
    if interactive and ask("More about what happens next?", ("y", "n"), "n") == "y":
        print()
        print(MORE_HELP)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
