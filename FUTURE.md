# Future Work

Decisions deliberately deferred. Each should either be picked up or removed once it's settled.

- **Dependency version bounds:** `uv.lock` now exists and pins exact versions, but the dev
  dependencies in `pyproject.toml` still have no version bounds. Running
  `uv add --dev pre-commit pytest pytest-cov` once would add them.
- **`make doctor` environment-sync check:** it checks that `uv.lock` matches `pyproject.toml`, not
  that `.venv` matches `uv.lock`. Add once the right `uv` flag is confirmed for the installed
  version.
- **Vibe defaults:** `[tools.bash] denylist` and `allowlist` replace Vibe's built-in defaults
  (interactive-command denylist, read-only allowlist). Look up the defaults and append them.
- **Vibe `skill_paths`:** confirm the relative path `.agents/skills` resolves from the project root.
- **Windows:** `.claude/skills` is a symlink; Windows clones need Developer Mode or
  `core.symlinks=true`. `make doctor` reports a broken link but doesn't fix it.
- **Keeping agent configuration out of production/runtime contexts:** decide what "runtime"
  means here, then pick the matching control:
  - shipped product: package only `src/` (wheel; `.dockerignore`), excluding `AGENTS.md`,
    `CLAUDE.md`, `.agents/`, `.claude/`, `.vibe/`, `scripts/`;
  - an embedded Claude Agent SDK agent: set `setting_sources=[]` explicitly, pin the SDK version,
    and run outside the repo;
  - automated `claude -p` runs on the repo: `--setting-sources ""`; no equivalent Vibe flag was
    found, so run Vibe outside the repo's config.
  Verify any of these with a canary check (a marker string the runtime must not see).
- **Enforcing the approved-tools policy:** `AGENTS.md` states it, but compliance is voluntary.
  Enforcement would come from outside the repo, e.g. disabling GitHub Copilot features at the
  repository or organization level, and not granting unapproved tools access or credentials.
- **Launch targets (`make claude`, `make vibe`):** verify on the installed versions that
  `vibe --trust` loads `.vibe/config.toml` without persisting trust, that `--agent accept-edits` is
  the right agent name, and that `--permission-mode acceptEdits` overrides a user-level
  `defaultMode`.
- **Template-only files downstream:** removing `README-TEMPLATE.md` and `README-ADOPT.md` from a
  project means every later template change to them causes a modify/delete conflict on update.
  Decide whether to keep them downstream, move them out of the merged tree, or accept the
  conflicts.
- **`make doctor` package check:** check that `src/<project name>/__init__.py` exists, so a
  project renamed without renaming its package gets a clear local message instead of a build error
  in CI.
