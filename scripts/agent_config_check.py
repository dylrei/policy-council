"""Check that Claude Code and Mistral Vibe permissions are equivalent.

Compares `.claude/settings.json` with `.vibe/config.toml` after normalizing both to plain command
prefixes (shell rules) and path patterns (file-read rules). Exits 1 if they differ.
Run from the project root: `make agent-config-check`.
"""

import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLAUDE = ROOT / ".claude" / "settings.json"
VIBE = ROOT / ".vibe" / "config.toml"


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


def main() -> int:
    claude = json.loads(CLAUDE.read_text())["permissions"]
    vibe = tomllib.loads(VIBE.read_text())["tools"]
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
    sys.exit(main())
