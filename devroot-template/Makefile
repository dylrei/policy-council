# A DevRoot's Makefile (LA-DES-0018), copied from policy-council's devroot-template/. It holds
# only the targets for installing and using agents.

FRAMEWORK := repos/framework
RUN := uv run --quiet --project $(FRAMEWORK) python $(FRAMEWORK)/scripts/devroot.py

.PHONY: setup jefferson agent diagnose advise

## setup (HUMAN ONLY): start the Community Jefferson that sets up this DevRoot, with Claude Code
## or TOOL (claude or vibe)
setup:
	@test -d $(FRAMEWORK) || { echo "setup: no $(FRAMEWORK); run policy-council's make bootstrap-devroot"; exit 1; }
	$(RUN) community --task setup $(if $(TOOL),--tool $(TOOL))

## jefferson (HUMAN ONLY): start the Community Jefferson at any time, for what it manages, such as
## adding a repository (ADR-DES-0013), with Claude Code or TOOL (claude or vibe)
jefferson:
	@test -d $(FRAMEWORK) || { echo "jefferson: no $(FRAMEWORK); run policy-council's make bootstrap-devroot"; exit 1; }
	$(RUN) community --task manage $(if $(TOOL),--tool $(TOOL))

## agent (HUMAN ONLY): start the Primary Agent, with Claude Code or TOOL (claude or vibe, also
## settable in .env.local)
agent:
	@test -d $(FRAMEWORK) || { echo "agent: no $(FRAMEWORK); run policy-council's make bootstrap-devroot"; exit 1; }
	$(RUN) launch $(if $(TOOL),--tool $(TOOL))

## diagnose: check that this DevRoot works (LA-DES-0021); agents may run it
diagnose:
	@test -d $(FRAMEWORK) || { echo "diagnose: no $(FRAMEWORK); run policy-council's make bootstrap-devroot"; exit 1; }
	@$(RUN) diagnose

## advise: start an agent in Advise mode (LA-DES-0027): AGENT, or the Primary Agent. With
## QUESTION="...", it answers once and exits, so agents may run it; SESSION=<id> continues a
## conversation from an earlier answer
advise:
	@test -d $(FRAMEWORK) || { echo "advise: no $(FRAMEWORK); run policy-council's make bootstrap-devroot"; exit 1; }
	@$(RUN) advise $(if $(AGENT),--agent "$(AGENT)") $(if $(QUESTION),--question "$(QUESTION)") \
		$(if $(SESSION),--session "$(SESSION)")
