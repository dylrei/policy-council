# A DevRoot's Makefile (LA-DES-0018), copied from policy-council's devroot-template/. It holds
# only the targets for installing and using agents.

FRAMEWORK := repos/framework
RUN := uv run --quiet --project $(FRAMEWORK) python $(FRAMEWORK)/scripts/devroot.py

.PHONY: setup jefferson agent diagnose

## setup (HUMAN ONLY): start the Community Jefferson that sets up this DevRoot, with Claude Code
## or TOOL (claude or vibe)
setup:
	@test -d $(FRAMEWORK) || { echo "setup: no $(FRAMEWORK); run policy-council's make bootstrap-devroot"; exit 1; }
	$(RUN) community $(if $(TOOL),--tool $(TOOL))

## jefferson (HUMAN ONLY): start the Community Jefferson at any time, for what it manages, such as
## adding a repository (ADR-DES-0013), with Claude Code or TOOL (claude or vibe)
jefferson:
	@test -d $(FRAMEWORK) || { echo "jefferson: no $(FRAMEWORK); run policy-council's make bootstrap-devroot"; exit 1; }
	$(RUN) community $(if $(TOOL),--tool $(TOOL))

## agent (HUMAN ONLY): start the Primary Agent, with Claude Code or TOOL (claude or vibe, also
## settable in .env.local)
agent:
	@test -d $(FRAMEWORK) || { echo "agent: no $(FRAMEWORK); run policy-council's make bootstrap-devroot"; exit 1; }
	$(RUN) launch $(if $(TOOL),--tool $(TOOL))

## diagnose: check that this DevRoot works (LA-DES-0021); agents may run it
diagnose:
	@test -d $(FRAMEWORK) || { echo "diagnose: no $(FRAMEWORK); run policy-council's make bootstrap-devroot"; exit 1; }
	@$(RUN) diagnose
