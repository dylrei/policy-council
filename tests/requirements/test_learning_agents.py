"""Tests traced to the requirements in `requirements/learning-agents.md` (prefix LA)."""

import pytest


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
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0006_settings_name_secrets_and_never_hold_them():
    raise NotImplementedError(
        "check that a generated `policy-council.yaml` holds no secret values, only the names of "
        "the environment variables that hold them (plan step 2c)"
    )


@pytest.mark.requirement("LA-REQ-0007")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0007_secret_variables_are_listed_and_env_local_is_ignored():
    raise NotImplementedError(
        "check that every variable the YAML file names is in `.env.local.example`, and that "
        "`.env.local` is ignored by git while `.env.local.example` isn't (plan step 2c)"
    )


@pytest.mark.requirement("LA-REQ-0008")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0008_a_devroot_holds_the_three_clones():
    raise NotImplementedError(
        "check that setting up a DevRoot clones the public, private and framework repositories "
        "into `repos/public`, `repos/private` and `repos/framework` (plan step 2c)"
    )


@pytest.mark.requirement("LA-REQ-0009")
@pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
def test_la_req_0009_both_files_name_the_same_primary_agent():
    raise NotImplementedError(
        "check that `policy-council.md` and `policy-council.yaml` name the same single Primary "
        "Agent, and that scripts follow `policy-council.md` if they don't (plan step 2c)"
    )
