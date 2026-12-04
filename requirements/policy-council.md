# Policy council: requirements

Prefix: PC

Formal requirements for the design project in `design/policy-council.md`. Identifiers are never
reused; a requirement that's removed or replaced stays here, marked retired.

### PC-REQ-0001
**Status:** Active

Agents MAY commit, and MAY push to `agent/*` working branches of this repository. They MUST NOT
force-push, push to `main`, change git remotes or configuration, read credentials, or run the
template merge.

*Rationale:* the owner keeps the final say through branch protection on `main` and code-owner
approval of merges, so pushing a working branch publishes work without deciding anything.
*Supersedes:* DEV-REQ-0005

### PC-REQ-0002
**Status:** Retired. Superseded by PC-REQ-0012.

Agents MAY open and view pull requests in this repository. They MUST NOT merge pull requests.

*Rationale:* a pull request is how work reaches the owner for review; merging is the owner's
decision.

### PC-REQ-0003
**Status:** Active

Every council agent MUST have the core capabilities, constraints and standing instructions in
`.policy-council/CORE.md`, in addition to its own profile.

*Rationale:* one shared core keeps the agents' common rules from drifting apart.

### PC-REQ-0004
**Status:** Active

Each council agent MUST keep its own transcripts, in `.policy-council/minutes/<agent>/`, separate
from every other agent's.

*Rationale:* each agent's conversations with the owner are its own record.

### PC-REQ-0005
**Status:** Active

An agent MUST NOT read another council agent's transcripts, committed or not, without the owner's
explicit permission.

*Rationale:* agents are intended to work with some isolation from each other's history and
projects.

### PC-REQ-0006
**Status:** Active

The council and its agents MUST be defined without naming a vendor's tool or model:
`.policy-council/CORE.md`, `.policy-council/POLICY-COUNCIL.md` and the agents' profiles MUST NOT
name one. Each approved tool MUST have an adapter in `.policy-council/adapters/`.

*Rationale:* a council agent doesn't depend on one vendor, so it can run in any approved tool.

### PC-REQ-0007
**Status:** Active

Recorded transcript text MUST NOT be changed, unless the owner asks. New entries MAY be added at
the end of a transcript.

*Rationale:* transcripts are the council's history, which is left as it was recorded.

### PC-REQ-0008
**Status:** Active

Each transcript file MUST cover one agent, person, UTC day and design project, and MUST be named
`.policy-council/minutes/<agent>/YYYY-MM-DD-<github-user>--<PREFIX>.md`, where `<PREFIX>` is the
project's prefix. When no project is active, entries MUST go in the transcript of the agent's
default project, if its profile sets one.

*Rationale:* files with the same name describe work on the same project.

### PC-REQ-0009
**Status:** Active

A transcript MUST have one location in the working copy, whether or not it's committed, and MUST be
committed together with the work it documents. Agents MUST commit, push and open pull requests only
when asked.

*Rationale:* the dialog behind a change is reviewed with it, and committing only on request leaves
room for reflection.

### PC-REQ-0010
**Status:** Active

An agent that has its own GitHub identity MUST push and open pull requests through it, and MUST NOT
use the owner's. Agents MUST NOT read a GitHub App's private key or an access token.

*Rationale:* GitHub can then tell an agent from the owner, and enforce what each may do.

### PC-REQ-0011
**Status:** Retired. Superseded by LA-REQ-0005.

Every commit a council agent makes, and every pull request description it writes, MUST end with
`Agent-Attribution: <Agent>/<version>; <Model>/<version>`, in place of any attribution its tool
adds. The agent's version MUST be the highest semantic version tag that the current commit
includes, not counting pre-releases, or `unversioned`. A new session's marker in the transcript MUST
record the agent's and the model's versions.

*Rationale:* which agent and model did the work is part of the record.

### PC-REQ-0012
**Status:** Retired. Superseded by PC-REQ-0013.

Agents MAY open and view pull requests in this repository. They MUST NOT merge pull requests,
except that the repository's Primary Agent MAY merge, through its own GitHub identity, a pull
request it opened whose latest commit a code owner has approved and whose required checks pass. No
agent MAY bypass a rule to merge.

*Rationale:* the owner keeps the final say through the code owner's approval, which GitHub enforces,
while the Primary Agent carries its own work through to `main`.
*Supersedes:* PC-REQ-0002

### PC-REQ-0013
**Status:** Active

Agents MAY open and view pull requests in this repository. They MUST NOT merge pull requests,
except that the repository's Primary Agent MAY merge, through its own GitHub identity, a pull
request it opened, into `main` or an `agent/*` branch, whose latest commit a code owner has approved
and whose required checks pass. Code owners MUST be those named on `main`. No agent MAY bypass a
rule to merge.

*Rationale:* the owner keeps the final say through the code owner's approval, which GitHub enforces
on `main` and the agent checks on development branches, while the Primary Agent carries its own
work through, stacked pull requests included.
*Supersedes:* PC-REQ-0012
