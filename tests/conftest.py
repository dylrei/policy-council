"""Shared fixtures: a DevRoot made by `scripts/devroot.py` against local stand-in repositories."""

import importlib.util
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load_devroot():
    spec = importlib.util.spec_from_file_location(
        "devroot", ROOT / "scripts" / "devroot.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def remote(base: Path, slug: str, files: dict[str, str]) -> None:
    """A bare repository at base/<slug>.git with one commit holding files."""
    work = base / "work" / slug
    work.mkdir(parents=True)
    for name, text in files.items():
        (work / name).parent.mkdir(parents=True, exist_ok=True)
        (work / name).write_text(text, encoding="utf-8")
    env = ("-c", "user.name=Test", "-c", "user.email=test@example.com")
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=work, check=True)
    subprocess.run(["git", "add", "-A"], cwd=work, check=True)
    subprocess.run(["git", *env, "commit", "-q", "-m", "One"], cwd=work, check=True)
    bare = base / f"{slug}.git"
    subprocess.run(["git", "clone", "-q", "--bare", str(work), str(bare)], check=True)


@pytest.fixture
def make_devroot(tmp_path, monkeypatch):
    """Make a DevRoot for `alice`, cloning from local repositories that stand in for GitHub's."""
    devroot = load_devroot()
    remotes = tmp_path / "remotes"
    remote(
        remotes,
        "example/policy-council",
        {
            ".policy-council/CORE.md": "# Core\n",
            ".policy-council/alice/ALICE.md": "# Alice\n",
        },
    )
    remote(remotes, "example/alice", {"README.md": "# Alice\n"})
    remote(remotes, "example/alice-private", {"README.md": "# Private\n"})
    # Every https://github.com/ address is fetched from the stand-ins instead.
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", f"url.file://{remotes}/.insteadOf")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "https://github.com/")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.delenv("POLICY_COUNCIL_SETTINGS", raising=False)

    def make(*extra: str):
        root = tmp_path / "devroot"
        args = ["create", "--agent", "Alice", "--dev-root", str(root)]
        args += ["--public", "https://github.com/example/alice"]
        args += ["--private", "https://github.com/example/alice-private"]
        args += ["--framework", "https://github.com/example/policy-council"]
        args += ["--app-id", "321", "--installation-id", "654"]
        args += ["--login", "example-alice[bot]", "--user-id", "987", *extra]
        options = devroot.complete(devroot.parser().parse_args(args), interactive=False)
        return root, devroot.create(options)

    make.devroot = devroot
    return make
