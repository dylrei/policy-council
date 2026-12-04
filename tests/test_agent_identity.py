"""Tests for `scripts/agent_identity.py`, an agent's own GitHub identity (PC-DES-0034, 0035)."""

import base64
import importlib.util
import io
import json
import os
import ssl
import subprocess
import urllib.error
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "agent_identity", ROOT / "scripts" / "agent_identity.py"
)
identity = importlib.util.module_from_spec(spec)
spec.loader.exec_module(identity)

CONFIG = """# Not secret.
GITHUB_APP_ID=123
GITHUB_APP_INSTALLATION_ID=456
GITHUB_APP_LOGIN=example-alice[bot]
GITHUB_APP_USER_ID=789
GITHUB_REPOSITORY=example/council
"""


@pytest.fixture
def project(tmp_path, monkeypatch):
    """A project with an identity for `alice`, and a private key outside it."""
    root = tmp_path / "project"
    agent = root / ".policy-council" / "alice"
    agent.mkdir(parents=True)
    (agent / "github-app.env").write_text(CONFIG, encoding="utf-8")
    (agent / "ALICE.md").write_text("# Alice\n", encoding="utf-8")
    (root / ".policy-council" / "bob").mkdir()
    (root / ".policy-council" / "bob" / "BOB.md").write_text("# Bob\n")
    for name in ("Makefile", "Makefile.local"):
        (root / name).write_text((ROOT / name).read_text(encoding="utf-8"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("POLICY_COUNCIL_AGENT", "alice")
    key = identity.key_path("alice")
    key.parent.mkdir(parents=True)
    subprocess.run(["openssl", "genrsa", "-out", str(key), "2048"], check=True)
    key.chmod(0o600)
    return root


def test_the_request_is_signed_with_the_apps_key(project, tmp_path):
    key = identity.key_path("alice")
    header, claims, signature = identity.app_jwt("123", key, 1000).split(".")

    def decode(part: str) -> bytes:
        return identity.base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))

    assert json.loads(decode(header))["alg"] == "RS256"
    assert json.loads(decode(claims)) == {"iat": 940, "exp": 1540, "iss": "123"}
    public, signed = tmp_path / "public.pem", tmp_path / "signature"
    command = ["openssl", "rsa", "-in", str(key), "-pubout", "-out", str(public)]
    subprocess.run(command, check=True)
    signed.write_bytes(decode(signature))
    verify = ["openssl", "dgst", "-sha256", "-verify", str(public)]
    verify += ["-signature", str(signed)]
    subprocess.run(verify, input=f"{header}.{claims}".encode(), check=True)


def test_tokens_are_limited_to_the_repository_and_its_permissions(project, monkeypatch):
    seen = {}

    def urlopen(request, timeout, context):
        assert context.verify_mode == ssl.CERT_REQUIRED and context.check_hostname
        seen["url"] = request.full_url
        seen["body"] = json.loads(request.data)
        return io.BytesIO(b'{"token": "t0ken"}')

    monkeypatch.setattr(identity.urllib.request, "urlopen", urlopen)
    assert identity.installation_token("alice", project) == "t0ken"
    assert seen["url"].endswith("/app/installations/456/access_tokens")
    assert seen["body"] == {
        "repositories": ["council"],
        "permissions": {"contents": "write", "pull_requests": "write"},
    }


def test_git_gets_a_token_only_for_github(monkeypatch):
    monkeypatch.setenv("POLICY_COUNCIL_AGENT", "alice")
    monkeypatch.setattr(identity, "installation_token", lambda agent: "t0ken")
    github = "protocol=https\nhost=github.com\n"
    answer = "username=x-access-token\npassword=t0ken\n"
    assert identity.credential("get", github) == answer
    assert identity.credential("get", "protocol=https\nhost=example.com\n") == ""
    assert identity.credential("get", "protocol=http\nhost=github.com\n") == ""
    assert identity.credential("store", github) == ""


def test_gh_runs_as_the_agent_and_never_merges(monkeypatch, capsys):
    monkeypatch.setenv("POLICY_COUNCIL_AGENT", "alice")
    monkeypatch.setattr(identity, "installation_token", lambda agent: "t0ken")
    monkeypatch.setattr(
        identity, "config", lambda agent: {"GITHUB_REPOSITORY": "example/council"}
    )
    runs = []

    def run(command, env, check):
        runs.append((command, env["GH_TOKEN"], env["GH_REPO"]))
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(identity.subprocess, "run", run)
    assert identity.main(["gh", "pr", "create", "--title", "x"]) == 0
    expected = (["gh", "pr", "create", "--title", "x"], "t0ken", "example/council")
    assert runs == [expected]
    refused = (["auth", "token"], ["-R", "x"], [])
    for args in refused:
        assert identity.main(["gh", *args]) == 1, args
    assert len(runs) == 1
    assert "agents may run only" in capsys.readouterr().err
    # `gh api` runs as the agent too, except requests that merge (ADR-DES-0005).
    assert identity.main(["gh", "api", "repos/{owner}/{repo}/pulls/3/comments"]) == 0
    assert len(runs) == 2
    merge_query = "query=mutation { mergePullRequest(input: {}) { x } }"
    auto_merge_query = "query=mutation { enablePullRequestAutoMerge(input: {}) { x } }"
    merging = (
        ["api", "-X", "PUT", "repos/example/council/pulls/3/merge"],
        ["api", "repos/example/council/pulls/3/%6Derge", "-X", "PUT"],
        ["api", "graphql", "-f", merge_query],
        ["api", "graphql", "-f", auto_merge_query],
        ["api", "graphql", "-F", "query=@mutation.graphql"],
        ["api", "graphql", "--input", "query.json"],
    )
    for args in merging:
        assert identity.main(["gh", *args]) == 1, args
    assert len(runs) == 2
    # Merging: only the Primary Agent, and only with a pull request number.
    monkeypatch.setattr(identity, "primary_agent", lambda: "jefferson")
    for args in (
        ["pr", "merge", "1", "--model", "Some Model/5.5"],
        ["pr", "merge", "1", "--admin"],
        ["pr", "merge"],
    ):
        assert identity.main(["gh", *args]) == 1, args
    assert len(runs) == 2
    errors = capsys.readouterr().err
    assert "only the Primary Agent merges" in errors
    assert "usage: agent-gh pr merge <number> --model" in errors


def test_the_primary_agent_merges_an_approved_pull_request(monkeypatch):
    monkeypatch.setenv("POLICY_COUNCIL_AGENT", "alice")
    monkeypatch.delenv("POLICY_COUNCIL_OPERATOR", raising=False)
    monkeypatch.setattr(identity, "primary_agent", lambda: "alice")
    monkeypatch.setattr(identity, "installation_token", lambda agent: "t0ken")
    login = "example-alice[bot]"
    monkeypatch.setattr(
        identity,
        "config",
        lambda agent: {
            "GITHUB_REPOSITORY": "example/council",
            "GITHUB_APP_LOGIN": login,
        },
    )
    pull = {
        "state": "open",
        "user": {"login": login},
        "base": {"ref": "main"},
        "head": {"sha": "abc"},
        "mergeable_state": "clean",
        "title": "Do a thing",
    }
    approval = {"state": "APPROVED", "commit_id": "abc", "user": {"login": "owner"}}
    # Code owners come from main's CODEOWNERS, wherever GitHub would find it.
    codeowners = base64.b64encode(b"* @owner\n").decode()
    responses = {
        "/repos/example/council/pulls/7": pull,
        "/repos/example/council/pulls/7/reviews?per_page=100": [approval],
        "/repos/example/council/contents/CODEOWNERS?ref=main": {"content": codeowners},
    }

    def api_get(path, token):
        if path not in responses:
            raise urllib.error.HTTPError(path, 404, "Not Found", None, None)
        return responses[path]

    monkeypatch.setattr(identity, "api_get", api_get)
    runs = []
    real_run = subprocess.run

    def run(command, **options):
        if command[0] != "gh":  # git, for the agent's version
            return real_run(command, **options)
        runs.append((command, options["env"]["GH_TOKEN"]))
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(identity.subprocess, "run", run)
    version = identity.attribution_line("alice", "M/1").split("/")[1].split(";")[0]
    assert identity.main(["gh", "pr", "merge", "7", "--model", "Some Model/5.5"]) == 0
    body = f"Do a thing\n\nAgent-Attribution: Alice/{version}; Some Model/5.5"
    expected = ["gh", "pr", "merge", "7", "--merge", "--body", body]
    assert runs == [(expected + ["--match-head-commit", "abc"], "t0ken")]
    # A malformed model, or a push after the approval, stops it.
    assert identity.main(["gh", "pr", "merge", "7", "--model", "Some Model"]) == 1
    pull["head"]["sha"] = "def"
    assert identity.main(["gh", "pr", "merge", "7", "--model", "Some Model/5.5"]) == 1
    assert len(runs) == 1
    # In a DevRoot, the merge commit's line names the operator too (LA-DES-0031).
    pull["head"]["sha"] = "abc"
    monkeypatch.setenv("POLICY_COUNCIL_OPERATOR", "example-op")
    assert identity.main(["gh", "pr", "merge", "7", "--model", "Some Model/5.5"]) == 0
    assert f"Alice/{version} (example-op); Some Model/5.5" in runs[-1][0][6]
    # Into a development branch too, but only with a code owner's approval.
    pull["base"]["ref"] = "agent/stacked"
    assert identity.main(["gh", "pr", "merge", "7", "--model", "Some Model/5.5"]) == 0
    assert len(runs) == 3
    approval["user"]["login"] = "someone"
    assert identity.main(["gh", "pr", "merge", "7", "--model", "Some Model/5.5"]) == 1
    assert len(runs) == 3


def test_the_primary_agent_comes_from_policy_council_env(tmp_path):
    assert identity.primary_agent(tmp_path) == ""
    (tmp_path / "policy-council.env").write_text("AGENT=x\nPRIMARY_AGENT=Alice\n")
    assert identity.primary_agent(tmp_path) == "alice"


def test_a_missing_or_exposed_key_is_an_error(project, monkeypatch):
    key = identity.key_path("alice")
    assert identity.check_key("alice") == key
    key.chmod(0o644)
    with pytest.raises(RuntimeError, match="readable by others"):
        identity.check_key("alice")
    with pytest.raises(RuntimeError, match="no private key"):
        identity.check_key("bob")
    with pytest.raises(RuntimeError, match="no .policy-council/bob/github-app.env"):
        identity.config("bob", project)


def launch_environment(root: Path, agent: str) -> dict[str, str]:
    """The environment a launch target gives a tool, shown by a stand-in target."""
    (root / "show.mk").write_text("show-env:\n\t@env\n", encoding="utf-8")
    # Leave out an identity that the session running the tests has.
    skip = ("MAKEFLAGS", "MAKELEVEL", "MFLAGS", "AGENT", "POLICY_COUNCIL_AGENT")
    skip += ("GH_TOKEN",)
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in skip and not key.startswith("GIT_")
    }
    command = ["make", "-s", "-f", "Makefile", "-f", "show.mk", "show-env"]
    command += [f"AGENT={agent}", "AGENT_TARGETS=show-env"]
    result = subprocess.run(
        command, cwd=root, env=env, capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr
    pairs = (line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
    return dict(pairs)


def test_launch_targets_give_an_agent_its_own_identity(project):
    for name in ("alice", "Alice"):
        env = launch_environment(project, name)
        assert env["POLICY_COUNCIL_AGENT"] == "alice"
        email = "789+example-alice[bot]@users.noreply.github.com"
        for role in ("AUTHOR", "COMMITTER"):
            assert env[f"GIT_{role}_NAME"] == "example-alice[bot]"
            assert env[f"GIT_{role}_EMAIL"] == email
        # Plain `gh` fails instead of using the owner's login.
        assert env["GH_TOKEN"] == "use-scripts/agent-gh"
        settings = {
            (env[f"GIT_CONFIG_KEY_{n}"], env[f"GIT_CONFIG_VALUE_{n}"])
            for n in range(int(env["GIT_CONFIG_COUNT"]))
        }
        helper = "credential.https://github.com.helper"
        # The empty helper drops the owner's, so git can't fall back to it.
        assert (helper, "") in settings
        assert any(
            k == helper and v.startswith("!python3 ") and v.endswith("credential")
            for k, v in settings
        )


def test_an_agent_without_an_identity_is_unchanged(project):
    env = launch_environment(project, "bob")
    assert "GIT_AUTHOR_NAME" not in env
    assert "GH_TOKEN" not in env
    # Its session still knows which agent it is, for attribution (PC-DES-0037).
    assert env["POLICY_COUNCIL_AGENT"] == "bob"


def claude_command(root: Path, agent: str) -> str:
    skip = ("MAKEFLAGS", "MAKELEVEL", "MFLAGS", "AGENT")
    env = {key: value for key, value in os.environ.items() if key not in skip}
    command = ["make", "-s", "-n", "claude", f"AGENT={agent}"]
    result = subprocess.run(
        command, cwd=root, env=env, capture_output=True, text=True, check=True
    )
    return result.stdout


def test_only_an_agent_the_owner_grants_skips_personal_settings(project):
    assert "--setting-sources" not in claude_command(project, "alice")
    for agent in ("alice", "bob"):
        grant = identity.key_path(agent).parent / "claude-settings.json"
        grant.parent.mkdir(parents=True, exist_ok=True)
        grant.write_text("{}", encoding="utf-8")
    grant = identity.key_path("alice").parent / "claude-settings.json"
    expected = f'--setting-sources project,local --settings "{grant}"'
    assert expected in claude_command(project, "Alice")
    # Bob has a file but no GitHub identity, so a push would be the owner's: not granted.
    assert "--setting-sources" not in claude_command(project, "bob")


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


@pytest.fixture
def devroot(tmp_path, monkeypatch):
    """A DevRoot with a `policy-council.yaml` for `alice`, a key it names, and a clone."""
    root = tmp_path / "devroot"
    clone = root / "repos" / "public"
    clone.mkdir(parents=True)
    (root / "policy-council.yaml").write_text(SETTINGS, encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=clone, check=True)
    origin = ["git", "remote", "add", "origin", "https://github.com/example/alice.git"]
    subprocess.run(origin, cwd=clone, check=True)
    key = tmp_path / "keys" / "alice.pem"
    key.parent.mkdir()
    subprocess.run(["openssl", "genrsa", "-out", str(key), "2048"], check=True)
    key.chmod(0o600)
    monkeypatch.delenv("POLICY_COUNCIL_SETTINGS", raising=False)
    monkeypatch.setenv("EXAMPLE_ALICE_GITHUB_APP_KEY", str(key))
    monkeypatch.setenv("POLICY_COUNCIL_AGENT", "alice")
    monkeypatch.chdir(clone)
    return root


def capture_token_requests(monkeypatch) -> list[dict]:
    seen = []

    def urlopen(request, timeout, context):
        seen.append({"url": request.full_url, "body": json.loads(request.data)})
        return io.BytesIO(b'{"token": "t0ken"}')

    monkeypatch.setattr(identity.urllib.request, "urlopen", urlopen)
    return seen


def test_in_a_devroot_each_repository_gets_its_own_token(devroot, monkeypatch):
    seen = capture_token_requests(monkeypatch)
    github = "protocol=https\nhost=github.com\npath=example/alice-private.git\n"
    answer = "username=x-access-token\npassword=t0ken\n"
    assert identity.credential("get", github) == answer
    # Without a path, the token is for the current clone's origin.
    assert identity.credential("get", "protocol=https\nhost=github.com\n") == answer
    assert [request["body"]["repositories"] for request in seen] == [
        ["alice-private"],
        ["alice"],
    ]
    assert all(r["url"].endswith("/app/installations/654/access_tokens") for r in seen)


def test_in_a_devroot_unlisted_repositories_get_no_token(devroot, monkeypatch):
    seen = capture_token_requests(monkeypatch)
    for repository, message in (
        ("example/other", "isn't one of alice's repositories"),
        ("example/policy-council", "has no github_app"),
    ):
        with pytest.raises(RuntimeError, match=message):
            identity.installation_token("alice", repository=repository)
    assert seen == []


def test_in_a_devroot_the_key_comes_from_the_variable_the_settings_name(
    devroot, monkeypatch
):
    assert identity.main(["check"]) == 0
    monkeypatch.delenv("EXAMPLE_ALICE_GITHUB_APP_KEY")
    with pytest.raises(RuntimeError, match="set EXAMPLE_ALICE_GITHUB_APP_KEY"):
        identity.check("alice")
    assert identity.main(["check"]) == 1


def test_in_a_devroot_the_primary_agent_and_gh_repository_come_from_settings(
    devroot, monkeypatch
):
    assert identity.primary_agent() == "alice"
    monkeypatch.setattr(identity, "installation_token", lambda agent: "t0ken")
    runs = []

    def run(command, env, check):
        runs.append((command, env["GH_REPO"]))
        return subprocess.CompletedProcess(command, 0)

    real_run = identity.subprocess.run

    def dispatch(command, **options):
        if command[0] == "git":
            return real_run(command, **options)
        return run(command, options["env"], options["check"])

    monkeypatch.setattr(identity.subprocess, "run", dispatch)
    assert identity.main(["gh", "pr", "list"]) == 0
    assert runs == [(["gh", "pr", "list"], "example/alice")]


def test_a_stacked_pull_request_merges_through_the_asynchronous_api(monkeypatch):
    monkeypatch.setenv("POLICY_COUNCIL_AGENT", "alice")
    monkeypatch.delenv("POLICY_COUNCIL_OPERATOR", raising=False)
    monkeypatch.setattr(identity, "primary_agent", lambda: "alice")
    monkeypatch.setattr(identity, "installation_token", lambda agent: "t0ken")
    monkeypatch.setattr(identity, "attribution_line", lambda agent, model: "A: l")
    monkeypatch.setattr(identity.time, "sleep", lambda seconds: None)
    login = "example-alice[bot]"
    monkeypatch.setattr(
        identity,
        "config",
        lambda agent: {
            "GITHUB_REPOSITORY": "example/council",
            "GITHUB_APP_LOGIN": login,
        },
    )
    pull = {
        "number": 7,
        "state": "open",
        "user": {"login": login},
        "base": {"ref": "main"},
        "head": {
            "sha": "abc",
            "ref": "agent/x",
            "repo": {"full_name": "example/council"},
        },
        "mergeable_state": "clean",
        "title": "Do a thing",
    }
    approval = {"state": "APPROVED", "commit_id": "abc", "user": {"login": "owner"}}
    codeowners = base64.b64encode(b"* @owner\n").decode()
    polls = []
    responses = {
        "/repos/example/council/pulls/7": pull,
        "/repos/example/council/pulls/7/reviews?per_page=100": [approval],
        "/repos/example/council/contents/CODEOWNERS?ref=main": {"content": codeowners},
    }

    def api_get(path, token):
        if path.endswith("/merge-async/u1"):
            polls.append(path)
            if len(polls) == 1:
                return {"status": "pending", "details": {"uuid": "u1"}}
            return {"status": "merged", "details": {"sha": "m3rge"}}
        if path not in responses:
            raise urllib.error.HTTPError(path, 404, "Not Found", None, None)
        return responses[path]

    sent = []

    def api_send(method, path, token, body):
        sent.append((method, path, body))
        return 202, {"status": "pending", "details": {"uuid": "u1"}}

    monkeypatch.setattr(identity, "api_get", api_get)
    monkeypatch.setattr(identity, "api_send", api_send)
    stderr = "GraphQL: This pull request is part of a stack and " + identity.STACKED
    monkeypatch.setattr(
        identity.subprocess,
        "run",
        lambda command, **options: subprocess.CompletedProcess(command, 1, "", stderr),
    )
    assert identity.main(["gh", "pr", "merge", "7", "--model", "M/1"]) == 0
    assert sent == [
        (
            "PUT",
            "/repos/example/council/pulls/7/merge-async",
            {
                "commit_title": "Merge pull request #7 from example/agent/x",
                "commit_message": "Do a thing\n\nA: l",
                "sha": "abc",
                "merge_method": "merge",
                "merge_action": "direct_merge",
                "bypass_rules": False,
            },
        )
    ]
    assert len(polls) == 2
    # Any other failure isn't retried; a failed asynchronous merge is reported.
    monkeypatch.setattr(
        identity.subprocess,
        "run",
        lambda command, **options: subprocess.CompletedProcess(command, 1, "", "no"),
    )
    assert identity.main(["gh", "pr", "merge", "7", "--model", "M/1"]) == 1
    assert len(sent) == 1
