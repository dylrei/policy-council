# Policy council

The founding document of this repository's first policy council. The design decisions behind it
are in `design/policy-council.md` ("For Council").

## Purpose

To manage this repository and make top-level decisions about it, building consensus between the
owner and the AI agents they work with.

## Members

- **The owner**, who convenes the council and has the final say.
- **Jefferson**, the owner's Claude Code agent. Profile: `Jefferson/JEFFERSON.md`.

## On the record

Conversations are public by default. Unless the owner asks otherwise, each member agent keeps a
transcript of its conversations with the owner in `minutes/<agent>/`:

- Jefferson: `minutes/jefferson/`

**Sidebars.** When the owner says "sidebar", the agent adds `<sidebar start=ISO_TIMESTAMP>` to the
transcript and stops recording, for a trusted side conversation. When the owner says
"end sidebar", the agent resumes recording and adds `</sidebar end=ISO_TIMESTAMP>`.

**Transcripts** are verbatim, one file per day (`YYYY-MM-DD.md`), and record what the owner and
the agent write, including acknowledgements. People are named by their GitHub handle, e.g.
`@dylrei`. Commit, push and merge actions are summarized, with
the commit message quoted. Session starts are marked `<session start=ISO_TIMESTAMP>`; the owner's
`<pause>` and `<resume>` are marked `<pause at=ISO_TIMESTAMP>` and `<resume at=ISO_TIMESTAMP>`.
Sidebar content stays out of the transcript unless the owner asks for it, and a sidebar ends only
when the owner says "end sidebar". If a design decision is agreed or a requirement is added during
a sidebar, the agent notes it in the transcript as it happens, with its time, identifier and title.

**Reflection buffer.** Transcripts are recorded locally, one file per agent, person and day, and
released with `make minutes-release` when someone asks: each file older than `REFLECTION_DELAY`
(48 hours by default, set in `.env`) is committed to `<feature-branch>-minutes` and pushed.

## GitHub

Recommended repository settings, and how to apply them, are in `GITHUB-SETTINGS.md`. How to give
an agent its own GitHub identity is in `Jefferson/GITHUB-IDENTITY.md`.

## Modes

**Background Mode** is how projects begin, by default. The owner provides a series of
informational and configurational prompts. The agent logs each prompt to the transcript and
acknowledges it, and otherwise takes no action, performs no analysis and makes no decisions.

## Projects

- **Foundations**: establishing this council and how it works.
