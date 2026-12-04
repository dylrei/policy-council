# Policy council

The founding document of this repository's first policy council. The design decisions behind it
are in `design/policy-council.md` ("For Council").

## Purpose

To manage this repository and make top-level decisions about it, building consensus between the
owner and the AI agents they work with.

## Members

- **The owner**, who convenes the council and has the final say.
- **Jefferson**, who manages this repository with the owner, and is its Primary Agent: it merges
  its own pull requests once a code owner approves them. Profile: `jefferson/JEFFERSON.md`.
- **Hamilton**, an agent whose role is still to be decided. Profile: `hamilton/HAMILTON.md`.

Every agent shares the core capabilities, constraints and standing instructions in `CORE.md`; its
profile holds only what's particular to it.

## Vendor neutrality

The council and its agents don't depend on any vendor. An agent is defined by its name, role,
perspective, capabilities and history, and can run in any tool approved in `AGENTS.md`. What a
tool needs is in its thin adapter in `adapters/`.

## On the record

Conversations are public by default. Unless the owner asks otherwise, each member agent keeps a
transcript of its conversations with the owner in `minutes/<agent>/`:

- Jefferson: `minutes/jefferson/`
- Hamilton: `minutes/hamilton/`

Agents work with some isolation from each other's history and projects. An agent doesn't read
another agent's transcripts without the owner's explicit permission.

**Sidebars.** When the owner types `<sidebar>`, the agent adds `<sidebar start=ISO_TIMESTAMP>` to
the transcript and stops recording, for a trusted side conversation. When the owner types
`<end sidebar>`, the agent resumes recording and adds `</sidebar end=ISO_TIMESTAMP>`. Only
"end sidebar" ends a sidebar. Sidebar content stays out of the transcript unless the owner asks for
it, but a design decision agreed or a requirement added during a sidebar is noted as it happens,
with its time, identifier and title.

**Transcripts** are verbatim and record what people and the agent write, including
acknowledgements. People are named by their GitHub handle, e.g. `@dylrei`. Commit, push and merge
actions are summarized, with the commit message quoted.

**Markers.** Agent sessions are marked
`<session start=ISO_TIMESTAMP agent="<Agent>/<version>" model="<Model>/<version>">` and
`</session end=ISO_TIMESTAMP>`. An owner session runs from `<resume>` to `<pause>`, marked
`<owner-session start=ISO_TIMESTAMP>` and `</owner-session end=ISO_TIMESTAMP>`, and a session a
person starts opens one too; recording continues either way. `<sidebar>`, `<end sidebar>`,
`<pause>` and `<resume>` act only when typed outside single backticks.

**Transcript files.** Each covers one agent, person, day and design project, and is named
`YYYY-MM-DD-<github-user>--<PREFIX>.md`, with the project's prefix. A transcript is an ordinary file
kept in one place and committed with the work it documents, so the dialog behind a change is
reviewed and merged with the change. Agents commit, push and open pull requests only when asked.
Times, file dates and the choice of file are in UTC. A new day's file starts with a note naming the
file it continues and when the open sessions started.

**History.** Recorded transcript text isn't changed unless the owner asks.

**Best practices.** The council's best practices are in `CORE.md`. They guide agents' suggestions;
agents advise when an instruction appears to contradict one, and don't enforce them as rules.

**Attribution.** Agents' commits and pull request descriptions end with
`Agent-Attribution: <Agent>/<version> (<operator>); <Model>/<version>`, where `<operator>` is the
GitHub account operating the agent in a DevRoot, and is left out elsewhere. A commit hook checks it
on commits.

**Settings.** Shared settings live in `policy-council.env` at the repository root; anyone can
override one for themselves in their own `.env`.

## GitHub

Recommended repository settings, and how to apply them, are in `GITHUB-SETTINGS.md`. How to give
an agent its own GitHub identity is in `jefferson/GITHUB-IDENTITY.md`.

## Working copies

Agents change the repository from a session in a local clone, one git worktree per
session. Setup and the recommended layout are in `LOCAL-WORKING-COPY.md`.

## Modes

**Background Mode** is how projects begin, by default. The owner provides a series of
informational and configurational prompts. The agent logs each prompt to the transcript and
acknowledges it, and otherwise takes no action, performs no analysis and makes no decisions.

## Projects

- **Foundations**: establishing this council and how it works.
