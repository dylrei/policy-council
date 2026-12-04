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

- **Loading an agent profile in Mistral Vibe:** Vibe documents no command-line option to add to
  its system prompt. Candidates: a project-local prompt in `.vibe/prompts/` selected with
  `system_prompt_id` (which replaces Vibe's default prompt), or a Vibe agent definition selected
  with `--agent`. Verify against Vibe's documentation and on an installed copy.
- **Reading each other's transcripts:** for now an agent needs the owner's explicit permission
  (PC-DES-0023). Revisit how and when agents should read each other's transcripts.
- **Hamilton's role:** its perspective, additional capabilities, default project, and part in
  managing the repository and deciding for the council are still to be decided (PC-DES-0022,
  PC-DES-0027).
- **Transcript guardrail in Mistral Vibe:** `make claude` denies each agent the other agents'
  transcripts; `make vibe` doesn't, as it doesn't load an agent yet.
- **Transcript isolation and loading, by tool:** PC-REQ-0003 and PC-REQ-0005 apply to every tool,
  but their tests cover only the launch target that loads an agent.
- **Vibe wildcards:** verify that Mistral Vibe matches `git push origin agent/*` in its allowlist
  as a glob; if it matches prefixes only, pushes from Vibe will still prompt.
- **Agent identity on GitHub:** Jefferson's app is confirmed with a real push and pull request
  (PC-DES-0034), so the owner can now empty the bypass list on `main` (PC-DES-0033). Give Hamilton
  an identity later. Work out whether a cloud session can use an agent's identity.
- **The Primary Agent merging on its own:** for now it merges only when asked (PC-DES-0042). The aim
  is for it to merge without being asked, once the procedure and guardrails are in place.
- **The Primary Agent's review before merging:** a placeholder for now (PC-DES-0042). Decide what it
  covers when it holds up progress.
- **Push guardrails:** the deny rules match a command's text, so they miss some forms, such as
  renaming to another branch (`git push origin agent/x:other`) or `git -C . push`. A wrapper that
  pushes only the current `agent/*` branch, with every other push denied, would close most of this
  in both tools. Rules on GitHub are the real boundary
  (`.policy-council/GITHUB-SETTINGS.md`).
- **Template rule for agent pushes:** DEV-REQ-0005 is retired in this project only, and
  `AGENTS.md` and the `dev-methodology` Skill were edited to match. These are template files, so
  later template merges may conflict. Consider making the rule configurable in the template.
- **Sidebars:** may the agent use what was said in a sidebar later, on the record? Can a passage
  already recorded be moved into a sidebar afterwards?
- **Sensitive content:** the owner expects it never to be recorded. If it is, the agent asks the
  owner what to do at that time.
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
- **`.policy-council/` location:** whether it belongs in `TEMPLATE-MANIFEST.md` or stays local to
  this project.
- **Verbatim transcripts:** the agent's replies in the transcript differ in wording and detail from
  what it says in the terminal, because it writes the entry separately from the reply. The intent
  is a verbatim record with only noise left out. The owner plans to solve this in another session
  and project (noted 2026-12-02).
- **Design artifacts in the methodology:** PC-DES-0043 keeps design artifacts in
  `design/artifacts/<project>/`. Move the convention into the `dev-methodology` Skill's "Design
  projects" section under "For Methodology", with the hook exclusion and an `AGENTS.md` table row.

## Learning agents ("For Learning Agents")

Questions raised while planning version 0.2.0 in `design/learning-agents.md`.

- **Affiliation and attribution:** how an agent's affiliation (`OWNED`, `COMMUNITY`, `HIRED`,
  `SUPERVISED`) should affect its attribution, e.g. a Community Jefferson's commits and transcripts
  (noted 2026-12-03).
- **Private repository and project clones:** how an agent's private repository is laid out, e.g.
  grouped by project rather than by repository, since a council can cover a directory of several
  repositories; and where a project's clones go within a DevRoot (LA-DES-0010). Settle when the
  work needs them.
- **Tool settings in a DevRoot:** a DevRoot has no `.claude/settings.json` or `.vibe/config.toml`
  of its own, so a session there gets the person's own settings, or the agent's grant file, plus
  each repository's settings when working in it. Setting up a DevRoot (`devroot-template/`, or
  the configuring step) should eventually write DevRoot-level settings, general and for each tool,
  kept equivalent across tools. Tabled until
  work happens in a DevRoot, where the settings can be evaluated and verified (owner, 2026-12-02).
- **Framework files:** what happens to `CORE.md`, the adapters and other framework files once agents
  have their own repositories. Left for a later tranche of work.
- **Claude Code updates:** Claude Code is pinned to 2.1.331 on the owner's computer, with automatic
  updates off (`DISABLE_AUTOUPDATER=1` in `~/.zshrc`), because 2.1.334 shows transcript appends in
  full in the terminal and 2.1.331 doesn't. Decide how to take later updates without losing
  behavior the council relies on, e.g. trying each one before adopting it. As observed on
  2026-12-02, the difference is in how diffs are shown: 2.1.331 shows them briefly in black and
  white, then collapses them; 2.1.334 shows them in bright colors and leaves them open. The pin
  works for now. Research whether later versions let us configure that display.
- **Configuring a DevRoot again drops `permissions:`:** the `devroot-permissions` skill writes a
  `permissions:` block into `policy-council.yaml`, but `scripts/devroot.py configure` rewrites the
  file, keeping only `LOCAL` agents listed by hand. Keep the block too, or keep every key it doesn't
  write (noted 2026-12-04).
- **Migrating history:** moving existing transcripts to where they belong under 0.2.0's rules, with
  the one-off choices that involves. Comes after those rules are agreed.

## DevRoot bootstrap ("For Bootstrap")

Questions raised while designing `design/devroot-bootstrap.md`.

- **Attribution version:** LA-DES-0008 gives each agent its own version, from tags in its own
  repository, but `scripts/agent_attribution.py` still takes the version from the tags of the
  repository being committed to. In a DevRoot, `make agent-version` doesn't exist, and the
  framework's target gives the framework's version (0.1.0), not Jefferson's (0.1.1, from
  `dylrei/jefferson`). The commit-msg hook would therefore reject a correct `Jefferson/0.1.1`
  line in this repository, and accept the framework's version in its place. Find the agent's
  version from its public repository (e.g. `repos/primary/public` in a DevRoot), for both the
  version command and the hook (noted 2026-12-03).
- **The framework's checks inside a DevRoot's sandbox:** run from a DevRoot's framework clone,
  three tests in `tests/test_agent_identity.py` find the DevRoot's `policy-council.yaml` above the
  clone and fail; the export tests in `tests/requirements/test_dev_template.py` fail because
  `mktemp` can't write the system's temporary folder; and `pre-commit` fails because it clears
  git's environment, so git reads the person's `~/.gitconfig`, which the sandbox hides. `make
  check` can't pass there until these are handled (noted 2026-12-04).
- **`git switch -c` in the sandbox:** it can't write `.git/config` to record the new branch's
  upstream, and can fail partway, with the working tree switched but `HEAD` not. Creating it
  without an upstream (`git switch -c <branch> --no-track <start>`) probably avoids that; test it,
  then say so in the Claude Code adapter (noted 2026-12-04).
