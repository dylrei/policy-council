# Using `agentic-template`

*For people using this template. Not agent instructions; agents should follow `AGENTS.md`.*

This repository is a template for Python projects with vendor-neutral agent configuration
(canonical `AGENTS.md` and `.agents/skills/`), plus adapters for Claude Code and Mistral Vibe.

This file and `README-ADOPT.md` describe the template itself. Remove both from each project
created from or merged with the template (`git rm README-TEMPLATE.md README-ADOPT.md`).
`TEMPLATE-MANIFEST.md` lists every template file: which ones to keep, and which to remove or
replace.

## New project
1. On GitHub, use **Use this template** to create the repository, then clone it.
2. Run `make install`, then `make doctor`.
3. Rename the `template` placeholder: the `name` in `pyproject.toml` and the `src/template/`
   package directory. Then run `uv lock` and `make install` again. Fill in the parenthesized
   sections of `AGENTS.md`.
4. `git rm README-TEMPLATE.md README-ADOPT.md` and commit.

## Existing project
Merge the template in with git, reviewing every file it adds. In short: add this repository as a
temporary remote named `template`, then `git merge --no-commit --allow-unrelated-histories
template/main`, review, resolve, `git rm` unwanted files (including this one), and commit.

- **Humans:** you may find `README-ADOPT.md` useful. It walks through the merge step by step, with
  commands.
- **Agents:** follow the `dev-methodology` Skill (`.agents/skills/dev-methodology/SKILL.md`),
  section "Bootstrapping from, and updating with, the project template".

## Design notes
- Claude Code reads `AGENTS.md` natively only when no `CLAUDE.md` exists; the template uses an
  `@AGENTS.md` import in `CLAUDE.md` instead, which works across versions and deployments.
- Claude Code does not discover `.agents/skills/`, hence the `.claude/skills` symlink. Windows
  clones need Developer Mode or `git config core.symlinks true`.
- Permissions aren't portable between tools (Agent Plugins v1 defines none), so they're mirrored by
  hand; `make agent-config-check` verifies they match.
- Open items and deferred decisions are in `FUTURE.md`.
