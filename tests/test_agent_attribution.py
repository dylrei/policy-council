"""Tests for `scripts/agent_attribution.py` (PC-DES-0037, PC-DES-0038)."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "agent_attribution", ROOT / "scripts" / "agent_attribution.py"
)
attribution = importlib.util.module_from_spec(spec)
spec.loader.exec_module(attribution)

GOOD = "Agent-Attribution: Alice/1.2.0; Some Model/5.5"


@pytest.mark.parametrize(
    ("tags", "version"),
    [
        ([], "unversioned"),
        (["latest", "1.2", "v1", "release-1.0.0", "01.0.0"], "unversioned"),
        (["1.2.0", "v1.10.0", "1.9.9"], "1.10.0"),
        (["1.0.0", "v2.0.0-rc.1"], "1.0.0"),
        (["2.0.0-rc.1"], "unversioned"),
        (["1.0.0+build.5"], "1.0.0+build.5"),
    ],
)
def test_the_version_is_the_highest_release(tags, version):
    assert attribution.highest_release(tags) == version


def test_a_correct_line_passes_whatever_the_agents_case():
    assert attribution.problem([GOOD], "alice", "1.2.0") is None
    assert attribution.problem(["Refs: #1", GOOD], "Alice", "1.2.0") is None


@pytest.mark.parametrize(
    "trailers",
    [
        [],
        ["Refs: #1"],
        [GOOD, GOOD],
        [GOOD, "Refs: #1"],
        ["Agent-Attribution: Alice/1.2.0"],
        ["Agent-Attribution: Alice/1.2.0; Some Model"],
        ["Agent-Attribution: Alice; Some Model/5.5"],
        ["Agent-Attribution: Bob/1.2.0; Some Model/5.5"],
        ["Agent-Attribution: Alice/1.1.0; Some Model/5.5"],
        ["Agent-Attribution: Alice/unversioned; Some Model/5.5"],
    ],
)
def test_a_missing_malformed_or_wrong_line_is_refused(trailers):
    assert attribution.problem(trailers, "alice", "1.2.0")
