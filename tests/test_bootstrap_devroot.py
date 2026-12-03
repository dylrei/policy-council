"""Tests for `scripts/bootstrap_devroot.py`, the first phase of setting up a DevRoot (LA-DES-0014),
and for starting the Community Jefferson that the second phase uses."""

import os
import subprocess

import pytest


def run(bootstrap, dev_root, environ=None, tool="claude"):
    dev_root.mkdir(exist_ok=True)
    # The process environment carries the redirect to the stand-ins.
    return bootstrap.bootstrap(
        dev_root, lambda: tool, {**os.environ, **(environ or {})}
    )


def test_bootstrap_clones_copies_and_advises(bootstrap, tmp_path):
    dev_root = tmp_path / "devroot"
    tool, done = run(bootstrap, dev_root, tool="vibe")
    assert tool == "vibe"
    assert (dev_root / "repos/framework/.policy-council/CORE.md").is_file()
    assert (dev_root / "repos/community/jefferson/PROFILE.md").is_file()
    for name in ("Makefile", "AGENTS.md", "CLAUDE.md", "policy-council.md"):
        assert (dev_root / name).is_file(), name
    assert (dev_root / "minutes/jefferson").is_dir()
    assert not (dev_root / "policy-council.yaml").exists()
    assert any("repos/community/jefferson" in line for line in done)
    assert "make setup TOOL=vibe" in bootstrap.advice(dev_root, tool)
    assert "make setup\n" in bootstrap.advice(dev_root, "claude")


def test_the_community_jefferson_is_cloned_without_credentials(bootstrap):
    env = bootstrap.anonymous_env({"GIT_CONFIG_COUNT": "1"})
    assert env["GIT_CONFIG_KEY_1"] == "credential.helper"
    assert env["GIT_CONFIG_VALUE_1"] == ""
    assert env["GIT_CONFIG_COUNT"] == "2"
    assert env["GIT_TERMINAL_PROMPT"] == "0"


def test_the_framework_is_cloned_at_its_branch(bootstrap, tmp_path):
    dev_root = tmp_path / "devroot"
    dev_root.mkdir()
    (dev_root / ".env.local").write_text(
        "POLICY_FRAMEWORK_URL=https://github.com/example/branched\n"
        "POLICY_FRAMEWORK_BRANCH=work\n"
    )
    run(bootstrap, dev_root)
    branch = subprocess.run(
        ["git", "branch", "--show-current"],
        cwd=dev_root / "repos/framework",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    assert branch == "work"


def test_a_framework_without_a_template_is_a_useful_error(bootstrap, tmp_path):
    dev_root = tmp_path / "devroot"
    environ = {"POLICY_FRAMEWORK_URL": "https://github.com/example/bare-framework"}
    with pytest.raises(bootstrap.BootstrapError) as error:
        run(bootstrap, dev_root, environ)
    message = str(error.value)
    assert (
        "devroot-template/ is missing Makefile, AGENTS.md, policy-council.md" in message
    )
    assert "POLICY_FRAMEWORK_BRANCH" in message
    assert "Empty it, apart from .env and .env.local" in message


def test_the_tool_is_asked_for_before_the_template_is_copied(bootstrap, tmp_path):
    dev_root = tmp_path / "devroot"
    dev_root.mkdir()

    def ask_tool():
        assert not (dev_root / "Makefile").exists()
        assert (dev_root / "repos/community/jefferson").is_dir()
        return "claude"

    bootstrap.bootstrap(dev_root, ask_tool, dict(os.environ))


def test_the_community_jefferson_starts_read_only_with_its_profile(
    bootstrap, make_devroot, tmp_path
):
    dev_root = tmp_path / "devroot"
    run(bootstrap, dev_root)
    devroot = make_devroot.devroot
    command = devroot.community_command(dev_root, "claude")
    assert command[:3] == ["claude", "--permission-mode", "acceptEdits"]
    assert command[-1] == "# Core\n\n# Jefferson\n"
    assert devroot.community_command(dev_root, "vibe")[0] == "vibe"
    env = devroot.community_environment({})
    assert env["GIT_CONFIG_KEY_0"] == "credential.https://github.com.helper"
    assert env["GIT_CONFIG_VALUE_0"] == ""
    assert env["POLICY_COUNCIL_AGENT"] == "jefferson"
    assert env["GH_TOKEN"] != ""


def test_a_community_jefferson_without_a_profile_is_a_useful_error(
    bootstrap, make_devroot, tmp_path
):
    dev_root = tmp_path / "devroot"
    run(bootstrap, dev_root)
    (dev_root / "repos/community/jefferson/PROFILE.md").unlink()
    with pytest.raises(
        RuntimeError, match="repos/community/jefferson/PROFILE.md is missing"
    ):
        make_devroot.devroot.community_command(dev_root, "claude")
