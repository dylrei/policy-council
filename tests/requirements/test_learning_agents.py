"""Tests traced to the requirements in `requirements/learning-agents.md` (prefix LA)."""

import importlib.util
import io
import json
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.requirement("LA-REQ-0001")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0001_sessions_start_in_build_and_record_mode_switches():
    raise NotImplementedError(
        "check that every agent is told it starts in Build, that `<advise>` and `<build>` "
        "switch modes only outside backticks, and that each switch is recorded with a UTC "
        "timestamp (plan step 4)"
    )


@pytest.mark.requirement("LA-REQ-0002")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0002_public_repository_holds_no_transcripts():
    raise NotImplementedError(
        "check that an agent's public repository has no transcript files, once it exists "
        "(plan step 2)"
    )


@pytest.mark.requirement("LA-REQ-0003")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0003_transcripts_go_to_the_project_and_the_private_repository():
    raise NotImplementedError(
        "check that committing project work also commits its transcript to the agent's "
        "private repository, and agent development only there (plan step 5)"
    )


@pytest.mark.requirement("LA-REQ-0004")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0004_scripts_read_settings_from_policy_council_yaml():
    raise NotImplementedError(
        "check that the launch target and other scripts read council settings from "
        "`policy-council.yaml` (plan step 3)"
    )


@pytest.mark.requirement("LA-REQ-0005")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0005_an_agents_version_comes_from_its_own_repository():
    raise NotImplementedError(
        "check that the attribution check takes the agent's version from the agent's own "
        "repository, not from policy-council's or the project's (plan steps 2 and 7)"
    )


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
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)

    def ignored(name: str) -> bool:
        check = ["git", "check-ignore", "-q", "--no-index", name]
        return subprocess.run(check, cwd=root, check=False).returncode == 0

    assert ignored(".env.local")
    assert not ignored(".env.local.example")
    # This repository follows the same rule.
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
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0011_a_devroot_holds_its_clones_in_their_places():
    raise NotImplementedError(
        "check that a configured DevRoot's clones of the framework, the Primary Agent's public "
        "and private repositories and each community agent are in repos/framework, "
        "repos/primary/public, repos/primary/private and repos/community/<agent>, with "
        "origins matching the settings (plan step 2j)"
    )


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
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0013_the_bootstrap_runs_only_from_a_policy_council_working_copy():
    raise NotImplementedError(
        "check that the bootstrap refuses to run from a working copy whose origin URL doesn't "
        "contain policy-council, and runs from one that does (plan step 2i)"
    )


@pytest.mark.requirement("LA-REQ-0014")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0014_the_bootstrap_refuses_a_directory_that_isnt_empty():
    raise NotImplementedError(
        "check that the bootstrap accepts a DEV_ROOT holding only .env, .env.local and "
        ".DS_Store, and refuses one holding any other file or folder (plan step 2i)"
    )


@pytest.mark.requirement("LA-REQ-0015")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0015_the_bootstraps_settings_and_their_precedence():
    raise NotImplementedError(
        "check that the environment overrides .env.local, which overrides .env, both read from "
        "DEV_ROOT only, and that unset settings take LA-DES-0016's defaults (plan step 2i)"
    )


@pytest.mark.requirement("LA-REQ-0016")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0016_configuring_needs_the_primary_agents_urls():
    raise NotImplementedError(
        "check that configuring a DevRoot fails without the Primary Agent's public or private "
        "URL, and never fills either in by default (plan step 2j)"
    )


@pytest.mark.requirement("LA-REQ-0017")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0017_community_agents_have_no_github_app():
    raise NotImplementedError(
        "check that settings giving a github_app to a COMMUNITY agent's repository are refused, "
        "and that a COMMUNITY agent without one is accepted (plan step 2j)"
    )


@pytest.mark.requirement("LA-REQ-0018")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0018_the_diagnostic_reports_each_check_without_pushing_or_secrets():
    raise NotImplementedError(
        "check that the DevRoot Diagnostic reports pass or fail for each check, never pushes, "
        "and never prints the value of a variable the settings name (plan step 2k)"
    )
