# Policy council

Prefix: PC

A policy council is the structure through which the repository's owner and their AI agents
manage the repository and make its top-level decisions, adapting the inherited development
methodology to consensus-building.

## Scope

Covers the policy council itself: who takes part, how its conversations are conducted and
recorded, the conversation modes it uses, and how the inherited methodology changes for
consensus-building. Doesn't yet cover anything outside the council's own operation; the open
details are listed in `FUTURE.md`.

## Requirements

None yet. Requirements will be stated in `requirements/policy-council.md` once agreed.

## Use cases

## Decisions

### PC-DES-0001. The council's primary task is managing this repository

The owner and Jefferson, the owner's Claude Code agent, together manage this repository and make
top-level decisions about it. The council's founding document is
`.policy-council/POLICY-COUNCIL.md`.

### PC-DES-0002. Conversations are public and recorded by default

Unless the owner asks otherwise, each agent keeps a transcript of its conversations with the owner
under `.policy-council/minutes/<agent>/`; Jefferson's are in `.policy-council/minutes/jefferson/`.
Recording starts at the beginning of the session in which this was decided. The details of keeping
transcripts are still being settled (see `FUTURE.md`).

### PC-DES-0003. Sidebars are off the record

When the owner says "sidebar", the transcript gets a `<sidebar start=ISO_TIMESTAMP>` marker and
recording stops, so the owner and the agent can have a trusted side conversation. When the owner
says "end sidebar", recording resumes and the transcript gets a `</sidebar end=ISO_TIMESTAMP>`
marker. The transcript shows that a sidebar happened and when, but not what was said; what was
said is added only if the owner specifically asks. A sidebar ends only when the owner says
"end sidebar"; nothing ends it automatically, including the end of a session.

### PC-DES-0004. Projects begin in Background Mode

Background Mode is how the owner and an agent begin projects, by default. In it, the owner provides
a series of informational and configurational prompts. The agent logs each prompt to the
transcript and acknowledges it, but takes no other action, performs no analysis and makes no
decisions.

### PC-DES-0005. Transcripts are verbatim daily records of what was written

Transcripts record what the owner and the agent write, word for word, including the agent's
acknowledgements in Background Mode. They aren't held to the repository's formatting rules, such
as the Markdown line-length limit. They don't record the agent's tool activity, except that each
commit, push or merge the agent makes is summarized, with the commit message quoted in full.
There is one transcript file per day, named `YYYY-MM-DD.md`. Each session start is marked
`<session start=ISO_TIMESTAMP>`. When the owner says `<pause>` or `<resume>`, the transcript
records `<pause at=ISO_TIMESTAMP>` or `<resume at=ISO_TIMESTAMP>`.

Considered and rejected: reflowing lines to fit the line-length limit, which changes the text as
written; recording all tool calls and command output; and one file per session or per project.
Each choice is "for now" and may be revisited.

### PC-DES-0006. Transcript entries wait seven days before they're committed

Starting after the owner's message that set this rule, transcript entries are committed only once
they're seven days old. The buffer gives the owner time to reflect before a conversation becomes
part of the public record. Its exact purpose, and how held-back entries are kept until then, are
still open (see `FUTURE.md`).

### PC-DES-0007. Each agent has a profile in the council

Each member agent has a profile that records its capabilities and the context of its sessions, so
that the owner can reuse it and other agents can work with it. Jefferson's is
`.policy-council/Jefferson/JEFFERSON.MD`.

## Open questions

- How the inherited methodology changes for consensus-building projects.
- How Background Mode is entered and exited, and whether it applies to the Foundations project.
