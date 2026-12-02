# Learning agents: requirements

Prefix: LA

Formal requirements for the design project in `design/learning-agents.md`. Identifiers are never
reused; a requirement that's removed or replaced stays here, marked retired.

### LA-REQ-0001
**Status:** Active

A council agent MUST always be in either Build or Advise mode, and every session MUST start in
Build. `<advise>` and `<build>`, typed outside backticks, MUST switch the mode, and each switch MUST
be recorded in the transcript with a UTC timestamp.

*Rationale:* the operator should always know whether the agent is doing the work or advising on it,
and the transcript should show which.

### LA-REQ-0002
**Status:** Active

An agent's public repository MUST NOT contain transcripts.

*Rationale:* the public repository is the agent's "source code", which anyone may clone; its
experience stays private.

### LA-REQ-0003
**Status:** Active

Transcripts of an agent's own development MUST be committed only to its private repository.
Transcripts of its project work MUST be committed to the project and to its private or
private-project repository.

*Rationale:* the project keeps the record of its own work, and the agent keeps the experience.

### LA-REQ-0004
**Status:** Active

Settings that scripts read MUST be kept in `policy-council.yaml`, and instructions for agents MUST
be kept in Markdown.

### LA-REQ-0005
**Status:** Active

Every commit a council agent makes, and every pull request description it writes, MUST end with
`Agent-Attribution: <Agent>/<version>; <Model>/<version>`, in place of any attribution its tool
adds. The agent's version MUST come from the agent's own repository, not from policy-council's or
the project's: the highest semantic version tag there, not counting pre-releases, or
`unversioned`. A new session's marker in the transcript MUST record the agent's and the model's
versions.

*Rationale:* which agent and model did the work is part of the record, and an agent is released on
its own schedule, apart from policy-council.
*Supersedes:* PC-REQ-0011
