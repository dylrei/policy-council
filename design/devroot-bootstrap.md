# DevRoot Bootstrap

Prefix: ADR

Running the DevRoot bootstrap: setting up a DevRoot for a Primary Agent with a Community Jefferson.

## Scope

Covers setting up a DevRoot for its Primary Agent, and then configuring the Primary Agent's
privileges and guardrails to match the person's preferences, with the `devroot-permissions` skill.
Doesn't cover how a Community Jefferson's own skills are packaged (Jefferson's own design project).

## Requirements

Stated in `requirements/devroot-bootstrap.md`. The decisions below rely on ADR-REQ-0001,
ADR-REQ-0002, ADR-REQ-0003, ADR-REQ-0004, ADR-REQ-0005, ADR-REQ-0006, ADR-REQ-0007, ADR-REQ-0008 and
ADR-REQ-0009.

## Use cases

- **ADR-USE-0001.** A person has just set up a DevRoot, and its Primary Agent's first session
  started without reporting a failure. The Community Jefferson offers to configure the Primary
  Agent's permissions. The person picks a level, decides on a sandbox and on Administration read,
  and the agent writes the DevRoot's settings for both tools, tells the person what to change
  outside the DevRoot, checks both repositories' GitHub settings, offers a `test` workflow if
  there's none, and records the outcome.
- **ADR-USE-0002.** A DevRoot was set up before the offer existed, or the person said "later". When
  the Primary Agent's session starts and `policy-council.yaml` records no outcome, it makes the same
  offer.

## Decisions

### ADR-DES-0001. A `devroot-permissions` skill in the framework configures the Primary Agent

Configuring a Primary Agent's privileges and guardrails is a skill, `devroot-permissions`, in the
framework's `.agents/skills/`, since any Learning Agent may need it, not only Jefferson. It runs
after the bootstrap, not as one of its steps. It writes only inside the DevRoot, and gives the
person exact changes for anything outside it. Basis: ADR-REQ-0002, ADR-REQ-0003, ADR-REQ-0005;
ADR-USE-0001.

Considered and rejected: keeping it among Jefferson's own skills, since it isn't specific to
Jefferson; making it a step of the bootstrap.

### ADR-DES-0002. The Community Jefferson offers it, or else the Primary Agent

The Community Jefferson offers the skill in the bootstrap's last step, once the person confirms the
Primary Agent started cleanly. If no outcome is recorded, the Primary Agent offers it when its
session starts. The outcome, configured or declined, goes under `permissions:` in
`policy-council.yaml`, and stops the offer being repeated. Basis: ADR-REQ-0001, ADR-REQ-0004;
ADR-USE-0001, ADR-USE-0002.

Considered and rejected: only the Primary Agent offering it, which delays it until a second session.

### ADR-DES-0003. Preferences start from three levels

The person picks Cautious (read and edit only), Standard (also common git commands, tests, `make`
targets, pull requests through `scripts/agent-gh` and pushing to `agent/*` branches) or Broad (also
web access and adding packages with `uv`), then adds or removes rules. The always-denied rules apply
at every level. Basis: ADR-REQ-0005.

### ADR-DES-0004. The agent asks about Administration read, and verifies the result

Whether the agent's GitHub App gets "Administration: Read-only" is the person's choice, made with
the trade-offs documented beside the skill. The agent asks what the person intends, then verifies
that the app and both repositories match it, and offers to help build guardrails where they're more
permissive. With the permission it reads the settings itself; without it, the person runs read-only
commands, or checks the web interface, and reports back. Basis: ADR-REQ-0006, ADR-REQ-0008,
ADR-REQ-0009.

Considered and rejected: always granting it, which shows every installed repository's settings to
the agent; never granting it, which leaves every check to the person.

## Open questions

- When the Primary Agent's public repository has no tests, should the framework provide a minimal
  test setup to go with the `test` workflow (ADR-REQ-0007), or should the skill create one for each
  agent?
- Should `.policy-council/GITHUB-SETTINGS.md` mark which recommendations apply only to repositories
  with CI, or only on GitHub plans that offer rulesets for private repositories?
