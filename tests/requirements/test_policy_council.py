"""Tests traced to the requirements in `requirements/policy-council.md` (prefix PC)."""

import importlib.util
import json
import os
import re
import subprocess
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


MINUTES = ROOT / ".policy-council" / "minutes"
TRANSCRIPT = re.compile(
    r"\d{4}-\d{2}-\d{2}-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*--([A-Z]{2,5})\.md"
)

# A transcript marker's date, e.g. `<sidebar start=2026-12-02T05:00:44Z>`.
MARKER = re.compile(
    r"^</?[a-z-]+ (?:start|end|at)=(\d{4}-\d{2}-\d{2})T[\d:]+Z", re.MULTILINE
)


def transcripts() -> list[Path]:
    """Every transcript file."""
    return sorted(MINUTES.rglob("*.md"))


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


@pytest.mark.requirement("PC-REQ-0001")
def test_pc_req_0001_push_rules_deny_forcing_deleting_and_main():
    def matches(kind: str, command: str) -> bool:
        # As Claude Code documents it: `*` is any text, and a trailing ` *` that's the rule's only
        # wildcard also matches the bare command.
        for rule in claude_permissions(kind):
            if not rule.startswith("Bash("):
                continue
            rule = rule[5:-1]
            pattern = ".*".join(re.escape(part) for part in rule.split("*"))
            if rule.count("*") == 1 and rule.endswith(" *"):
                pattern = re.escape(rule[:-2]) + "( .*)?"
            if re.fullmatch(pattern, command):
                return True
        return False

    for allowed in (
        "git push origin agent/topic",
        "git push -u origin agent/topic",
        "git push -u origin agent/main-page",
    ):
        assert matches("allow", allowed) and not matches("deny", allowed), allowed
    for denied in (
        "git push origin agent/x --force",
        "git push origin agent/x -f",
        "git push -u origin agent/x -uf",
        "git push -u --force origin agent/x",
        "git push --force origin agent/x",
        "git push origin agent/x --delete",
        "git push --delete origin agent/x",
        "git push origin +agent/x",
        "git push origin agent/x:main",
        "git push origin agent/x:refs/heads/main",
        "git push origin HEAD:main",
        "git push origin agent/x main",
        "git push -u origin agent/x main",
        "git push origin main",
    ):
        assert matches("deny", denied), denied


@pytest.mark.requirement("PC-REQ-0012")
def test_pc_req_0012_only_the_primary_agent_merges():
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
    # The Primary Agent merges through its own identity, and only it may.
    assert "Bash(scripts/agent-gh pr merge *)" in claude_permissions("allow")
    assert "scripts/agent-gh pr merge" in vibe_bash("allowlist")
    spec = importlib.util.spec_from_file_location(
        "agent_identity", ROOT / "scripts" / "agent_identity.py"
    )
    identity = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(identity)
    assert ("pr", "merge") not in identity.GH_ALLOWED
    assert identity.primary_agent() == "jefferson"
    profile = (ROOT / ".policy-council" / "jefferson" / "JEFFERSON.md").read_text(
        "utf-8"
    )
    assert "**Primary Agent**" in profile
    login = "jefferson-policy-council[bot]"
    pull = {
        "state": "open",
        "user": {"login": login},
        "base": {"ref": "main"},
        "head": {"sha": "abc"},
        "mergeable_state": "clean",
    }
    approval = {"state": "APPROVED", "commit_id": "abc", "user": {"login": "dylrei"}}
    assert identity.merge_refusal(pull, [approval], login) is None
    for changed in (
        {"user": {"login": "someone"}},
        {"mergeable_state": "blocked"},
        {"base": {"ref": "other"}},
        {"state": "closed"},
    ):
        assert identity.merge_refusal(pull | changed, [approval], login), changed
    stale = approval | {"commit_id": "older"}
    own = approval | {"user": {"login": login}}
    for reviews in ([], [stale], [own], [approval | {"state": "COMMENTED"}]):
        assert identity.merge_refusal(pull, reviews, login), reviews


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
def test_pc_req_0004_each_agent_keeps_its_own_transcripts():
    agents = [profile.parent.name.lower() for profile in council_profiles()]
    for profile, agent in zip(council_profiles(), agents, strict=True):
        text = (ROOT / profile).read_text(encoding="utf-8")
        named = re.findall(r"\.policy-council/minutes/([a-z]+)/", text)
        assert named == [agent], f"{profile} should name only its own transcripts"
    # Every transcript is in an agent's own folder.
    for path in transcripts():
        assert path.parent.parent == MINUTES, path
        assert path.parent.name in agents, path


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


@pytest.mark.requirement("PC-REQ-0008")
def test_pc_req_0008_transcripts_are_named_for_their_project():
    prefixes = set()
    for design in (ROOT / "design").glob("*.md"):
        prefixes |= set(
            re.findall(r"^Prefix: ([A-Z]+)$", design.read_text("utf-8"), re.MULTILINE)
        )
    assert transcripts()
    for path in transcripts():
        match = TRANSCRIPT.fullmatch(path.name)
        assert match, f"{path.name} isn't named YYYY-MM-DD-<user>--<PREFIX>.md"
        assert match.group(1) in prefixes, path.name
        # The file's date is the UTC date of every marker in it.
        for date in MARKER.findall(path.read_text(encoding="utf-8")):
            assert path.name.startswith(date), f"{path.name} has a marker dated {date}"
    # A default project named in a profile is a real one.
    defaults = []
    for profile in council_profiles():
        text = (ROOT / profile).read_text(encoding="utf-8")
        defaults += re.findall(r"\*\*Default project:\*\* `([A-Z]+)`", text)
    assert defaults
    assert set(defaults) <= prefixes


@pytest.mark.requirement("PC-REQ-0009")
def test_pc_req_0009_transcripts_are_committed_in_place_and_only_on_request():
    # Git ignores no transcript, so one location serves before and after committing.
    for profile in council_profiles():
        agent = profile.parent.name.lower()
        path = f".policy-council/minutes/{agent}/2026-12-01-dylrei--PC.md"
        ignored = subprocess.run(
            ["git", "check-ignore", "-q", "--no-index", path], cwd=ROOT, check=False
        )
        assert ignored.returncode == 1, f"git ignores {path}"
    # Asking first can't be checked here, so check that every agent is told the rule.
    core = (ROOT / ".policy-council" / "CORE.md").read_text(encoding="utf-8")
    instructions = core.split("\n## Standing instructions\n")[1].split("\n## ")[0]
    for text in (instructions, (ROOT / "AGENTS.md").read_text(encoding="utf-8")):
        assert "ommit, push and open pull requests only when asked" in text


@pytest.mark.requirement("PC-REQ-0010")
def test_pc_req_0010_an_agent_uses_its_own_github_identity(tmp_path):
    # The launch targets set it in the environment, shown here by a stand-in target.
    agent = tmp_path / ".policy-council" / "alice"
    agent.mkdir(parents=True)
    (agent / "ALICE.md").write_text("# Alice\n", encoding="utf-8")
    (agent / "github-app.env").write_text(
        "GITHUB_APP_LOGIN=alice[bot]\nGITHUB_APP_USER_ID=7\n", encoding="utf-8"
    )
    for name in ("Makefile", "Makefile.local"):
        (tmp_path / name).write_text((ROOT / name).read_text(encoding="utf-8"))
    (tmp_path / "show.mk").write_text("show-env:\n\t@env\n", encoding="utf-8")
    skip = ("MAKEFLAGS", "MAKELEVEL", "MFLAGS", "AGENT")
    shown = subprocess.run(
        ["make", "-s", "-f", "Makefile", "-f", "show.mk", "show-env"]
        + ["AGENT=alice", "AGENT_TARGETS=show-env"],
        cwd=tmp_path,
        env={key: value for key, value in os.environ.items() if key not in skip},
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    assert "GIT_AUTHOR_NAME=alice[bot]" in shown
    assert "GIT_CONFIG_VALUE_0=" in shown  # drops the owner's credential helpers
    assert (
        "GH_TOKEN=use-scripts/agent-gh" in shown
    )  # plain gh can't use the owner's login
    # Merging is apart from the allowed commands (PC-REQ-0012); agents can't read its key or tokens.
    spec = importlib.util.spec_from_file_location(
        "agent_identity", ROOT / "scripts" / "agent_identity.py"
    )
    identity = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(identity)
    assert {command[0] for command in identity.GH_ALLOWED} == {"pr"}
    assert ("pr", "merge") not in identity.GH_ALLOWED
    assert {
        "Read(~/.config/policy-council/**)",
        "Bash(python3 scripts/agent_identity.py *)",
    } <= claude_permissions("deny")
    assert "**/.config/policy-council/**" in vibe_read_deny()
    assert "python3 scripts/agent_identity.py" in vibe_bash("denylist")


@pytest.mark.requirement("PC-REQ-0011")
def test_pc_req_0011_an_agents_commits_are_attributed(tmp_path):
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith("GIT_") and key != "POLICY_COUNCIL_AGENT"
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
    assert "entry: python scripts/agent_attribution.py check-message" in hooks
    core = (ROOT / ".policy-council" / "CORE.md").read_text(encoding="utf-8")
    instructions = core.split("\n## Standing instructions\n")[1].split("\n## ")[0]
    assert "`Agent-Attribution: <Agent>/<version>; <Model>/<version>`" in instructions
    assert 'agent="<Agent>/<version>" model="<Model>/<version>"' in instructions
