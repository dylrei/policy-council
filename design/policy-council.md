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
marker. The transcript shows that a sidebar happened and when, but not what was said.

### PC-DES-0004. Projects begin in Background Mode

Background Mode is how the owner and an agent begin projects, by default. In it, the owner provides
a series of informational and configurational prompts. The agent logs each prompt to the
transcript and acknowledges it, but takes no other action, performs no analysis and makes no
decisions.

## Open questions

- How the inherited methodology changes for consensus-building projects.
- How Background Mode is entered and exited, and whether it applies to the Foundations project.
