"""Tests for `scripts/devroot.py`: making and starting a DevRoot (LA-DES-0010 to LA-DES-0013)."""

import pytest
import yaml


def test_create_writes_the_devroots_files_and_settings(make_devroot):
    root, _ = make_devroot()
    for name in (
        "AGENTS.md",
        "CLAUDE.md",
        "policy-council.md",
        "Makefile",
        ".gitignore",
    ):
        assert (root / name).is_file(), name
        assert "${" not in (root / name).read_text(encoding="utf-8"), name
    data = yaml.safe_load((root / "policy-council.yaml").read_text(encoding="utf-8"))
    assert data["primary_agent"] == "alice"
    assert data["agents"]["alice"]["affiliation"] == "OWNED"
    repositories = data["agents"]["alice"]["repositories"]
    assert repositories["private"] == {
        "url": "https://github.com/example/alice-private",
        "github_app": "example-alice",
    }
    assert data["framework_repository"] == {
        "url": "https://github.com/example/policy-council"
    }
    app = data["github_apps"]["example-alice"]
    assert app["private_key_path_env"] == "EXAMPLE_ALICE_GITHUB_APP_KEY"
    assert (app["app_id"], app["installation_id"], app["user_id"]) == (321, 654, 987)
    assert "uv run --quiet --project $(FRAMEWORK)" in (root / "Makefile").read_text()
    assert (root / "CLAUDE.md").read_text() == "@AGENTS.md\n"


def test_create_keeps_what_exists_unless_forced(make_devroot):
    root, _ = make_devroot()
    (root / "AGENTS.md").write_text("mine\n", encoding="utf-8")
    _, done = make_devroot()
    assert (root / "AGENTS.md").read_text() == "mine\n"
    assert "kept AGENTS.md (exists)" in done
    assert any(line.startswith("kept ") and "repos/private" in line for line in done)
    make_devroot("--force")
    assert (root / "AGENTS.md").read_text() != "mine\n"


def test_missing_answers_are_errors_when_not_interactive(make_devroot):
    devroot = make_devroot.devroot
    options = devroot.parser().parse_args(["create", "--agent", "nobody"])
    with pytest.raises(RuntimeError, match="missing --public"):
        devroot.complete(options, interactive=False)


def test_launch_starts_the_primary_agent_with_its_identity(make_devroot, monkeypatch):
    root, _ = make_devroot()
    devroot = make_devroot.devroot
    (root / ".env.local").write_text(
        "EXAMPLE_ALICE_GITHUB_APP_KEY=/keys/alice.pem\nTOOL=vibe\n"
    )
    data = devroot.settings.load(root / "policy-council.yaml")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(root / "no-config"))
    env = devroot.launch_environment(root, "alice", data, {"GIT_CONFIG_COUNT": "0"})
    assert env["POLICY_COUNCIL_AGENT"] == "alice"
    assert env["POLICY_COUNCIL_SETTINGS"] == str(root / "policy-council.yaml")
    assert env["EXAMPLE_ALICE_GITHUB_APP_KEY"] == "/keys/alice.pem"
    assert env["TOOL"] == "vibe"
    assert env["GIT_AUTHOR_NAME"] == "example-alice[bot]"
    assert (
        env["GIT_COMMITTER_EMAIL"] == "987+example-alice[bot]@users.noreply.github.com"
    )
    assert env["GH_TOKEN"] == "use-scripts/agent-gh"
    pairs = {
        (env[f"GIT_CONFIG_KEY_{n}"], env[f"GIT_CONFIG_VALUE_{n}"])
        for n in range(int(env["GIT_CONFIG_COUNT"]))
    }
    assert ("credential.https://github.com.useHttpPath", "true") in pairs
    assert ("credential.https://github.com.helper", "") in pairs
    assert any(
        key == "credential.https://github.com.helper"
        and "uv run --quiet --project" in value
        for key, value in pairs
    )
    command = devroot.launch_command(root, "alice", "claude", env)
    assert command[:3] == ["claude", "--permission-mode", "acceptEdits"]
    assert command[-1] == "# Core\n\n# Alice\n"
    assert devroot.launch_command(root, "alice", "vibe", env)[0] == "vibe"


def test_the_profile_moves_to_the_public_repository_once_it_has_one(make_devroot):
    root, _ = make_devroot()
    devroot = make_devroot.devroot
    framework_profile = root / "repos/framework/.policy-council/alice/ALICE.md"
    assert devroot.profile(root, "alice") == framework_profile
    (root / "repos/public/PROFILE.md").write_text("# Alice, in public\n")
    assert devroot.profile(root, "alice") == root / "repos/public/PROFILE.md"
