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
**Status:** Active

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

An agent MUST NOT read another council agent's transcripts, released or not, without the owner's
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
