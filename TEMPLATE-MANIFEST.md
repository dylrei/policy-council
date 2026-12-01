# Template manifest

Every file in the template, with its purpose, so a project that adopts the template can tell
template files from its own local files. **Included** files relate to agents and agent behavior,
and are kept in projects that adopt the template (some, such as the `Makefile`, are extended
there). **Excluded** files are expected to be removed or replaced downstream.

This file changes only while the "For Methodology" design project is active, in the template or in
a project that adopts it. Work on any other design project leaves it alone.

In the template itself, `make design-check` fails unless every tracked file is listed here exactly
once and every listed file is tracked. Downstream, where projects add their own files, it checks
only that no file is listed twice.

## Included

- `AGENTS.md`: canonical, vendor-neutral agent instructions.
- `CLAUDE.md`: Claude Code adapter; imports `AGENTS.md` and adds Claude Code specifics.
- `.agents/skills/dev-methodology/SKILL.md`: the `dev-methodology` Skill, how agents run design
  and development work.
- `.claude/skills`: symlink to `.agents/skills/`, since Claude Code doesn't read that location.
- `.claude/settings.json`: Claude Code permissions.
- `.vibe/config.toml`: Mistral Vibe adapter: Skills path and tool permissions.
- `Makefile`: the shared command surface for people and agents, including human-only targets.
- `.pre-commit-config.yaml`: pre-commit hooks (Ruff, Markdown line length) run by the gates.
- `.github/workflows/test.yml`: GitHub Actions workflow that runs the CI gate, `make test-gha`.
- `.gitignore`: ignores build output and personal agent settings files.
- `design/SHORTHAND.md`: shorthand directives that select a design project.
- `design/dev-template.md`: design decisions behind the template and its methodology.
- `requirements/dev-template.md`: formal requirements for the template's design project.
- `tests/requirements/test_dev_template.py`: tests traced to those requirements.
- `scripts/agent_config_check.py`: permission-parity check behind `make agent-config-check`.
- `scripts/design_check.py`: prefix, identifier, tracing and manifest checks behind
  `make design-check`.
- `scripts/doctor.py`: read-only setup diagnostics behind `make doctor`.
- `scripts/md_line_length.py`: Markdown line-length pre-commit hook (100 characters).
- `scripts/pull_and_merge_template.sh`: template update behind `make pull-and-merge-template`.
- `scripts/export_and_push_template_changes.sh`: sends a project's changes to template files to a
  new template branch, behind `make export-and-push-template-changes`.
- `TEMPLATE-MANIFEST.md`: this file.

## Excluded

- `README.md`: the template's own README; replaced by the project's.
- `README-TEMPLATE.md`: how to use the template; removed downstream.
- `README-ADOPT.md`: step-by-step adoption walkthrough; removed downstream.
- `FUTURE.md`: the template's deferred decisions; replaced by the project's own.
- `pyproject.toml`: placeholder project metadata and tool settings; replaced or merged into the
  project's.
- `uv.lock`: the template's lock file; regenerated with `uv lock`, never hand-merged.
- `src/template/__init__.py`: placeholder package, renamed or replaced by the project's package.
- `tests/test_working.py`: smoke test that the test toolchain runs.
- `design/SHORTHAND-LOCAL.md`: local shorthand directives that select a local design project.
- `Makefile.local`: example of a project's own Make targets, which the `Makefile` reads when the
  file exists; replaced by the project's.
