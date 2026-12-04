# Learning agents: requirements

Prefix: LA

Formal requirements for the design project in `design/learning-agents.md`. Identifiers are never
reused; a requirement that's removed or replaced stays here, marked retired.

### LA-REQ-0001
**Status:** Retired. Superseded by LA-REQ-0020.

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
**Status:** Retired. Superseded by LA-REQ-0025.

Every commit a council agent makes, and every pull request description it writes, MUST end with
`Agent-Attribution: <Agent>/<version>; <Model>/<version>`, in place of any attribution its tool
adds. The agent's version MUST come from the agent's own repository, not from policy-council's or
the project's: the highest semantic version tag there, not counting pre-releases, or
`unversioned`. A new session's marker in the transcript MUST record the agent's and the model's
versions.

*Rationale:* which agent and model did the work is part of the record, and an agent is released on
its own schedule, apart from policy-council.
*Supersedes:* PC-REQ-0011

### LA-REQ-0006
**Status:** Active

`policy-council.yaml` MUST NOT contain secrets such as passwords, tokens or private keys. Where a
secret is needed, it MUST name the environment variable that holds it.

*Rationale:* the file may be committed, and the rule shouldn't depend on whether it is.

### LA-REQ-0007
**Status:** Active

Every environment variable that `policy-council.yaml` names MUST be listed in
`.env.local.example`, and `.env.local` MUST NOT be committed.

### LA-REQ-0008
**Status:** Retired. Superseded by LA-REQ-0011.

A DevRoot MUST hold clones of its agent's public repository in `repos/public`, of its private
repository in `repos/private`, and of policy-council in `repos/framework`.

### LA-REQ-0009
**Status:** Retired. Superseded by LA-REQ-0012.

`policy-council.md` MUST name exactly one Primary Agent, and `policy-council.yaml` MUST name the
same one. If they disagree, the one in `policy-council.md` MUST be taken as authoritative.

### LA-REQ-0010
**Status:** Active

Where a council has a `policy-council.yaml`, each access token an agent's GitHub App issues MUST be
limited to one repository, and MUST be issued only for a repository that the file lists for that
agent or as the framework repository, with a `github_app`.

*Rationale:* an app may be installed on many repositories, and a token should reach only the one
being used.

### LA-REQ-0011
**Status:** Active

A configured DevRoot MUST hold clones of the framework in `repos/framework`, of its Primary Agent's
public and private repositories in `repos/primary/public` and `repos/primary/private`, and of each
community agent's public repository in `repos/community/<agent>`.

*Supersedes:* LA-REQ-0008.

### LA-REQ-0012
**Status:** Active

In a configured DevRoot, `policy-council.md` MUST name exactly one Primary Agent, and
`policy-council.yaml` MUST name the same one. If they disagree, the one in `policy-council.md` MUST
be taken as authoritative.

*Rationale:* while a DevRoot is being bootstrapped, no Primary Agent has been chosen yet.

*Supersedes:* LA-REQ-0009.

### LA-REQ-0013
**Status:** Active

The DevRoot bootstrap MUST refuse to run unless it's run from a git working copy whose `origin`
URL contains `policy-council`.

### LA-REQ-0014
**Status:** Retired. Superseded by LA-REQ-0019.

The DevRoot bootstrap MUST refuse a `DEV_ROOT` that holds anything other than `.env`, `.env.local`
and operating-system metadata files such as `.DS_Store`.

### LA-REQ-0015
**Status:** Active

The DevRoot bootstrap MUST read its settings only from the environment and from `.env` and
`.env.local` in `DEV_ROOT`, with the environment taking precedence over `.env.local`, and
`.env.local` over `.env`. It MUST use the defaults given in LA-DES-0016 for any setting not given.

### LA-REQ-0016
**Status:** Active

Configuring a DevRoot MUST NOT be completed without the Primary Agent's public and private
repository URLs, and MUST NOT supply defaults for them.

### LA-REQ-0017
**Status:** Active

`policy-council.yaml` MUST NOT give a `github_app` for any repository of a `COMMUNITY` agent.

### LA-REQ-0018
**Status:** Active

The DevRoot Diagnostic MUST report pass or fail for each of its checks, and MUST NOT push to any
repository or print the value of any variable that `policy-council.yaml` names.

### LA-REQ-0019
**Status:** Active

The DevRoot bootstrap MUST refuse a `DEV_ROOT` that holds anything other than `.env`, `.env.local`,
operating-system metadata files such as `.DS_Store`, and `.idea`.

*Supersedes:* LA-REQ-0014.

### LA-REQ-0020
**Status:** Active

A council agent MUST always be in either Build or Advise mode, and every session MUST start in
Build unless it's started in Advise mode, e.g. with `make advise`. `<advise>` and `<build>`, typed
outside backticks, MUST switch the mode, and each switch MUST be recorded in the transcript with a
UTC timestamp.

*Rationale:* the operator should always know whether the agent is doing the work or advising on it,
and the transcript should show which.

*Supersedes:* LA-REQ-0001.

### LA-REQ-0021
**Status:** Active

In Advise mode, an agent MUST NOT edit files, commit, push, or run commands that change anything,
except to keep its transcript.

### LA-REQ-0022
**Status:** Active

`make advise` MUST start the agent that `AGENT` names in Advise mode or, if none is named, the
council's Primary Agent. Given a question, it MUST answer once without waiting for input.

### LA-REQ-0023
**Status:** Active

A `LOCAL` agent MUST be configured with a `path` and MUST NOT have a public repository; it MAY have
a private repository. `policy-council.yaml` MUST be refused if a `LOCAL` agent's path leads outside
the directory that holds it.

### LA-REQ-0024
**Status:** Active

YesMan's and MopeyMarvin's profiles MUST state their Advise-mode behaviour as described in
LA-DES-0029.

### LA-REQ-0025
**Status:** Active

Every commit a council agent makes, and every pull request description it writes, MUST end with
`Agent-Attribution: <Agent>/<version> (<operator>); <Model>/<version>`, in place of any attribution
its tool adds. `<operator>` MUST be the GitHub account of the person operating the agent, given
when the agent runs in a DevRoot, and MUST be left out, with its parentheses, otherwise. The agent's
version MUST come from the agent's own repository, not from policy-council's or the project's: the
highest semantic version tag there, not counting pre-releases, or `unversioned`. A new session's
marker in the transcript MUST record the agent's and the model's versions.

*Rationale:* which agent and model did the work is part of the record, and so is who operated it,
since an agent's operators may differ, each with their own history; an agent is released on its own
schedule, apart from policy-council.
*Supersedes:* LA-REQ-0005
