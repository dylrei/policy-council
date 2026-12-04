"""Tests traced to the requirements in `requirements/learning-agents.md` (prefix LA)."""

import importlib.util
import io
import json
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.requirement("LA-REQ-0020")
@pytest.mark.skip(reason="paused: Learning Agents work is on hold")
def test_la_req_0020_sessions_start_in_build_unless_advising_and_record_switches():
    raise NotImplementedError(
        "check that every agent is told it starts in Build unless started with make advise, "
        "that `<advise>` and `<build>` "
        "switch modes only outside backticks, and that each switch is recorded with a UTC "
        "timestamp (plan step 5)"
    )


@pytest.mark.requirement("LA-REQ-0002")
@pytest.mark.skip(reason="paused: Learning Agents work is on hold")
def test_la_req_0002_public_repository_holds_no_transcripts():
    raise NotImplementedError(
        "check that an agent's public repository has no transcript files, once it exists "
        "(plan step 2)"
    )


@pytest.mark.requirement("LA-REQ-0003")
@pytest.mark.skip(reason="paused: Learning Agents work is on hold")
def test_la_req_0003_transcripts_go_to_the_project_and_the_private_repository():
    raise NotImplementedError(
        "check that committing project work also commits its transcript to the agent's "
        "private repository, and agent development only there (plan step 6)"
    )


@pytest.mark.requirement("LA-REQ-0004")
@pytest.mark.skip(reason="paused: Learning Agents work is on hold")
def test_la_req_0004_scripts_read_settings_from_policy_council_yaml():
    raise NotImplementedError(
        "check that the launch target and other scripts read council settings from "
        "`policy-council.yaml` (plan step 4)"
    )


@pytest.mark.requirement("LA-REQ-0025")
def test_la_req_0025_an_agents_version_comes_from_its_own_repository(
    tmp_path, make_devroot, monkeypatch
):
    spec = importlib.util.spec_from_file_location(
        "agent_attribution", ROOT / "scripts" / "agent_attribution.py"
    )
    attribution = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(attribution)

    def repository(path: Path, tag: str | None) -> Path:
        path.mkdir()
        quiet = {"cwd": path, "capture_output": True}
        subprocess.run(["git", "init", "-q"], check=True, **quiet)
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q"]
            + ["--allow-empty", "-m", "x"],
            check=True,
            **quiet,
        )
        if tag:
            subprocess.run(["git", "tag", tag], check=True, **quiet)
        return path

    agent = repository(tmp_path / "agent", "v2.3.4")
    project = repository(tmp_path / "project", "9.9.9")
    monkeypatch.chdir(project)
    # An OWNED or COMMUNITY agent: its own repository's tags, wherever it works (LA-DES-0032).
    env = {attribution.REPOSITORY_VARIABLE: str(agent)}
    assert attribution.agent_version(env) == "2.3.4"
    # An agent defined in the repository it works in, such as a LOCAL agent: that repository's.
    assert attribution.agent_version({}) == "9.9.9"
    assert attribution.agent_version({attribution.REPOSITORY_VARIABLE: "/no/such"}) == (
        "unversioned"
    )
    # The DevRoot's launch targets name the clone for the Primary Agent and the Community
    # Jefferson.
    root, _ = make_devroot()
    devroot = make_devroot.devroot
    data = devroot.settings.load(root / "policy-council.yaml")
    launched = devroot.launch_environment(root, "alice", data, {})
    assert launched[attribution.REPOSITORY_VARIABLE] == str(
        root / "repos/primary/public"
    )
    community = devroot.community_environment({}, root=root)
    assert community[attribution.REPOSITORY_VARIABLE] == str(
        root / "repos/community/jefferson"
    )
    advising = devroot.community_environment({}, role="advise", root=root)
    assert attribution.REPOSITORY_VARIABLE not in advising


@pytest.mark.requirement("LA-REQ-0006")
def test_la_req_0006_settings_name_secrets_and_never_hold_them(
    make_devroot, monkeypatch
):
    key = "/secret/place/alice.pem"
    monkeypatch.setenv("EXAMPLE_ALICE_GITHUB_APP_KEY", key)
    root, _ = make_devroot()
    text = (root / "policy-council.yaml").read_text(encoding="utf-8")
    data = yaml.safe_load(text)
    for app in data["github_apps"].values():
        assert re.fullmatch(r"[A-Z_][A-Z0-9_]*", app["private_key_path_env"])
    assert key not in text
    for secret in ("PRIVATE KEY", "ghp_", "ghs_", "github_pat_", "password", "token:"):
        assert secret not in text


@pytest.mark.requirement("LA-REQ-0007")
def test_la_req_0007_secret_variables_are_listed_and_env_local_is_ignored(make_devroot):
    root, _ = make_devroot()
    data = yaml.safe_load((root / "policy-council.yaml").read_text(encoding="utf-8"))
    example = (root / ".env.local.example").read_text(encoding="utf-8")
    listed = {line.split("=", 1)[0] for line in example.splitlines() if "=" in line}
    named = {app["private_key_path_env"] for app in data["github_apps"].values()}
    assert named <= listed
    # A DevRoot isn't a git repository (LA-DES-0018); this repository keeps .env.local out.
    assert (
        subprocess.run(
            ["git", "check-ignore", "-q", "--no-index", ".env.local"],
            cwd=ROOT,
            check=False,
        ).returncode
        == 0
    )
    assert (
        subprocess.run(
            ["git", "check-ignore", "-q", "--no-index", ".env.local.example"],
            cwd=ROOT,
            check=False,
        ).returncode
        != 0
    )


@pytest.mark.requirement("LA-REQ-0011")
def test_la_req_0011_a_devroot_holds_its_clones_in_their_places(make_devroot):
    root, _ = make_devroot()
    expected = {
        "framework": "https://github.com/example/policy-council",
        "primary/public": "https://github.com/example/alice",
        "primary/private": "https://github.com/example/alice-private",
        "community/jefferson": "https://github.com/example/jefferson",
    }
    for folder, url in expected.items():
        origin = subprocess.run(
            ["git", "config", "--get", "remote.origin.url"],
            cwd=root / "repos" / folder,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        assert origin == url, folder


@pytest.mark.requirement("LA-REQ-0012")
def test_la_req_0012_both_files_name_the_same_primary_agent(make_devroot):
    root, _ = make_devroot()
    devroot = make_devroot.devroot
    data = devroot.settings.load(root / "policy-council.yaml")
    assert devroot.primary_agent(root, data) == ("alice", [])
    # If they disagree, policy-council.md wins, with a warning.
    data["primary_agent"] = "bob"
    agent, warnings = devroot.primary_agent(root, data)
    assert agent == "alice"
    assert "policy-council.md is authoritative" in warnings[0]
    # It must name exactly one.
    md = root / "policy-council.md"
    md.write_text(md.read_text() + "\nPrimary Agent: bob\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match="exactly one Primary Agent"):
        devroot.primary_agent(root, data)


SETTINGS = """
agents:
  alice:
    affiliation: OWNED
    repositories:
      public:
        url: https://github.com/example/alice
        github_app: example-alice
      private:
        url: https://github.com/example/alice-private
        github_app: example-alice
primary_agent: alice
framework_repository:
  url: https://github.com/example/policy-council
github_apps:
  example-alice:
    app_id: 321
    installation_id: 654
    login: example-alice[bot]
    user_id: 987
    private_key_path_env: EXAMPLE_ALICE_GITHUB_APP_KEY
"""


@pytest.mark.requirement("LA-REQ-0010")
def test_la_req_0010_each_token_covers_one_listed_repository(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location(
        "agent_identity", ROOT / "scripts" / "agent_identity.py"
    )
    identity = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(identity)
    (tmp_path / "policy-council.yaml").write_text(SETTINGS, encoding="utf-8")
    key = tmp_path / "alice.pem"
    subprocess.run(["openssl", "genrsa", "-out", str(key), "2048"], check=True)
    key.chmod(0o600)
    monkeypatch.delenv("POLICY_COUNCIL_SETTINGS", raising=False)
    monkeypatch.setenv("EXAMPLE_ALICE_GITHUB_APP_KEY", str(key))
    monkeypatch.chdir(tmp_path)
    requested = []

    def urlopen(request, timeout, context):
        requested.append(json.loads(request.data)["repositories"])
        return io.BytesIO(b'{"token": "t0ken"}')

    monkeypatch.setattr(identity.urllib.request, "urlopen", urlopen)
    for repository in ("example/alice", "https://github.com/example/alice-private.git"):
        assert identity.installation_token("alice", repository=repository) == "t0ken"
    assert requested == [["alice"], ["alice-private"]]
    # Not listed, or listed without an app (the framework): no token is asked for.
    for repository in ("example/other", "example/policy-council"):
        with pytest.raises(RuntimeError):
            identity.installation_token("alice", repository=repository)
    assert len(requested) == 2


@pytest.mark.requirement("LA-REQ-0013")
def test_la_req_0013_the_bootstrap_runs_only_from_a_policy_council_working_copy(
    bootstrap, tmp_path
):
    def working_copy(name, url):
        path = tmp_path / name
        subprocess.run(["git", "init", "-q", str(path)], check=True)
        if url:
            subprocess.run(
                ["git", "-C", str(path), "remote", "add", "origin", url], check=True
            )
        return path

    bootstrap.check_working_copy(
        working_copy("pc", "https://github.com/someone/policy-council.git")
    )
    for name, url in (("other", "https://github.com/someone/other"), ("none", "")):
        with pytest.raises(
            bootstrap.BootstrapError, match="working copy of policy-council"
        ):
            bootstrap.check_working_copy(working_copy(name, url))
    with pytest.raises(bootstrap.BootstrapError):
        bootstrap.check_working_copy(tmp_path)  # not a working copy at all


@pytest.mark.requirement("LA-REQ-0019")
def test_la_req_0019_the_bootstrap_refuses_a_directory_that_isnt_empty(
    bootstrap, tmp_path
):
    dev_root = tmp_path / "devroot"
    with pytest.raises(bootstrap.BootstrapError, match="doesn't exist"):
        bootstrap.check_eligible(dev_root)
    dev_root.mkdir()
    for name in (".env", ".env.local", ".DS_Store", "._x", "Thumbs.db"):
        (dev_root / name).write_text("")
    (dev_root / ".idea").mkdir()
    (dev_root / ".idea" / "workspace.xml").write_text("")
    bootstrap.check_eligible(dev_root)
    for name, make in (
        ("notes.txt", "write_text"),
        ("repos", "mkdir"),
        (".git", "mkdir"),
    ):
        path = dev_root / name
        getattr(path, make)(*([""] if make == "write_text" else []))
        with pytest.raises(bootstrap.BootstrapError, match=f"holds: {name}"):
            bootstrap.check_eligible(dev_root)
        path.unlink() if path.is_file() else path.rmdir()
    with pytest.raises(bootstrap.BootstrapError, match="isn't empty"):
        (dev_root / "x").write_text("")
        bootstrap.bootstrap(dev_root, lambda: "claude", {})


@pytest.mark.requirement("LA-REQ-0015")
def test_la_req_0015_the_bootstraps_settings_and_their_precedence(bootstrap, tmp_path):
    dev_root = tmp_path / "devroot"
    dev_root.mkdir()
    assert bootstrap.read_settings(dev_root, {}) == {
        "POLICY_FRAMEWORK_URL": "https://github.com/dylrei/policy-council",
        "POLICY_FRAMEWORK_BRANCH": "main",
        "POLICY_AGENT_JEFFERSON_URL": "https://github.com/dylrei/jefferson",
    }
    (dev_root / ".env").write_text(
        "POLICY_FRAMEWORK_URL=from-env\nPOLICY_FRAMEWORK_BRANCH=from-env\n"
        "POLICY_AGENT_JEFFERSON_URL=from-env\n"
    )
    (dev_root / ".env.local").write_text(
        "POLICY_FRAMEWORK_BRANCH=from-local\nPOLICY_AGENT_JEFFERSON_URL=from-local\n"
    )
    # Files elsewhere, e.g. in the working copy the script runs from, are never read.
    (tmp_path / ".env.local").write_text("POLICY_FRAMEWORK_URL=from-elsewhere\n")
    values = bootstrap.read_settings(
        dev_root, {"POLICY_AGENT_JEFFERSON_URL": "from-shell"}
    )
    assert values == {
        "POLICY_FRAMEWORK_URL": "from-env",
        "POLICY_FRAMEWORK_BRANCH": "from-local",
        "POLICY_AGENT_JEFFERSON_URL": "from-shell",
    }


@pytest.mark.requirement("LA-REQ-0016")
def test_la_req_0016_configuring_needs_the_primary_agents_urls(make_devroot):
    devroot, root = make_devroot.devroot, make_devroot.root
    given = ["--app-id", "1", "--installation-id", "2", "--login", "a[bot]"]
    given += ["--user-id", "3", "--tool", "claude", "--agent", "alice"]
    given += ["--operator", "example-op"]
    for urls, missing in (
        ([], "--public, --private"),
        (["--public", "https://github.com/example/alice"], "--private"),
        (["--private", "https://github.com/example/alice-private"], "--public"),
    ):
        options = devroot.parser().parse_args(["configure", *given, *urls])
        with pytest.raises(RuntimeError, match=f"missing {missing}$"):
            devroot.complete(root, options, {})
    assert not (root / "policy-council.yaml").exists()


@pytest.mark.requirement("LA-REQ-0017")
def test_la_req_0017_community_agents_have_no_github_app(make_devroot):
    root, _ = make_devroot()
    settings = make_devroot.devroot.settings
    data = settings.load(root / "policy-council.yaml")
    assert data["agents"]["jefferson-community"]["affiliation"] == "COMMUNITY"
    community = data["agents"]["jefferson-community"]["repositories"]["public"]
    community["github_app"] = "example-alice"
    with pytest.raises(settings.SettingsError, match="COMMUNITY agent's"):
        settings.validate(data)


@pytest.mark.requirement("LA-REQ-0018")
def test_la_req_0018_the_diagnostic_reports_each_check_without_pushing_or_secrets(
    make_devroot, tmp_path
):
    root, _ = make_devroot()
    devroot = make_devroot.devroot
    key = tmp_path / "keys" / "alice.pem"
    key.parent.mkdir()
    key.write_text("not really a key\n")
    key.chmod(0o600)
    tools = tmp_path / "bin"
    tools.mkdir()
    (tools / "claude").write_text("#!/bin/sh\n")
    (tools / "claude").chmod(0o755)
    environ = {
        **os.environ,
        "EXAMPLE_ALICE_GITHUB_APP_KEY": str(key),
        "PATH": f"{tools}:{os.environ['PATH']}",
    }
    commands, tokens = [], []

    def run(command, **kwargs):
        commands.append(command)
        return subprocess.run(command, **kwargs)  # noqa: PLW1510

    def token(agent, url):
        tokens.append((agent, url))
        return "t0ken"

    results = devroot.diagnose(root, environ, token, run)
    assert [name for name, _, _ in results] == list(devroot.CHECKS)
    assert all(passed for _, passed, _ in results), results
    assert tokens == [
        ("alice", "https://github.com/example/alice"),
        ("alice", "https://github.com/example/alice-private"),
    ]
    assert not any("push" in command for command in commands)
    assert not any(str(key) in detail or "t0ken" in detail for _, _, detail in results)

    # Every check is still reported when some fail, and a failure never shows a secret.
    key.chmod(0o644)
    results = {
        name: (passed, detail)
        for name, passed, detail in devroot.diagnose(root, environ, token, run)
    }
    assert list(results) == list(devroot.CHECKS)
    assert results["key"] == (
        False,
        "the file EXAMPLE_ALICE_GITHUB_APP_KEY names is readable by others; chmod 600 it",
    )
    assert results["tokens"][0] is False and results["git access"][0] is False
    assert all(str(key) not in detail for _, detail in results.values())


@pytest.mark.requirement("LA-REQ-0021")
def test_la_req_0021_advise_mode_changes_nothing(make_devroot):
    advise = make_devroot.devroot.advise
    advice = (ROOT / ".policy-council" / "ADVISE.md").read_text(encoding="utf-8")
    for rule in ("edit files, commit, push", "Advise mode", "transcript"):
        assert rule in advice
    command = advise.command("prompt", question="Should we?")
    allowed = command[
        command.index("--allowedTools") + 1 : command.index("--disallowedTools")
    ]
    denied = command[command.index("--disallowedTools") + 1 : command.index("--print")]
    # It may read, and write only its transcript; it can't commit, push or use gh.
    assert set(allowed) == {
        "Read",
        "Glob",
        "Grep",
        "Edit(./.policy-council/minutes/**)",
    }
    for rule in (
        "Bash(git commit *)",
        "Bash(git push *)",
        "Bash(git add *)",
        "Bash(gh *)",
    ):
        assert rule in denied
    assert "acceptEdits" not in command
    # In a DevRoot, an advising agent has no GitHub identity.
    env = make_devroot.devroot.community_environment({}, "yesman")
    assert env["GIT_CONFIG_VALUE_0"] == "" and env["POLICY_COUNCIL_AGENT"] == "yesman"


@pytest.mark.requirement("LA-REQ-0022")
def test_la_req_0022_make_advise_starts_the_named_agent_or_the_primary_agent(
    make_devroot, monkeypatch
):
    root, _ = make_devroot()
    devroot = make_devroot.devroot
    seen = []

    def execvpe(program, argv, env):
        seen.append((argv, env))

    def run(argv, **kwargs):
        seen.append((argv, kwargs["env"]))
        output = '{"result": "Yes.", "session_id": "abc-123"}'
        return subprocess.CompletedProcess(argv, 0, stdout=output, stderr="")

    monkeypatch.setattr(devroot.advise.os, "execvpe", execvpe)
    monkeypatch.setattr(devroot.advise.subprocess, "run", run)
    options = devroot.parser().parse_args(["advise"])
    devroot.advise_command(root, options, dict(os.environ))
    argv, env = seen[-1]
    # No agent named: the Primary Agent, interactively.
    assert env["POLICY_COUNCIL_AGENT"] == "alice"
    assert "# Alice" in argv[argv.index("--append-system-prompt") + 1]
    assert "--print" not in argv
    # With a question: answered once, without waiting, in the same session when asked.
    options = devroot.parser().parse_args(
        ["advise", "--agent", "alice", "--question", "Ok?", "--session", "abc-123"]
    )
    assert devroot.advise_command(root, options, dict(os.environ)) == 0
    argv, _ = seen[-1]
    assert argv[-1] == "Ok?" and "--print" in argv
    assert argv[argv.index("--resume") + 1] == "abc-123"
    assert "# Advise mode" in argv[argv.index("--append-system-prompt") + 1]


@pytest.mark.requirement("LA-REQ-0023")
def test_la_req_0023_local_agents_have_a_path_inside_the_council(make_devroot):
    root, _ = make_devroot()
    settings = make_devroot.devroot.settings
    data = settings.load(root / "policy-council.yaml")
    data["agents"]["helper"] = {
        "affiliation": "LOCAL",
        "path": "repos/framework/.policy-council",
    }
    settings.validate(data, root)
    data["agents"]["helper"]["repositories"] = {
        "private": {"url": "https://github.com/example/helper-private"}
    }
    settings.validate(data, root)
    for bad, match in (
        ({"path": "../elsewhere"}, "inside the council"),
        ({"path": "/abs/path"}, "inside the council"),
        ({"path": None}, "needs a path"),
        (
            {"repositories": {"public": {"url": "https://github.com/example/helper"}}},
            "no public repository",
        ),
    ):
        broken = {**data["agents"]["helper"], **bad}
        with pytest.raises(settings.SettingsError, match=match):
            settings.validate(
                {**data, "agents": {**data["agents"], "helper": broken}}, root
            )


@pytest.mark.requirement("LA-REQ-0024")
def test_la_req_0024_the_test_agents_profiles_state_their_advise_behaviour():
    spec = importlib.util.spec_from_file_location(
        "advise", ROOT / "scripts" / "advise.py"
    )
    advise = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(advise)
    council = ROOT / ".policy-council"
    expected = {
        "yesman": (
            "answer affirmatively within four interactions",
            'starts with "yes"',
        ),
        "mopeymarvin": ("never give a usable answer, only pessimistic feedback",),
    }
    for agent, phrases in expected.items():
        # Found where make advise looks for them, and loaded into the Advise-mode prompt.
        profile = advise.profile_in(council / agent, agent)
        assert profile is not None, agent
        prompt = advise.system_prompt(
            council / "CORE.md", profile, council / "ADVISE.md"
        )
        section = prompt.split("## In Advise mode", 1)[1].split("\n## ", 1)[0]
        text = " ".join(section.lower().split())
        for phrase in phrases:
            assert phrase in text, (agent, phrase)
