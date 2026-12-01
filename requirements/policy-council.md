# Policy council: requirements

Prefix: PC

Formal requirements for the design project in `design/policy-council.md`. Identifiers are never
reused; a requirement that's removed or replaced stays here, marked retired.

### PC-REQ-0001
**Status:** Active

Agents MAY commit, and MAY push to `claude/*` working branches of this repository. They MUST NOT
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
