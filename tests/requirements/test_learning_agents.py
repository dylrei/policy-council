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
