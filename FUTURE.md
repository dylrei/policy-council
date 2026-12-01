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

- **Reflection buffer storage:** entries held back for seven days (PC-DES-0006) exist only in the
  working tree of a temporary cloud container, so they're lost when it's reclaimed, and a later
  session can't see them. Decide where held-back entries live, e.g. the owner's computer, a
  private branch or a separate private repository, and who commits them once they're due.
- **Reflection buffer purpose:** what the owner may do during the seven days, e.g. annotate,
  redact or move a passage into a sidebar, and whether the buffer applies to all council files or
  only to transcripts.
- **Vibe wildcards:** verify that Mistral Vibe matches `git push origin claude/*` in its allowlist
  as a glob; if it matches prefixes only, pushes from Vibe will still prompt.
- **Agent identity on GitHub:** Jefferson's GitHub actions are attributed to `@dylrei`, so
  GitHub's rules can't tell the two apart: anything `@dylrei` may do, Jefferson may do, and
  `@dylrei` can't approve pull requests Jefferson opens. The `protect-main` ruleset requires
  code-owner review, but there's no `CODEOWNERS` file and zero required approvals, so nothing
  enforces it. Real separation needs Jefferson to have its own GitHub identity (e.g. a machine
  user or GitHub App with write access but no bypass), then `.github/CODEOWNERS` naming `@dylrei`.
- **Push guardrails:** the deny rules catch `--force` only before the remote and branch (e.g. not
  `git push origin x --force`). Branch protection on `main` is the real boundary.
- **Template rule for agent pushes:** DEV-REQ-0005 is retired in this project only, and
  `AGENTS.md` and the `dev-methodology` Skill were edited to match. These are template files, so
  later template merges may conflict. Consider making the rule configurable in the template.
- **Sidebar decisions in other files:** a decision or requirement agreed in a sidebar is noted in
  the transcript after a seven-day delay (PC-DES-0008), but recording it in `design/` or
  `requirements/` and committing that would publish it at once. Should those changes wait too?
- **Sidebars:** may the agent use what was said in a sidebar later, on the record? Can a passage
  already recorded be moved into a sidebar afterwards?
- **Sensitive content:** the owner expects it never to be recorded. If it is, the agent asks the
  owner what to do at that time.
- **Acknowledgements:** recorded for now; the owner may drop them later.
- **Going off the record otherwise:** "unless I request otherwise" suggests whole sessions might
  be unrecorded. What does that look like in the transcript?
- **Background Mode:** how it's entered and exited (phrases, or the start of any new project),
  whether a prompt that asks for an action ends it, and whether the Foundations project began in
  it.
- **Foundations project:** is it a design project of its own (`design/foundations.md`), or the
  early phase of `design/policy-council.md`?
- **Council membership:** will other agents (e.g. Mistral Vibe) or other people join? How are
  members added, and do agents have a vote?
- **Consensus-building methodology:** what changes in `dev-methodology` for consensus-building,
  and whether it becomes a separate Skill or a section of the existing one.
- **Agent identity:** "Jefferson" names the Claude Code agent in this repository. Should a new
  session load `.policy-council/Jefferson/JEFFERSON.md` automatically, e.g. from `CLAUDE.md`?
- **Naming consistency:** the profile is in `.policy-council/Jefferson/JEFFERSON.md` (capitalized
  folder), the transcripts in `.policy-council/minutes/jefferson/` (lowercase). Pick one
  convention.
- **Formatting exemption:** `.pre-commit-config.yaml` is a template file; its new exemption for
  `.policy-council/minutes/` would be exported upstream with other template changes. Decide
  whether that's wanted.
- **Design prefix:** `PC` was chosen by the agent; it can still change until requirements use it.
- **`.policy-council/` location:** whether it belongs in `TEMPLATE-MANIFEST.md` or stays local to
  this project.
