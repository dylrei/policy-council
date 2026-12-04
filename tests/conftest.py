"""Shared fixtures: DevRoots made against local repositories that stand in for GitHub's."""

import importlib.util
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_devroot():
    return load_script("devroot")


def remote(base: Path, slug: str, files: dict[str, str], branch: str = "main") -> None:
    """A bare repository at base/<slug>.git with one commit holding files, on branch."""
    work = base / "work" / slug
    work.mkdir(parents=True)
    for name, text in files.items():
        (work / name).parent.mkdir(parents=True, exist_ok=True)
        (work / name).write_text(text, encoding="utf-8")
    env = ("-c", "user.name=Test", "-c", "user.email=test@example.com")
    subprocess.run(["git", "init", "-q", "-b", branch], cwd=work, check=True)
    subprocess.run(["git", "add", "-A"], cwd=work, check=True)
    subprocess.run(["git", *env, "commit", "-q", "-m", "One"], cwd=work, check=True)
    bare = base / f"{slug}.git"
    subprocess.run(["git", "clone", "-q", "--bare", str(work), str(bare)], check=True)


def redirect_github(remotes: Path, monkeypatch) -> None:
    """Fetch every https://github.com/ address from the stand-ins in remotes instead."""
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", f"url.file://{remotes}/.insteadOf")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "https://github.com/")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.delenv("POLICY_COUNCIL_SETTINGS", raising=False)
    for name in (
        "POLICY_FRAMEWORK_URL",
        "POLICY_FRAMEWORK_BRANCH",
        "POLICY_AGENT_JEFFERSON_URL",
    ):
        monkeypatch.delenv(name, raising=False)


def template_files() -> dict[str, str]:
    return {
        f"devroot-template/{name}": (ROOT / "devroot-template" / name).read_text()
        for name in ("Makefile", "AGENTS.md", "CLAUDE.md", "policy-council.md")
    }


@pytest.fixture
def make_devroot(tmp_path, monkeypatch):
    """A DevRoot bootstrapped and configured for `alice`, cloning from local repositories that
    stand in for GitHub's."""
    devroot = load_devroot()
    bootstrap = load_script("bootstrap_devroot")
    remotes = tmp_path / "remotes"
    remote(
        remotes,
        "example/policy-council",
        {
            ".policy-council/CORE.md": "# Core\n",
            ".policy-council/alice/ALICE.md": "# Alice\n",
            ".policy-council/ADVISE.md": "# Advise mode\n",
            **template_files(),
        },
    )
    remote(remotes, "example/alice", {"README.md": "# Alice\n"})
    remote(remotes, "example/alice-private", {"README.md": "# Private\n"})
    remote(remotes, "example/jefferson", {"PROFILE.md": "# Jefferson\n"})
    redirect_github(remotes, monkeypatch)
    root = tmp_path / "devroot"
    root.mkdir()
    (root / ".env").write_text(
        "POLICY_FRAMEWORK_URL=https://github.com/example/policy-council\n"
        "POLICY_AGENT_JEFFERSON_URL=https://github.com/example/jefferson\n"
    )
    bootstrap.bootstrap(root, lambda: "claude", dict(os.environ))

    def make(*extra: str):
        args = ["configure", "--operator", "example-op", "--agent", "Alice"]
        args += ["--tool", "claude"]
        args += ["--public", "https://github.com/example/alice"]
        args += ["--private", "https://github.com/example/alice-private"]
        args += ["--app-id", "321", "--installation-id", "654"]
        args += ["--login", "example-alice[bot]", "--user-id", "987", *extra]
        environ = dict(os.environ)
        options, notes = devroot.complete(
            root, devroot.parser().parse_args(args), environ
        )
        return root, notes + devroot.configure(root, options, environ)

    make.devroot = devroot
    make.root = root
    return make


@pytest.fixture
def bootstrap(tmp_path, monkeypatch):
    """The bootstrap script, with stand-ins for policy-council (on `main`; on a `work`
    branch; and without a template) and for Jefferson's public repository."""
    module = load_script("bootstrap_devroot")
    template = template_files()
    remotes = tmp_path / "remotes"
    framework = {".policy-council/CORE.md": "# Core\n", **template}
    remote(remotes, "dylrei/policy-council", framework)
    remote(remotes, "example/bare-framework", {"README.md": "# No template\n"})
    remote(remotes, "example/branched", framework, branch="work")
    remote(remotes, "dylrei/jefferson", {"PROFILE.md": "# Jefferson\n"})
    redirect_github(remotes, monkeypatch)
    module.remotes = remotes
    return module
