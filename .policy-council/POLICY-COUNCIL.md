# Policy council

The founding document of this repository's first policy council. The design decisions behind it
are in `design/policy-council.md` ("For Council").

## Purpose

To manage this repository and make top-level decisions about it, building consensus between the
owner and the AI agents they work with.

## Members

- **The owner**, who convenes the council and has the final say.
- **Jefferson**, the owner's Claude Code agent.

## On the record

Conversations are public by default. Unless the owner asks otherwise, each member agent keeps a
transcript of its conversations with the owner in `minutes/<agent>/`:

- Jefferson: `minutes/jefferson/`

**Sidebars.** When the owner says "sidebar", the agent adds `<sidebar start=ISO_TIMESTAMP>` to the
transcript and stops recording, for a trusted side conversation. When the owner says
"end sidebar", the agent resumes recording and adds `</sidebar end=ISO_TIMESTAMP>`.

## Modes

**Background Mode** is how projects begin, by default. The owner provides a series of
informational and configurational prompts. The agent logs each prompt to the transcript and
acknowledges it, and otherwise takes no action, performs no analysis and makes no decisions.

## Projects

- **Foundations**: establishing this council and how it works.
