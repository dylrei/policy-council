"""Check that Claude Code and Mistral Vibe permissions are equivalent.

Compares `.claude/settings.json` with `.vibe/config.toml` after normalizing both to plain command
prefixes (shell rules) and path patterns (file-read rules). Exits 1 if they differ.
Run from the project root: `make agent-config-check`. To check another folder's settings, such as a
DevRoot's, name it: `make agent-config-check DIR=<folder>`, or pass it as the script's argument.
"""

import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def claude_rules(rules: list[str], tool: str) -> set[str]:
    """Extract the inside of `Tool(...)` rules, dropping a trailing ` *` wildcard."""
    out = set()
    for rule in rules:
        if rule.startswith(f"{tool}(") and rule.endswith(")"):
            inner = rule[len(tool) + 1 : -1]
            out.add(inner.removesuffix(" *"))
    return out


def path_key(pattern: str) -> str:
    """Normalize a path pattern so `~/.ssh/**` and `**/.ssh/**` compare equal."""
    return pattern.removeprefix("~/").removeprefix("**/")


def compare(label: str, claude: set[str], vibe: set[str]) -> bool:
    only_claude, only_vibe = sorted(claude - vibe), sorted(vibe - claude)
    for item in only_claude:
        print(f"FAIL  {label}: only in Claude Code: {item!r}")
    for item in only_vibe:
        print(f"FAIL  {label}: only in Vibe: {item!r}")
    if not (only_claude or only_vibe):
        print(f"PASS  {label}: {len(claude)} rule(s) match")
    return not (only_claude or only_vibe)


def main(argv: list[str]) -> int:
    folder = Path(argv[0]) if argv else ROOT
    claude_path = folder / ".claude" / "settings.json"
    vibe_path = folder / ".vibe" / "config.toml"
    for path in (claude_path, vibe_path):
        if not path.is_file():
            print(f"FAIL  {path} doesn't exist")
            return 1
    claude = json.loads(claude_path.read_text())["permissions"]
    vibe = tomllib.loads(vibe_path.read_text())["tools"]
    results = [
        compare(
            "shell deny",
            claude_rules(claude.get("deny", []), "Bash"),
            set(vibe["bash"].get("denylist", [])),
        ),
        compare(
            "shell allow",
            claude_rules(claude.get("allow", []), "Bash"),
            set(vibe["bash"].get("allowlist", [])),
        ),
        compare(
            "file-read deny",
            {path_key(p) for p in claude_rules(claude.get("deny", []), "Read")},
            {path_key(p) for p in vibe.get("read_file", {}).get("denylist", [])},
        ),
    ]
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
