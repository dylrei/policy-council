"""Read the council's settings (PC-DES-0020).

A setting comes from the first of these that has it: the environment, the personal `.env` (ignored
by git), the committed `policy-council.env`, then the caller's default. Only the requested key is
taken from each file.

Run from the project root to print one setting: `uv run python scripts/settings.py KEY [DEFAULT]`.
"""

import os
import sys
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent.parent
FILES = (".env", "policy-council.env")


def get(name: str, default: str | None = None, root: Path = ROOT) -> str | None:
    """The value of setting `name`, or `default` if nothing sets it."""
    value = os.environ.get(name)
    if value:
        return value
    for file_name in FILES:
        path = root / file_name
        if path.is_file():
            value = dotenv_values(path).get(name)
            if value:
                return value
    return default


def main(argv: list[str]) -> int:
    if not 1 <= len(argv) <= 2:
        print("usage: settings.py KEY [DEFAULT]")
        return 2
    value = get(argv[0], argv[1] if len(argv) == 2 else None)
    if value is None:
        return 1
    print(value)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
