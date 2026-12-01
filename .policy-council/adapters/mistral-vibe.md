# Adapter: Mistral Vibe

What council agents need to know to run in Mistral Vibe. It holds only facts about the tool; it
doesn't define any agent or council rule (PC-DES-0024).

## Starting an agent

`make vibe AGENT=<name>` checks that the agent's profile exists, then starts Vibe. **It doesn't load
the core or the profile yet:** Vibe has no documented command-line option for adding to its system
prompt. Until it does, tell the session to read `.policy-council/CORE.md` and the agent's profile
first. The candidates for loading them are in `FUTURE.md`.

## Instructions, Skills and permissions

- Vibe reads `AGENTS.md`.
- `.vibe/config.toml` points it at `.agents/skills/` and holds its permissions, which apply when the
  folder is trusted; `make vibe` trusts it for that run.

## Attribution

Vibe's documentation describes no setting for attribution on commits or pull requests. An agent
uses the council's line (PC-DES-0037), and leaves out any line Vibe adds.

## Other agents' transcripts

**There's no denial yet:** only the rule in `CORE.md` applies (PC-DES-0023).
