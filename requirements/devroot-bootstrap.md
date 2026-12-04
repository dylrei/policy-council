# DevRoot Bootstrap: requirements

Prefix: ADR

Formal requirements for the design project in `design/devroot-bootstrap.md`. Identifiers are never
reused; a requirement that's removed or replaced stays here, marked retired.

### ADR-REQ-0001
**Status:** Active

Once a DevRoot's bootstrap is verified, the Community Jefferson MUST offer to configure the Primary
Agent's privileges and guardrails. If that wasn't offered and recorded, the Primary Agent MUST offer
it when its session starts.

*Rationale:* the bootstrap leaves the agent with default permissions, which rarely match the
person's preferences and can prompt often or leave gaps.

### ADR-REQ-0002
**Status:** Active

Configuring the Primary Agent's privileges and guardrails MUST cover the DevRoot's project settings,
the agent's grant file, sandboxing, and the person's own user settings. The agent MUST NOT write
outside the DevRoot; for a change outside it, it MUST tell the person exactly what to change.

*Rationale:* each of these can grant or remove permissions, and a grant file can turn off the
person's user settings; files outside the DevRoot are the person's.

### ADR-REQ-0003
**Status:** Active

Configuring the Primary Agent's privileges and guardrails MUST cover both Claude Code and Mistral
Vibe, and keep their permissions equivalent.

*Rationale:* both tools are approved, and the framework expects their permissions to match.

### ADR-REQ-0004
**Status:** Active

The outcome, configured or declined, MUST be recorded under `permissions:` in `policy-council.yaml`.
Once an outcome is recorded, the offer MUST NOT be repeated.

*Rationale:* a later session needs to know whether the person has already decided, so that it
neither asks again nor skips the offer.

### ADR-REQ-0005
**Status:** Active

Whatever the person's preferences, the Primary Agent's settings MUST deny force-pushing, pushing to
`main`, changing git remotes or configuration, reading credentials or secrets, and changing GitHub's
settings.

*Rationale:* these are the rules every agent follows (`AGENTS.md`); preferences widen what's allowed
only inside them.

### ADR-REQ-0006
**Status:** Active

The agent MUST check the Primary Agent's public and private repositories against the
recommendations in `.policy-council/GITHUB-SETTINGS.md` and the person's preferences, and report
each difference.

*Rationale:* tool settings are guardrails that can be worked around; GitHub's rules are the
boundary, so they need to match what the person intends.

### ADR-REQ-0007
**Status:** Active

If the Primary Agent's public repository has no tests configured, the agent MUST offer to add the
framework's `test` workflow.

*Rationale:* GitHub Actions results are a signal of what is and isn't working, and a required
`test` check is one of the recommended settings.

### ADR-REQ-0008
**Status:** Active

The agent MUST ask whether the person intends to grant the agent's GitHub App "Administration:
Read-only", and MUST verify that the app and the repositories are configured as the person intends.
Where either is more permissive than intended, it MUST offer to help build guardrails.

*Rationale:* the permission is a trade-off for the person to make, and a setting that's more
permissive than intended is a gap in the boundary.

### ADR-REQ-0009
**Status:** Active

The `devroot-permissions` skill MUST document the trade-offs of granting and of not granting
"Administration: Read-only".

*Rationale:* the person decides, and needs the costs and benefits of each choice to do so.

### ADR-REQ-0010
**Status:** Active

A DevRoot MUST let the person start the Community Jefferson at any time, not only while it's being
set up. The Primary Agent MUST NOT edit `policy-council.yaml`; when asked for something the
Community Jefferson manages, it MUST ask the person to start the Community Jefferson.

*Rationale:* every DevRoot has the Community Jefferson, which provisions it; its settings decide
which repositories and apps the Primary Agent may use, so the Primary Agent shouldn't change them.

### ADR-REQ-0011
**Status:** Active

The DevRoot Diagnostic MUST check every repository recorded for the Primary Agent, including those
added beside its public and private repositories, and the settings MUST refuse a repository whose
name can't be its folder in `repos/`. A new clone MUST work in the agent's sandbox without relaxing
its protection of existing repositories' hooks.

*Rationale:* repositories are added after setup, and each needs the same checks as the first two.
