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

- **Unreleased transcripts in cloud sessions:** still lost when the container is reclaimed; local
  sessions avoid this (PC-DES-0016).
- **Redundant copies of the 2026-12-01 transcript (next tranche):** in `minutes/jefferson/`,
  `2026-12-01.md` and the tracked copy of `2026-12-01-dylrei--optimistic-albattani-licw2g.md` in
  `.pending/` are redundant. The first is exactly the start of the full transcript committed under
  the second's name; the second is identical to it. Decide what to do about both, within
  PC-DES-0025.
- **Loading an agent profile in Mistral Vibe:** Vibe documents no command-line option to add to
  its system prompt. Candidates: a project-local prompt in `.vibe/prompts/` selected with
  `system_prompt_id` (which replaces Vibe's default prompt), or a Vibe agent definition selected
  with `--agent`. Verify against Vibe's documentation and on an installed copy.
- **Reading each other's transcripts:** for now an agent needs the owner's explicit permission
  (PC-DES-0023). Revisit how and when agents should read each other's transcripts.
- **Hamilton's role:** its perspective, additional capabilities, and part in managing the repository
  and deciding for the council are still to be decided (PC-DES-0022).
- **Transcript guardrail in Mistral Vibe:** `make claude` denies each agent the other agents'
  transcripts; `make vibe` doesn't, as it doesn't load an agent yet.
- **More than one pull request in a day (next tranche):** plan how transcripts support it, refine
  PC-DES-0026, and make less of a distinction between released and unreleased transcripts, now that
  sessions have local working copies.
- **Attribution:** commits and pull requests may name the vendor and model, by a tool's default. The
  council is vendor-neutral, but the vendor used may be an important element of the transcript.
  Tabled for now; past history isn't rewritten.
- **Transcript isolation and loading, by tool:** PC-REQ-0003 and PC-REQ-0005 apply to every tool,
  but their tests cover only the launch target that loads an agent.
- **Merging minutes branches:** how a `<feature-branch>-minutes` branch reaches `main`, e.g. its
  own pull request into the feature branch, or into `main` after the feature merges.
- **Vibe wildcards:** verify that Mistral Vibe matches `git push origin agent/*` in its allowlist
  as a glob; if it matches prefixes only, pushes from Vibe will still prompt.
- **Agent identity on GitHub:** adopt the change in `.policy-council/Jefferson/GITHUB-IDENTITY.md`
  soon (PC-DES-0011). Verify how a cloud session can push under a separate identity first.
- **Required `test` check:** `.policy-council/GITHUB-SETTINGS.md` recommends requiring it on `main`
  now; the owner applies it.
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
- **Council membership:** will other agents or other people join? How are
  members added, and do agents have a vote?
- **Consensus-building methodology:** what changes in `dev-methodology` for consensus-building,
  and whether it becomes a separate Skill or a section of the existing one.
- **Agent identity:** should a session that wasn't started with a launch target load an agent's
  core and profile automatically?
- **Naming consistency:** the profile is in `.policy-council/Jefferson/JEFFERSON.md` (capitalized
  folder), the transcripts in `.policy-council/minutes/jefferson/` (lowercase). Pick one
  convention.
- **Formatting exemption:** `.pre-commit-config.yaml` is a template file; its new exemption for
  `.policy-council/minutes/` would be exported upstream with other template changes. Decide
  whether that's wanted.
- **Design prefix:** `PC` was chosen by the agent; it can still change until requirements use it.
- **`.policy-council/` location:** whether it belongs in `TEMPLATE-MANIFEST.md` or stays local to
  this project.
