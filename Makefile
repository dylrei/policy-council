.PHONY: install test test-debug test-gha check doctor agent-config-check design-check claude vibe \
	pull-and-merge-template export-and-push-template-changes export-template-changes-preview

## install: sync all dependencies with uv and install the pre-commit git hook
install:
	uv sync
	uv run pre-commit install

## test: run pytest against src/ and write coverage results to coverage.xml
test:
	uv run pytest --cov=src --cov-report=xml

## test-debug (HUMAN ONLY): run pytest, drop into pdb on failure, write an HTML coverage report
test-debug:
	uv run pytest --cov=src --cov-report=html --pdb

# Unimplemented requirement tests fail the CI gate, except on a pull request into a branch other than
# main: GitHub Actions sets GITHUB_BASE_REF only for pull requests (DEV-DES-0044).
RUNXFAIL := $(if $(filter-out main,$(GITHUB_BASE_REF)),,--runxfail)

## test-gha: CI gate (GitHub Actions): locked sync, requirement checks, pre-commit hooks, then
## tests with unimplemented requirement tests failing (--runxfail), except on a pull request into
## a branch other than main. Cheapest checks run first.
test-gha:
	uv sync --locked
	$(MAKE) design-check
	uv run pre-commit run --all-files
	uv run pytest $(RUNXFAIL) --cov=src --cov-report=xml

## check: verification gate for agents and humans: requirement checks, pre-commit hooks once
## configured, then tests. Cheapest checks run first.
check: design-check
	@if [ -f .pre-commit-config.yaml ]; then uv run pre-commit run --all-files; \
	else echo "check: no .pre-commit-config.yaml yet; skipping pre-commit"; fi
	$(MAKE) test

## doctor: read-only check of tooling, git/pre-commit setup, and agent configuration
doctor:
	uv run --no-project --python 3.14 python scripts/doctor.py

## agent-config-check: verify Claude Code and Vibe permissions are equivalent (another folder's,
## such as a DevRoot's, with DIR=<folder>)
agent-config-check:
	uv run --no-project --python 3.14 python scripts/agent_config_check.py $(DIR)

## design-check: check design-file prefixes, requirement and decision identifiers and references,
## and that every active requirement is traced by a test
design-check:
	uv run --no-project --python 3.14 python scripts/design_check.py

## claude (HUMAN ONLY): check permission parity, then start Claude Code with edits auto-approved
## (a project can pass more options in CLAUDE_ARGS, e.g. from Makefile.local)
claude: agent-config-check
	@command -v claude >/dev/null || { echo "claude: Claude Code isn't installed"; exit 1; }
	claude --permission-mode acceptEdits $(CLAUDE_ARGS)

## vibe (HUMAN ONLY): check permission parity, then start Mistral Vibe with this folder trusted for
## this run only (so .vibe/config.toml loads) and edits auto-approved (more options: VIBE_ARGS)
vibe: agent-config-check
	@command -v vibe >/dev/null || { echo "vibe: Mistral Vibe isn't installed"; exit 1; }
	vibe --trust --agent accept-edits $(VIBE_ARGS)

TEMPLATE_REMOTE ?= template
TEMPLATE_BRANCH ?= main

## pull-and-merge-template (HUMAN ONLY): fetch the template and merge it without committing
pull-and-merge-template:
	TEMPLATE_REMOTE=$(TEMPLATE_REMOTE) TEMPLATE_BRANCH=$(TEMPLATE_BRANCH) \
		sh scripts/pull_and_merge_template.sh

## export-and-push-template-changes (HUMAN ONLY): push this project's changes to template files
## (TEMPLATE-MANIFEST.md, included) to a new template branch, asking for the commit title.
## BRANCH=<name> names the branch; DRY_RUN=1 previews without committing or pushing
export-and-push-template-changes:
	TEMPLATE_REMOTE=$(TEMPLATE_REMOTE) TEMPLATE_BRANCH=$(TEMPLATE_BRANCH) BRANCH="$(BRANCH)" \
		DRY_RUN="$(DRY_RUN)" sh scripts/export_and_push_template_changes.sh

## export-template-changes-preview: show what export-and-push-template-changes would push (files,
## diff summary, title choices, message body), never committing or pushing. Agents may run it
export-template-changes-preview:
	TEMPLATE_REMOTE=$(TEMPLATE_REMOTE) TEMPLATE_BRANCH=$(TEMPLATE_BRANCH) BRANCH="$(BRANCH)" \
		DRY_RUN=1 sh scripts/export_and_push_template_changes.sh

# A project's own targets go in Makefile.local, which isn't a template file and is optional.
-include Makefile.local
