"""Tests traced to the requirements in `requirements/dev-template.md` (prefix DEV)."""

import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def claude_permissions(kind: str) -> set[str]:
    settings = json.loads(
        (ROOT / ".claude" / "settings.json").read_text(encoding="utf-8")
    )
    return set(settings["permissions"][kind])


def claude_deny() -> set[str]:
    return claude_permissions("deny")


def claude_allow() -> set[str]:
    return claude_permissions("allow")


def vibe_config() -> dict:
    return tomllib.loads((ROOT / ".vibe" / "config.toml").read_text(encoding="utf-8"))


# Git runs isolated from the user's and the machine's configuration (signing, hooks, default
# branch), with identity supplied through the environment rather than `git config`.
GIT_ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_AUTHOR_NAME": "Requirement Test",
    "GIT_AUTHOR_EMAIL": "requirement-test@example.invalid",
    "GIT_COMMITTER_NAME": "Requirement Test",
    "GIT_COMMITTER_EMAIL": "requirement-test@example.invalid",
    "GIT_TERMINAL_PROMPT": "0",
}


def run(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        args, cwd=cwd, env=GIT_ENV, capture_output=True, text=True, check=check
    )


def commit_file(repo: Path, name: str, text: str, message: str) -> None:
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    run(repo, "git", "add", name)
    run(repo, "git", "commit", "-q", "-m", message)


def new_repo(path: Path) -> Path:
    path.mkdir()
    run(path, "git", "init", "-q", "-b", "main")
    return path


def merge_in_progress(repo: Path) -> bool:
    check = run(repo, "git", "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False)
    return check.returncode == 0


def design_check_in(root: Path, files: dict[str, str]) -> subprocess.CompletedProcess:
    """Run this repo's `scripts/design_check.py` against a throwaway tree of `files`."""
    (root / "scripts").mkdir(parents=True)
    shutil.copy(
        ROOT / "scripts" / "design_check.py", root / "scripts" / "design_check.py"
    )
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(root / "scripts" / "design_check.py")],
        capture_output=True,
        text=True,
        check=False,
    )


DESIGN_XX = "# Example\n\nPrefix: XX\n\nAn example design file.\n"


def requirements_xx(*entries: tuple[str, str]) -> str:
    """Build a requirements file from (identifier, status) pairs."""
    body = "".join(
        f"### {ident}\n**Status:** {status}\n\nThe system MUST do something.\n\n"
        for ident, status in entries
    )
    return f"# Example: requirements\n\nPrefix: XX\n\nRequirements.\n\n{body}"


def traced_tests(*idents: str, skipped: bool = False) -> str:
    skip = '@pytest.mark.skip(reason="later")\n' if skipped else ""
    tests = "".join(
        f'\n\n{skip}@pytest.mark.requirement("{ident}")\ndef test_{n}():\n    pass\n'
        for n, ident in enumerate(idents)
    )
    return f"import pytest{tests}"


@pytest.mark.requirement("DEV-REQ-0001")
def test_dev_req_0001_vendor_neutral_with_thin_adapters():
    assert (ROOT / "AGENTS.md").is_file()
    claude_md = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    assert claude_md.splitlines()[0] == "@AGENTS.md"
    skills = ROOT / ".claude" / "skills"
    assert skills.is_symlink()
    assert skills.resolve() == (ROOT / ".agents" / "skills").resolve()
    assert ".agents/skills" in vibe_config()["skill_paths"]


@pytest.mark.requirement("DEV-REQ-0002")
def test_dev_req_0002_personal_settings_are_ignored():
    ignored = {
        line.strip()
        for line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    }
    assert {".claude/settings.local.json", "CLAUDE.local.md"} <= ignored
    assert not {".claude", ".claude/", ".vibe", ".vibe/"} & ignored


@pytest.mark.requirement("DEV-REQ-0003")
def test_dev_req_0003_template_updates_merge_repeatedly(tmp_path: Path):
    """Adopt a template once, then pull template changes into the project twice.

    Covers the scripted mechanism (`make pull-and-merge-template` and git). Following
    README-ADOPT.md and choosing "Create a merge commit" on GitHub remain manual.
    """
    template = new_repo(tmp_path / "template")
    script = "scripts/pull_and_merge_template.sh"
    (template / "scripts").mkdir()
    shutil.copy(ROOT / script, template / script)
    run(template, "git", "add", script)
    commit_file(template, "shared.txt", "v1\n", "Template v1")

    # First merge, by hand, as README-ADOPT.md steps 1-8 describe.
    project = new_repo(tmp_path / "project")
    commit_file(project, "app.txt", "project\n", "Project start")
    run(project, "git", "switch", "-q", "-c", "adopt-template")
    run(project, "git", "remote", "add", "template", str(template))
    run(project, "git", "fetch", "-q", "template")
    run(
        project,
        "git",
        "merge",
        "-q",
        "--no-ff",
        "--no-commit",
        "--allow-unrelated-histories",
        "template/main",
    )
    run(project, "git", "commit", "-q", "-m", "Adopt template")

    # Later updates, twice: each merges without committing, and leaves the commit to a person.
    for n, version in enumerate(["v2\n", "v3\n"], start=1):
        commit_file(template, "shared.txt", version, f"Template {version.strip()}")
        run(project, "git", "switch", "-q", "-c", f"template-update-{n}")
        head = run(project, "git", "rev-parse", "HEAD").stdout
        result = run(project, "sh", script, check=False)
        assert result.returncode == 0, result.stdout + result.stderr
        assert merge_in_progress(project)
        assert run(project, "git", "rev-parse", "HEAD").stdout == head
        run(project, "git", "commit", "-q", "--no-edit")
        assert (project / "shared.txt").read_text(encoding="utf-8") == version

    result = run(project, "sh", script, check=False)
    assert result.returncode == 0
    assert "Already up to date" in result.stdout

    # A conflicting change stops the merge and leaves it for a person to resolve.
    commit_file(project, "shared.txt", "local\n", "Local change")
    commit_file(template, "shared.txt", "upstream\n", "Template upstream")
    result = run(project, "sh", script, check=False)
    assert result.returncode == 1
    assert "CONFLICT" in result.stdout
    assert merge_in_progress(project)


@pytest.mark.requirement("DEV-REQ-0004")
def test_dev_req_0004_only_uv_installs_packages():
    assert {"Bash(pip *)", "Bash(pip3 *)", "Bash(uvx *)"} <= claude_deny()
    assert {"pip", "pip3", "uvx"} <= set(vibe_config()["tools"]["bash"]["denylist"])


@pytest.mark.requirement("DEV-REQ-0006")
def test_dev_req_0006_every_active_requirement_is_traced(tmp_path: Path):
    reqs = requirements_xx(("XX-REQ-0001", "Active"), ("XX-REQ-0002", "Active"))
    files = {"design/x.md": DESIGN_XX, "requirements/x.md": reqs}

    untraced = design_check_in(
        tmp_path / "untraced",
        {**files, "tests/requirements/test_x.py": traced_tests("XX-REQ-0001")},
    )
    assert untraced.returncode == 1
    assert "XX-REQ-0002 is active but no test traces to it" in untraced.stdout

    traced_by_skipped_test = design_check_in(
        tmp_path / "traced",
        {
            **files,
            "tests/requirements/test_x.py": traced_tests("XX-REQ-0001"),
            "tests/test_y.py": traced_tests("XX-REQ-0002", skipped=True),
        },
    )
    assert traced_by_skipped_test.returncode == 0, traced_by_skipped_test.stdout


def makefile_recipe(target: str) -> list[str]:
    lines = (ROOT / "Makefile").read_text(encoding="utf-8").splitlines()
    start = lines.index(f"{target}:") + 1
    recipe = []
    for line in lines[start:]:
        if not line.startswith("\t"):
            break
        recipe.append(line.strip())
    return recipe


def runxfail_for(base_ref: str | None, tmp_path: Path) -> str:
    """The pytest option `make test-gha` uses for a pull request into `base_ref`, or a push."""
    env = {k: v for k, v in os.environ.items() if k != "GITHUB_BASE_REF"}
    if base_ref is not None:
        env["GITHUB_BASE_REF"] = base_ref
    # A makefile that includes the project's, since macOS's make has no `--eval`.
    probe = tmp_path / "probe.mk"
    probe.write_text(
        f"include {ROOT / 'Makefile'}\nprint-runxfail:\n\t@echo '$(RUNXFAIL)'\n",
        encoding="utf-8",
    )
    command = ["make", "--no-print-directory", "-f", str(probe), "print-runxfail"]
    result = subprocess.run(
        command, cwd=ROOT, env=env, capture_output=True, text=True, check=True
    )
    return result.stdout.strip()


@pytest.mark.requirement("DEV-REQ-0028")
def test_dev_req_0028_ci_gate_fails_on_unimplemented_requirement_tests_into_main(
    tmp_path: Path,
):
    recipe = makefile_recipe("test-gha")
    assert any("pytest" in line and "$(RUNXFAIL)" in line for line in recipe)
    # Strict on a push (no base) and on a pull request into main; lenient elsewhere.
    assert runxfail_for(None, tmp_path) == "--runxfail"
    assert runxfail_for("", tmp_path) == "--runxfail"
    assert runxfail_for("main", tmp_path) == "--runxfail"
    assert runxfail_for("agent/devroot", tmp_path) == ""
    assert runxfail_for("release", tmp_path) == ""

    ini = tmp_path / "pytest.ini"
    ini.write_text("[pytest]\n", encoding="utf-8")
    test_file = tmp_path / "test_unimplemented.py"

    def pytest_run(decorator: str, *options: str) -> int:
        test_file.write_text(
            f"import pytest\n\n{decorator}\ndef test_x():\n    raise NotImplementedError\n",
            encoding="utf-8",
        )
        command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
        command += ["-c", str(ini), *options, str(test_file)]
        result = subprocess.run(
            command, cwd=tmp_path, capture_output=True, text=True, check=False
        )
        return result.returncode

    xfail = '@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")'
    skip = '@pytest.mark.skip(reason="deferred")'
    assert pytest_run(xfail) == 0, "the local gate (make test, make check) should pass"
    assert pytest_run(xfail, "--runxfail") != 0, "the CI gate should fail"
    assert pytest_run(skip, "--runxfail") == 0, "unless the test is explicitly skipped"


@pytest.mark.requirement("DEV-REQ-0008")
def test_dev_req_0008_identifiers_are_never_reused(tmp_path: Path):
    base = {
        "design/x.md": DESIGN_XX,
        "tests/requirements/test_x.py": traced_tests("XX-REQ-0002"),
    }
    retired = ("XX-REQ-0001", "Retired. Removed: no longer needed.")
    active = ("XX-REQ-0002", "Active")

    retired_kept = design_check_in(
        tmp_path / "kept",
        {**base, "requirements/x.md": requirements_xx(retired, active)},
    )
    assert retired_kept.returncode == 0, retired_kept.stdout

    retired_deleted = design_check_in(
        tmp_path / "deleted", {**base, "requirements/x.md": requirements_xx(active)}
    )
    assert retired_deleted.returncode == 1
    assert "no gaps or repeats" in retired_deleted.stdout

    reused = requirements_xx(retired, ("XX-REQ-0001", "Active"), active)
    reused_result = design_check_in(
        tmp_path / "reused", {**base, "requirements/x.md": reused}
    )
    assert reused_result.returncode == 1
    assert "no gaps or repeats" in reused_result.stdout


def design_xx(*decisions: tuple[str, str]) -> str:
    """Build a design file from (identifier, body) pairs."""
    body = "".join(
        f"### {ident}. A decision\n\n{text}\n\n" for ident, text in decisions
    )
    return (
        f"# Example\n\nPrefix: XX\n\nAn example design file.\n\n## Decisions\n\n{body}"
    )


@pytest.mark.requirement("DEV-REQ-0009")
def test_dev_req_0009_decision_identifiers_are_never_reused(tmp_path: Path):
    superseded = ("XX-DES-0001", "*Superseded by XX-DES-0002.*")
    current = ("XX-DES-0002", "Replaces XX-DES-0001.")

    kept = design_check_in(
        tmp_path / "kept", {"design/x.md": design_xx(superseded, current)}
    )
    assert kept.returncode == 0, kept.stdout

    deleted = design_check_in(
        tmp_path / "deleted", {"design/x.md": design_xx(("XX-DES-0002", "Current."))}
    )
    assert deleted.returncode == 1
    assert "no gaps or repeats" in deleted.stdout

    reused = design_xx(superseded, ("XX-DES-0001", "Reused."), current)
    reused_result = design_check_in(tmp_path / "reused", {"design/x.md": reused})
    assert reused_result.returncode == 1
    assert "no gaps or repeats" in reused_result.stdout

    old_style = design_check_in(
        tmp_path / "old", {"design/x.md": design_xx(("XX-DES-0001", "See D-1."))}
    )
    assert old_style.returncode == 1
    assert "old-style decision label D-1" in old_style.stdout


def design_with_use_cases(*use_cases: tuple[str, str]) -> str:
    """Build a design file from (identifier, description) use case pairs."""
    items = "".join(f"- **{ident}.** {text}\n" for ident, text in use_cases)
    return (
        f"# Example\n\nPrefix: XX\n\nAn example design file.\n\n## Use cases\n\n{items}"
    )


@pytest.mark.requirement("DEV-REQ-0010")
def test_dev_req_0010_use_case_identifiers_are_never_reused(tmp_path: Path):
    first = ("XX-USE-0001", "Do the first thing.")
    second = ("XX-USE-0002", "Do the second thing.")

    kept = design_check_in(
        tmp_path / "kept", {"design/x.md": design_with_use_cases(first, second)}
    )
    assert kept.returncode == 0, kept.stdout

    deleted = design_check_in(
        tmp_path / "deleted", {"design/x.md": design_with_use_cases(second)}
    )
    assert deleted.returncode == 1
    assert "no gaps or repeats" in deleted.stdout

    reused = design_with_use_cases(first, ("XX-USE-0001", "Reused."), second)
    reused_result = design_check_in(tmp_path / "reused", {"design/x.md": reused})
    assert reused_result.returncode == 1
    assert "no gaps or repeats" in reused_result.stdout

    old_style = design_with_use_cases(("XX-USE-0001", "Like UC-1."))
    old_result = design_check_in(tmp_path / "old", {"design/x.md": old_style})
    assert old_result.returncode == 1
    assert "old-style use case label UC-1" in old_result.stdout

    undefined = design_with_use_cases(("XX-USE-0001", "See XX-USE-0009."))
    undefined_result = design_check_in(
        tmp_path / "undefined", {"design/x.md": undefined}
    )
    assert undefined_result.returncode == 1
    assert "XX-USE-0009 isn't defined" in undefined_result.stdout


@pytest.mark.requirement("DEV-REQ-0011")
def test_dev_req_0011_agent_permissions_are_equivalent(tmp_path: Path):
    script = ROOT / "scripts" / "agent_config_check.py"
    current = subprocess.run(
        [sys.executable, str(script)], capture_output=True, text=True, check=False
    )
    assert current.returncode == 0, current.stdout

    # A copy where Vibe loses one deny rule that Claude Code still has must fail the check.
    for name in (
        "scripts/agent_config_check.py",
        ".claude/settings.json",
        ".vibe/config.toml",
    ):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, tmp_path / name)
    vibe = tmp_path / ".vibe" / "config.toml"
    text = vibe.read_text(encoding="utf-8")
    assert '  "uvx",\n' in text
    vibe.write_text(text.replace('  "uvx",\n', "", 1), encoding="utf-8")
    drifted = subprocess.run(
        [sys.executable, str(tmp_path / "scripts" / "agent_config_check.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert drifted.returncode == 1
    assert "uvx" in drifted.stdout

    # Named as an argument, another folder's settings (e.g. a DevRoot's) are checked instead.
    other = tmp_path / "other"
    for name in (".claude/settings.json", ".vibe/config.toml"):
        (other / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(tmp_path / name, other / name)
    named = subprocess.run(
        [sys.executable, str(script), str(other)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert named.returncode == 1
    assert "uvx" in named.stdout
    missing = subprocess.run(
        [sys.executable, str(script), str(tmp_path / "missing")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert missing.returncode == 1
    assert "doesn't exist" in missing.stdout


def human_only_targets() -> list[str]:
    """Targets whose Makefile description is marked `(HUMAN ONLY)`."""
    targets = []
    for line in (ROOT / "Makefile").read_text(encoding="utf-8").splitlines():
        if line.startswith("## ") and "(HUMAN ONLY)" in line:
            targets.append(line[3:].split()[0])
    return targets


@pytest.mark.requirement("DEV-REQ-0012")
def test_dev_req_0012_agents_cannot_run_human_only_targets():
    targets = human_only_targets()
    assert {
        "test-debug",
        "claude",
        "vibe",
        "pull-and-merge-template",
        "export-and-push-template-changes",
    } <= set(targets)
    deny = claude_deny()
    vibe_deny = set(vibe_config()["tools"]["bash"]["denylist"])
    for target in targets:
        assert {f"Bash(make {target})", f"Bash(make {target} *)"} <= deny, target
        assert f"make {target}" in vibe_deny, target


AGENT_BEHAVIOR = (
    "Testing agent behavior is outside the current scope of this repository's tests"
)


@pytest.mark.requirement("DEV-REQ-0013")
@pytest.mark.skip(reason=AGENT_BEHAVIOR)
def test_dev_req_0013_agents_follow_the_instruction_vocabulary():
    """A real test would give an agent "suggest", "adopt" and "I want" requests and check that
    it edits nothing, makes the change, or asks questions and proposes a plan, respectively."""


@pytest.mark.requirement("DEV-REQ-0014")
@pytest.mark.skip(reason=AGENT_BEHAVIOR)
def test_dev_req_0014_agents_record_only_agreed_decisions_and_requirements():
    """A real test would run an agent through a design discussion and check that the design and
    requirements files change only for what the user agreed to."""


# Configuration files that each AI coding tool reads from a repository.
TOOL_ADAPTERS = {
    "Claude Code": ["CLAUDE.md", ".claude/settings.json"],
    "Mistral Vibe": [".vibe/config.toml"],
}
UNAPPROVED_TOOL_FILES = [
    ".cursor",
    ".cursorrules",
    ".github/copilot-instructions.md",
    ".github/instructions",
    ".windsurf",
    ".windsurfrules",
    "GEMINI.md",
    ".gemini",
    ".codex",
    ".aider.conf.yml",
    ".continue",
    ".clinerules",
]


@pytest.mark.requirement("DEV-REQ-0015")
def test_dev_req_0015_only_approved_tools_are_configured():
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    section = agents.split("## Approved AI tools", 1)[1].split("\n## ", 1)[0]
    sentence = next(line for line in section.splitlines() if "are approved" in line)
    approved = set(re.findall(r"\*\*(.+?)\*\*", sentence))
    assert approved == set(TOOL_ADAPTERS)
    for tool, files in TOOL_ADAPTERS.items():
        for name in files:
            assert (ROOT / name).exists(), f"{tool}: {name} is missing"
    present = [name for name in UNAPPROVED_TOOL_FILES if (ROOT / name).exists()]
    assert not present, f"configuration for unapproved tools: {present}"


@pytest.mark.requirement("DEV-REQ-0020")
def test_dev_req_0020_superseded_decisions_are_struck_through(tmp_path: Path):
    pointer = "*Superseded by XX-DES-0002.*"
    current = ("XX-DES-0002", "Replaces XX-DES-0001.")

    unstruck = design_check_in(
        tmp_path / "unstruck",
        {"design/x.md": design_xx(("XX-DES-0001", f"{pointer}\n\nOld text."), current)},
    )
    assert unstruck.returncode == 1
    assert (
        "XX-DES-0001 is superseded, but a paragraph of it isn't struck"
        in unstruck.stdout
    )

    struck = design_check_in(
        tmp_path / "struck",
        {
            "design/x.md": design_xx(
                ("XX-DES-0001", f"{pointer}\n\n~~Old text.~~"), current
            )
        },
    )
    assert struck.returncode == 0, struck.stdout

    # A superseded final decision's body ends at the next "##" heading, so the Open questions
    # after it aren't treated as part of it. (Here the final decision is superseded by an
    # earlier one, which keeps identifiers in order.)
    last = design_xx(
        ("XX-DES-0001", "Replaces XX-DES-0002."),
        ("XX-DES-0002", "*Superseded by XX-DES-0001.*\n\n~~Old text.~~"),
    )
    last_with_questions = design_check_in(
        tmp_path / "last",
        {"design/x.md": last + "## Open questions\n\n- Still open.\n"},
    )
    assert last_with_questions.returncode == 0, last_with_questions.stdout


def shorthand(*rows: tuple[str, str]) -> str:
    table = "".join(f"| {directive} | `{name}` |\n" for directive, name in rows)
    return (
        "# Design shorthand\n\nShort directives.\n\n"
        f"| Directive | Design file |\n|---|---|\n{table}"
    )


@pytest.mark.requirement("DEV-REQ-0016")
def test_dev_req_0016_shorthand_file_is_not_a_design_file(tmp_path: Path):
    design = {"design/x.md": design_xx(("XX-DES-0001", "A decision."))}

    with_shorthand = design_check_in(
        tmp_path / "ok",
        {**design, "design/SHORTHAND.md": shorthand(('"For X"', "x.md"))},
    )
    assert with_shorthand.returncode == 0, with_shorthand.stdout
    assert "1 design file(s)" in with_shorthand.stdout

    # The shorthand table is still checked: it must name design files that exist.
    missing = design_check_in(
        tmp_path / "missing",
        {**design, "design/SHORTHAND.md": shorthand(('"For Y"', "y.md"))},
    )
    assert missing.returncode == 1
    assert "names design/y.md, which doesn't exist" in missing.stdout


@pytest.mark.requirement("DEV-REQ-0021")
def test_dev_req_0021_local_shorthand_extends_shorthand(tmp_path: Path):
    design = {
        "design/x.md": design_xx(("XX-DES-0001", "A decision.")),
        "design/y.md": DESIGN_XX.replace("Prefix: XX", "Prefix: YY"),
        "design/SHORTHAND.md": shorthand(('"For X"', "x.md")),
    }

    # The template's stub: a header with no rows, which isn't a design file.
    stub = design_check_in(
        tmp_path / "stub", {**design, "design/SHORTHAND-LOCAL.md": shorthand()}
    )
    assert stub.returncode == 0, stub.stdout
    assert "2 design file(s)" in stub.stdout

    with_rows = design_check_in(
        tmp_path / "rows",
        {**design, "design/SHORTHAND-LOCAL.md": shorthand(('"For Y"', "y.md"))},
    )
    assert with_rows.returncode == 0, with_rows.stdout

    # The two files are one list: a directive, or the design file it names, can't repeat across
    # them, and every named design file must exist.
    same_directive = design_check_in(
        tmp_path / "directive",
        {**design, "design/SHORTHAND-LOCAL.md": shorthand(('"For X"', "y.md"))},
    )
    assert same_directive.returncode == 1
    assert 'directive "For X" appears more than once' in same_directive.stdout

    same_file = design_check_in(
        tmp_path / "file",
        {**design, "design/SHORTHAND-LOCAL.md": shorthand(('"For Z"', "x.md"))},
    )
    assert same_file.returncode == 1
    assert "x.md is named by more than one directive" in same_file.stdout

    missing = design_check_in(
        tmp_path / "missing",
        {**design, "design/SHORTHAND-LOCAL.md": shorthand(('"For Z"', "z.md"))},
    )
    assert missing.returncode == 1
    assert "names design/z.md, which doesn't exist" in missing.stdout


def manifest(included: list[str], excluded: list[str]) -> str:
    def items(paths: list[str]) -> str:
        return "".join(f"- `{path}`: a purpose.\n" for path in paths)

    return (
        "# Template manifest\n\nEvery file.\n\n"
        f"## Included\n\n{items(included)}\n## Excluded\n\n{items(excluded)}"
    )


def manifest_check_in(
    root: Path, files: dict[str, str], untracked: tuple[str, ...] = ()
) -> subprocess.CompletedProcess:
    """Run `design_check.py` in a git repo where `files` are tracked, except `untracked`."""
    root.mkdir()
    run(root, "git", "init", "-q", "-b", "main")
    (root / "scripts").mkdir()
    shutil.copy(
        ROOT / "scripts" / "design_check.py", root / "scripts" / "design_check.py"
    )
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    tracked = ["scripts/design_check.py"] + [n for n in files if n not in untracked]
    run(root, "git", "add", *tracked)
    return subprocess.run(
        [sys.executable, str(root / "scripts" / "design_check.py")],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.requirement("DEV-REQ-0017")
def test_dev_req_0017_manifest_lists_every_template_file(tmp_path: Path):
    # This repository's own manifest is complete and groups the files as agreed.
    text = (ROOT / "TEMPLATE-MANIFEST.md").read_text(encoding="utf-8")
    included, excluded = text.split("## Included", 1)[1].split("## Excluded", 1)
    assert "`AGENTS.md`" in included and "`TEMPLATE-MANIFEST.md`" in included
    assert "`pyproject.toml`" in excluded and "`README-TEMPLATE.md`" in excluded
    assert re.findall(r"^- `[^`]+`: \S", text, re.MULTILINE), "entries need a purpose"
    current = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "design_check.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert current.returncode == 0, current.stdout

    base = ["scripts/design_check.py", "TEMPLATE-MANIFEST.md"]
    template = {"README-TEMPLATE.md": "x\n", "AGENTS.md": "x\n"}
    complete = manifest(base + ["AGENTS.md"], ["README-TEMPLATE.md"])

    ok = manifest_check_in(
        tmp_path / "ok", {**template, "TEMPLATE-MANIFEST.md": complete}
    )
    assert ok.returncode == 0, ok.stdout

    unlisted = manifest_check_in(
        tmp_path / "unlisted",
        {
            **template,
            "extra.txt": "x\n",
            "TEMPLATE-MANIFEST.md": complete,
        },
    )
    assert unlisted.returncode == 1
    assert "tracked file extra.txt isn't listed" in unlisted.stdout

    stale = manifest_check_in(
        tmp_path / "stale",
        {**template, "TEMPLATE-MANIFEST.md": complete},
        untracked=("AGENTS.md",),
    )
    assert stale.returncode == 1
    assert "AGENTS.md is listed but isn't tracked" in stale.stdout

    twice = manifest(base + ["AGENTS.md"], ["README-TEMPLATE.md", "AGENTS.md"])
    duplicate = manifest_check_in(
        tmp_path / "duplicate", {**template, "TEMPLATE-MANIFEST.md": twice}
    )
    assert duplicate.returncode == 1
    assert "AGENTS.md is listed more than once" in duplicate.stdout

    # Downstream (no README-TEMPLATE.md), a project's own files needn't be listed.
    downstream = manifest_check_in(
        tmp_path / "downstream",
        {"AGENTS.md": "x\n", "app.py": "x\n", "TEMPLATE-MANIFEST.md": complete},
    )
    assert downstream.returncode == 0, downstream.stdout


@pytest.mark.requirement("DEV-REQ-0018")
@pytest.mark.skip(reason=AGENT_BEHAVIOR)
def test_dev_req_0018_manifest_changes_only_for_methodology():
    """A real test would have an agent add a file under another design project, and check that
    `TEMPLATE-MANIFEST.md` is unchanged; then repeat under "For Methodology" and check that the
    file's entry was added."""


EXPORT_SCRIPT = "scripts/export_and_push_template_changes.sh"


def export_repos(tmp_path: Path) -> tuple[Path, Path, str]:
    """A template, and a project that adopted it and changed files of both kinds.

    Returns (template, project, the template commit the project merged).
    """
    script = EXPORT_SCRIPT
    files = {
        "AGENTS.md": "template agents\n",
        "tool.txt": "tool v1\n",
        "gone.txt": "gone\n",
        "README.md": "template readme\n",
        "TEMPLATE-MANIFEST.md": manifest(
            ["AGENTS.md", "tool.txt", "gone.txt", script, "TEMPLATE-MANIFEST.md"],
            ["README.md"],
        ),
    }
    template = new_repo(tmp_path / "template")
    (template / "scripts").mkdir()
    shutil.copy(ROOT / script, template / script)
    run(template, "git", "add", script)
    for name, text in files.items():
        (template / name).write_text(text, encoding="utf-8")
    run(template, "git", "add", *files)
    run(template, "git", "commit", "-q", "-m", "Template v1")
    base = run(template, "git", "rev-parse", "HEAD").stdout.strip()

    # The project's history before adopting the template touched a file the template also has.
    project = new_repo(tmp_path / "project")
    (project / "app.txt").write_text("project\n", encoding="utf-8")
    (project / "AGENTS.md").write_text("project agents\n", encoding="utf-8")
    run(project, "git", "add", "app.txt", "AGENTS.md")
    run(project, "git", "commit", "-q", "-m", "Project start")
    run(project, "git", "remote", "add", "template", str(template))
    run(project, "git", "fetch", "-q", "template")
    run(
        project,
        "git",
        "merge",
        "-q",
        "--no-edit",
        "--allow-unrelated-histories",
        "-X",
        "theirs",
        "template/main",
    )
    commit_file(project, "AGENTS.md", "improved agents\n", "Improve agent instructions")
    commit_file(project, "README.md", "project readme\n", "Project README")
    commit_file(project, "local.txt", "local\n", "Local file")
    run(project, "git", "rm", "-q", "gone.txt")
    run(project, "git", "commit", "-q", "-m", "Drop gone.txt")
    # A later template change that the project hasn't merged must not be undone by the export.
    commit_file(template, "tool.txt", "tool v2\n", "Template v2")
    return template, project, base


def export(project: Path, answer: str = "", **env: str) -> subprocess.CompletedProcess:
    """Run the export in `project`, with `answer` as the input to its title prompt."""
    return subprocess.run(
        ["sh", EXPORT_SCRIPT],
        cwd=project,
        env={**GIT_ENV, **env},
        input=answer,
        capture_output=True,
        text=True,
        check=False,
    )


def export_branches(template: Path) -> list[str]:
    out = run(template, "git", "branch", "--list", "--format=%(refname:short)")
    return [b for b in out.stdout.split() if b != "main"]


@pytest.mark.requirement("DEV-REQ-0027")
def test_dev_req_0027_export_pushes_changed_included_and_new_excluded_files(
    tmp_path: Path,
):
    template, project, base = export_repos(tmp_path)

    def template_branches() -> list[str]:
        return export_branches(template)

    preview = export(project, DRY_RUN="1")
    assert preview.returncode == 0, preview.stdout + preview.stderr
    assert "Dry run: nothing committed or pushed" in preview.stdout
    assert "- AGENTS.md" in preview.stdout
    assert "- Improve agent instructions" in preview.stdout
    assert template_branches() == []

    pushed = export(project, "\n")
    assert pushed.returncode == 0, pushed.stdout + pushed.stderr
    [branch] = template_branches()
    assert re.fullmatch(r"export/project-\d{8}", branch)
    assert f"Pushed branch: {branch}" in pushed.stdout
    assert run(template, "git", "rev-parse", f"{branch}^").stdout.strip() == base
    changed = run(template, "git", "diff", "--name-only", base, branch).stdout.split()
    assert changed == ["AGENTS.md"]
    show = run(template, "git", "show", f"{branch}:AGENTS.md").stdout
    assert show == "improved agents\n"
    assert "Deleted here, so not exported" in pushed.stdout
    assert "  gone.txt\n" in pushed.stdout
    assert run(template, "git", "cat-file", "-e", f"{branch}:gone.txt").returncode == 0
    message = run(template, "git", "log", "-1", "--format=%B", branch).stdout
    assert f"Template base: {base}" in message

    again = export(project, "\n")
    assert again.returncode == 1
    assert "already exists" in again.stdout

    (project / "AGENTS.md").write_text("uncommitted\n", encoding="utf-8")
    dirty = export(project, "\n", BRANCH="export/other")
    assert dirty.returncode == 1
    assert "uncommitted changes" in dirty.stdout
    assert template_branches() == [branch]

    # An excluded file the template doesn't have is exported once, as its first version.
    (tmp_path / "new").mkdir()
    template, project, _ = export_repos(tmp_path / "new")
    included = [
        "AGENTS.md",
        "tool.txt",
        "gone.txt",
        EXPORT_SCRIPT,
        "TEMPLATE-MANIFEST.md",
    ]
    commit_file(project, "example.local", "example\n", "Add a local example")
    commit_file(
        project,
        "TEMPLATE-MANIFEST.md",
        manifest(included, ["README.md", "example.local"]),
        "List the local example",
    )
    first = export(project, "\n", BRANCH="export/first")
    assert first.returncode == 0, first.stdout + first.stderr
    changed = run(
        template, "git", "diff", "--name-only", "export/first^", "export/first"
    ).stdout.split()
    # README.md is excluded and the template has it, so the project's version stays local.
    assert sorted(changed) == ["AGENTS.md", "TEMPLATE-MANIFEST.md", "example.local"]

    # Once the template has it, the project's own version is never exported.
    run(template, "git", "merge", "-q", "--no-edit", "export/first")
    run(project, "git", "fetch", "-q", "template")
    run(project, "git", "merge", "-q", "--no-edit", "template/main")
    commit_file(
        project, "example.local", "project's own\n", "Fill in the local example"
    )
    later = export(project, DRY_RUN="1")
    assert later.returncode == 0, later.stdout + later.stderr
    assert "- example.local\n" not in later.stdout


@pytest.mark.requirement("DEV-REQ-0022")
def test_dev_req_0022_export_title_is_asked_for(tmp_path: Path):
    template, project, _ = export_repos(tmp_path)
    suggestion = "Improve agent instructions"  # latest local commit touching AGENTS.md

    def subject_and_body(branch: str) -> tuple[str, str]:
        message = run(template, "git", "log", "-1", "--format=%B", branch).stdout
        subject, _, body = message.partition("\n\n")
        return subject, body

    preview = export(project, DRY_RUN="1")
    assert preview.returncode == 0, preview.stdout + preview.stderr
    assert f"  1. {suggestion}\n" in preview.stdout
    assert "Commit title" not in preview.stdout, "a dry run doesn't prompt"

    unanswered = export(project, "")
    assert unanswered.returncode == 1
    assert "No title given; nothing committed or pushed." in unanswered.stdout
    assert export_branches(template) == []

    typed = export(project, "Clarify the agent instructions\n", BRANCH="export/typed")
    assert typed.returncode == 0, typed.stdout + typed.stderr
    assert "Commit title (a number from the list, Enter for 1" in typed.stdout
    subject, body = subject_and_body("export/typed")
    assert subject == "Clarify the agent instructions"
    assert body.startswith(
        "Export template changes from project.\n\nSource: project at "
    )

    accepted = export(project, "\n", BRANCH="export/accepted")
    assert accepted.returncode == 0, accepted.stdout + accepted.stderr
    assert subject_and_body("export/accepted")[0] == suggestion


@pytest.mark.requirement("DEV-REQ-0023")
@pytest.mark.skip(reason=AGENT_BEHAVIOR)
def test_dev_req_0023_commit_subjects_state_the_outcome():
    """A real test would have an agent commit a change, such as a new allow rule, and check that
    the subject states its outcome ("Allow agents to use `git rev-parse`") rather than its
    mechanics ("Change settings files")."""


@pytest.mark.requirement("DEV-REQ-0024")
def test_dev_req_0024_export_offers_title_choices_since_adoption(tmp_path: Path):
    template, project, _ = export_repos(tmp_path)
    commit_file(project, "AGENTS.md", "improved again\n", "Explain when agents stop")

    def subject(branch: str) -> str:
        return run(template, "git", "log", "-1", "--format=%s", branch).stdout.strip()

    preview = export(project, DRY_RUN="1")
    assert preview.returncode == 0, preview.stdout + preview.stderr
    assert (
        "  1. Explain when agents stop\n  2. Improve agent instructions\n"
        in preview.stdout
    )
    # "Project start" touched AGENTS.md, but before the project adopted the template.
    assert "Project start" not in preview.stdout
    assert "Changes in project since it adopted the template:" in preview.stdout

    picked = export(project, "2\n", BRANCH="export/picked")
    assert picked.returncode == 0, picked.stdout + picked.stderr
    assert subject("export/picked") == "Improve agent instructions"
    body = run(template, "git", "log", "-1", "--format=%b", "export/picked").stdout
    assert "- Explain when agents stop (" in body
    assert "Project start" not in body

    out_of_range = export(project, "3\n", BRANCH="export/none")
    assert out_of_range.returncode == 1
    assert "There's no choice 3; nothing committed or pushed." in out_of_range.stdout
    assert export_branches(template) == ["export/picked"]


@pytest.mark.requirement("DEV-REQ-0025")
def test_dev_req_0025_agents_may_preview_the_export(tmp_path: Path):
    target = "export-template-changes-preview"
    recipe = " ".join(makefile_recipe(target))
    assert "DRY_RUN=1 sh scripts/export_and_push_template_changes.sh" in recipe
    assert f"Bash(make {target})" in claude_allow()
    assert not any(target in rule for rule in claude_deny())
    vibe = vibe_config()["tools"]["bash"]
    assert f"make {target}" in vibe["allowlist"]
    assert not any(rule.startswith("make export-template") for rule in vibe["denylist"])
    assert target not in human_only_targets()

    # Run through make in a project: it shows the export and pushes nothing, even with DRY_RUN
    # cleared on the command line.
    template, project, _ = export_repos(tmp_path)
    shutil.copy(ROOT / "Makefile", project / "Makefile")
    run(project, "git", "add", "Makefile")
    run(project, "git", "commit", "-q", "-m", "Add Makefile")
    result = subprocess.run(
        ["make", "-s", target, "DRY_RUN="],
        cwd=project,
        env=GIT_ENV,
        input="\n",
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "Dry run: nothing committed or pushed" in result.stdout
    assert "  1. Improve agent instructions\n" in result.stdout
    assert export_branches(template) == []


@pytest.mark.requirement("DEV-REQ-0026")
def test_dev_req_0026_local_make_targets_are_read_from_makefile_local(tmp_path: Path):
    text = (ROOT / "TEMPLATE-MANIFEST.md").read_text(encoding="utf-8")
    excluded = text.split("## Excluded", 1)[1]
    assert re.search(r"^- `Makefile.local`: \S", excluded, re.MULTILINE)

    shutil.copy(ROOT / "Makefile", tmp_path / "Makefile")

    # Run make as if from a shell, not nested in the make that may be running the tests (e.g.
    # `make check`): an inherited MAKELEVEL or MAKEFLAGS adds "Entering directory" lines and
    # passes on the outer make's options.
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in ("MAKEFLAGS", "MAKELEVEL", "MFLAGS")
    }

    def make(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["make", "-s", "--no-print-directory", *args],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    # Without Makefile.local, the Makefile's own targets still work.
    without = make("-n", "install")
    assert without.returncode == 0, without.stdout + without.stderr
    assert "uv sync" in without.stdout

    (tmp_path / "Makefile.local").write_text(
        "hello-local:\n\t@echo local target ran\n", encoding="utf-8"
    )
    local = make("hello-local")
    assert local.returncode == 0, local.stdout + local.stderr
    assert local.stdout == "local target ran\n"
    assert make("-n", "install").returncode == 0
