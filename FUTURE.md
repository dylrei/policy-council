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

## Policy council ("For Council")

Questions raised while founding the council in `design/policy-council.md`.

- **Transcript fidelity:** verbatim, or edited for readability? Today's transcript reflows long
  lines to fit the 100-character Markdown limit, which doesn't change the rendered text. The
  alternative is to exempt `.policy-council/minutes/` from the line-length hook.
- **Transcript scope:** only what the owner and the agent write, or also the agent's tool calls,
  the files it changed and its command output? Today's transcript leaves tool activity out.
- **Transcript files:** one file per session, per day or per project? How are they named?
  Today's is `minutes/jefferson/2026-12-01-01.md`, one file per session, numbered within the day.
- **Timestamps:** per message, or per session? Message times from before recording started can't
  be recovered, so today's transcript has none before its first marker.
- **Committing and publishing:** "public" could mean committed to this repository, pushed, or
  published elsewhere. `AGENTS.md` forbids agents to push. Who pushes the minutes, and when?
- **Sidebars:** may the agent use what was said in a sidebar later, on the record? Does a sidebar
  end with the session if no one says "end sidebar"? Can a sidebar be requested retroactively, to
  remove something already recorded?
- **Going off the record otherwise:** "unless I request otherwise" suggests whole sessions might
  be unrecorded. What does that look like in the transcript?
- **Sensitive content:** what if something secret or personal comes up on the record, e.g. a
  credential pasted by mistake? Who redacts it, and how does the transcript show the redaction?
- **Background Mode:** how it's entered and exited (phrases, or the start of any new project).
  Whether a prompt that asks for an action ends it, and whether the Foundations project began in
  it.
- **Foundations project:** is it a design project of its own (`design/foundations.md`), or the
  early phase of `design/policy-council.md`?
- **Council membership:** will other agents (e.g. Mistral Vibe) or other people join? How are
  members added, and do agents have a vote?
- **Consensus-building methodology:** what changes in `dev-methodology` for consensus-building,
  and whether it becomes a separate Skill or a section of the existing one.
- **Agent identity:** "Jefferson" names the Claude Code agent in this repository. Should the name
  persist across sessions, e.g. through `CLAUDE.md`?
- **Design prefix:** `PC` was chosen by the agent; it can still change until requirements use it.
- **`.policy-council/` location:** whether it belongs in `TEMPLATE-MANIFEST.md` or stays local to
  this project.
