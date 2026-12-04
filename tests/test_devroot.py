"""Tests for `scripts/devroot.py`: configuring a bootstrapped DevRoot and starting its agents
(LA-DES-0014 to LA-DES-0022)."""

import os

import pytest
import yaml


def test_configure_writes_the_settings_and_names_the_primary_agent(make_devroot):
    root, done = make_devroot()
    data = yaml.safe_load((root / "policy-council.yaml").read_text(encoding="utf-8"))
    assert data["primary_agent"] == "alice"
    assert data["agents"]["alice"]["affiliation"] == "OWNED"
    assert data["agents"]["alice"]["repositories"]["private"] == {
        "url": "https://github.com/example/alice-private",
        "github_app": "example-alice",
    }
    # The Community Jefferson is listed read-only, keyed apart from any owned Jefferson.
    assert data["agents"]["jefferson-community"] == {
        "affiliation": "COMMUNITY",
        "repositories": {"public": {"url": "https://github.com/example/jefferson"}},
    }
    assert data["framework_repository"] == {
        "url": "https://github.com/example/policy-council"
    }
    app = data["github_apps"]["example-alice"]
    assert app["private_key_path_env"] == "EXAMPLE_ALICE_GITHUB_APP_KEY"
    assert (app["app_id"], app["installation_id"], app["user_id"]) == (321, 654, 987)
    md = (root / "policy-council.md").read_text(encoding="utf-8")
    assert "Primary Agent: alice\n" in md
    assert "No Primary Agent has been chosen yet" not in md
    example = (root / ".env.local.example").read_text(encoding="utf-8")
    assert "EXAMPLE_ALICE_GITHUB_APP_KEY=\n" in example
    assert "TOOL=claude\n" in example
    assert any("repos/primary/private" in line for line in done)


def test_configuring_again_replaces_the_settings_and_keeps_the_clones(make_devroot):
    root, _ = make_devroot()
    root, done = make_devroot("--tool", "vibe")
    md = (root / "policy-council.md").read_text(encoding="utf-8")
    assert md.count("Primary Agent: alice") == 1
    assert "TOOL=vibe" in (root / ".env.local.example").read_text()
    assert any(
        line.startswith("kept ") and "repos/primary/public" in line for line in done
    )


def test_configuring_again_keeps_local_agents_listed_by_hand(make_devroot):
    root, _ = make_devroot()
    path = root / "policy-council.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    yesman = {"affiliation": "LOCAL", "path": "repos/framework/.policy-council/yesman"}
    data["agents"]["yesman"] = yesman
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    make_devroot("--tool", "vibe")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert data["agents"]["yesman"] == yesman
    assert data["primary_agent"] == "alice"


def test_the_person_confirms_settings_already_given(make_devroot, monkeypatch):
    devroot, root = make_devroot.devroot, make_devroot.root
    assert devroot.configured(root, {}) == {}
    (root / ".env.local").write_text(
        "POLICY_AGENT_PRIMARY_PUBLIC_URL=https://github.com/example/alice\n"
        "EXAMPLE_ALICE_GITHUB_APP_KEY=/keys/alice.pem\n"
    )
    # Only the Primary Agent's settings are shown, never other values from the env files.
    assert devroot.configured(root, {}) == {
        "POLICY_AGENT_PRIMARY_PUBLIC_URL": "https://github.com/example/alice"
    }
    # A setting the person doesn't give is taken from the environment, and said so...
    options = devroot.parser().parse_args(
        ["configure", "--operator", "example-op", "--agent", "alice"]
        + ["--private", "https://github.com/example/p"]
        + [
            "--app-id",
            "1",
            "--installation-id",
            "2",
            "--login",
            "a[bot]",
            "--user-id",
            "3",
        ]
        + ["--tool", "claude"]
    )
    options, notes = devroot.complete(root, options, {})
    assert options.public == "https://github.com/example/alice"
    assert "POLICY_AGENT_PRIMARY_PUBLIC_URL" in notes[0]
    # ...and one the person gives prevails over it (LA-DES-0022).
    options.public = "https://github.com/example/other"
    options, notes = devroot.complete(root, options, {})
    assert options.public == "https://github.com/example/other"
    assert notes == []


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
    # The operator given at setup is named in the agent's attribution lines (LA-DES-0031).
    assert data["operator"] == "example-op"
    assert env["POLICY_COUNCIL_OPERATOR"] == "example-op"
    pairs = {
        (env[f"GIT_CONFIG_KEY_{n}"], env[f"GIT_CONFIG_VALUE_{n}"])
        for n in range(int(env["GIT_CONFIG_COUNT"]))
    }
    assert ("credential.https://github.com.useHttpPath", "true") in pairs
    assert ("credential.https://github.com.helper", "") in pairs
    command = devroot.launch_command(root, "alice", "claude", env)
    assert command[:3] == ["claude", "--permission-mode", "acceptEdits"]
    assert command[-1] == "# Core\n\n# Alice\n"
    assert devroot.launch_command(root, "alice", "vibe", env)[0] == "vibe"


def test_a_sandboxed_agent_keeps_its_tools_inside_the_devroot(make_devroot):
    root, _ = make_devroot()
    devroot = make_devroot.devroot
    env = {"XDG_CONFIG_HOME": str(root / "config")}
    assert not devroot.sandboxed(root, "alice", env)
    # The DevRoot's settings turn it on, unless the grant file, which wins, turns it off.
    (root / ".claude").mkdir(exist_ok=True)
    (root / ".claude" / "settings.json").write_text('{"sandbox": {"enabled": true}}')
    assert devroot.sandboxed(root, "alice", env)
    grant = devroot.grant_file("alice", env)
    grant.parent.mkdir(parents=True)
    grant.write_text('{"sandbox": {"enabled": false}}')
    assert not devroot.sandboxed(root, "alice", env)
    grant.write_text('{"permissions": {}}')
    assert devroot.sandboxed(root, "alice", env)

    sandbox_env = devroot.sandbox_environment(root, {"UV_CACHE_DIR": "/mine"})
    assert sandbox_env["UV_CACHE_DIR"] == "/mine"
    assert sandbox_env["GIT_CONFIG_GLOBAL"] == os.devnull
    assert sandbox_env["PRE_COMMIT_HOME"] == str(root / ".cache" / "pre-commit")
    assert sandbox_env["GH_CONFIG_DIR"] == str(root / ".cache" / "gh")
    assert (root / ".cache" / "gh").is_dir()


def test_the_profile_moves_to_the_public_repository_once_it_has_one(make_devroot):
    root, _ = make_devroot()
    devroot = make_devroot.devroot
    framework_profile = root / "repos/framework/.policy-council/alice/ALICE.md"
    assert devroot.profile(root, "alice") == framework_profile
    (root / "repos/primary/public/PROFILE.md").write_text("# Alice, in public\n")
    assert devroot.profile(root, "alice") == root / "repos/primary/public/PROFILE.md"


def test_configuring_before_bootstrapping_is_an_error(make_devroot, tmp_path):
    devroot = make_devroot.devroot
    options = devroot.parser().parse_args(["configure"])
    with pytest.raises(RuntimeError, match="bootstrap the DevRoot first"):
        devroot.configure(tmp_path / "elsewhere", options, {})
