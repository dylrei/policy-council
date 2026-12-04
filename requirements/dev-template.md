# Development template: requirements

Prefix: DEV

Formal requirements for the design project in `design/dev-template.md`. Identifiers are never
reused; a requirement that's removed or replaced stays here, marked retired.

### DEV-REQ-0001
**Status:** Active

Agent configuration MUST follow a vendor-neutral standard where one exists, with tool-specific
files limited to thin adapters.

### DEV-REQ-0002
**Status:** Active

Configuration MUST be shared team configuration. Personal settings are out of scope.

### DEV-REQ-0003
**Status:** Active

An existing project MUST be able to adopt the template, and later pull updates repeatedly, with
git doing the merging.

### DEV-REQ-0004
**Status:** Active

Python tooling MUST use `uv`, with dependencies added through `uv add`.

### DEV-REQ-0005
**Status:** Retired. Superseded by PC-REQ-0001.

Agents MUST NOT push, change git remotes or configuration, read credentials, or run the template
merge. People own those steps.

### DEV-REQ-0006
**Status:** Active

Every active requirement MUST be traced by at least one test, whether that test passes, fails, is
skipped or is marked xfail, and the standard check MUST fail when one isn't.

### DEV-REQ-0007
**Status:** Retired. Superseded by DEV-REQ-0028.

The CI gate MUST fail while any requirement test is unimplemented, unless that test is explicitly
marked skip. Local checks MUST still pass.

### DEV-REQ-0008
**Status:** Active

Requirement identifiers MUST NOT be reused. A removed or replaced requirement MUST stay in its
file, marked retired, and the check MUST fail on a gap or repeat in an identifier sequence.

### DEV-REQ-0009
**Status:** Active

Design decision identifiers MUST use the form `{prefix}-DES-{NNNN}` and MUST NOT be reused. A
replaced decision MUST stay in its design file, marked superseded.

### DEV-REQ-0010
**Status:** Active

Use case identifiers MUST use the form `{prefix}-USE-{NNNN}` and MUST NOT be reused. A replaced use
case MUST stay in its design file.

### DEV-REQ-0011
**Status:** Active

Agent permissions MUST be equivalent across the approved tools, and a check MUST fail when they
differ.

### DEV-REQ-0012
**Status:** Active

Agents MUST NOT be able to run human-only Make targets: every target marked human-only MUST be
denied in each approved tool's settings.

### DEV-REQ-0013
**Status:** Active

Agents MUST treat "suggest" as a request to propose without editing; "update", "add", "adopt" or
"create" as a request to make the change; and "I want [X]" as a high-level sketch, answered with
clarifying questions and a proposed plan, with no changes until the plan is adopted.

### DEV-REQ-0014
**Status:** Active

Agents MUST record in a design file only decisions the user has agreed to, and MUST NOT add or
change a requirement without the user's explicit request or agreement.

### DEV-REQ-0015
**Status:** Active

`AGENTS.md` MUST name the approved AI tools, and the repository MUST contain agent configuration for
those tools and no others.

### DEV-REQ-0016
**Status:** Active

`make design-check` MUST NOT treat `design/SHORTHAND.md` as a design file: its having no `Prefix:`
line MUST NOT make the check fail.

### DEV-REQ-0017
**Status:** Active

`TEMPLATE-MANIFEST.md` MUST list each of the template's files once, with a brief purpose, grouped
as included (relating to agents and agent behavior) or excluded (expected to be removed or replaced
downstream). In the template itself, `make design-check` MUST fail when a tracked file isn't listed,
a listed file isn't tracked, or a file is listed more than once.

### DEV-REQ-0018
**Status:** Active

Agents MUST NOT change `TEMPLATE-MANIFEST.md` unless the "For Methodology" design project is
active.

### DEV-REQ-0019
**Status:** Retired. Superseded by DEV-REQ-0027.

`make export-and-push-template-changes` MUST push, to a new branch of the template based on the
template version the project last merged, only the files listed as included in
`TEMPLATE-MANIFEST.md` whose committed contents differ from that version. It MUST NOT export
excluded files, MUST NOT delete template files, and MUST NOT commit or push in a dry run.

### DEV-REQ-0020
**Status:** Active

A wholly superseded decision MUST have every paragraph of its body, other than its pointer and code
blocks, struck through, and `make design-check` MUST fail when one isn't.

### DEV-REQ-0021
**Status:** Active

`make design-check` MUST NOT treat `design/SHORTHAND-LOCAL.md` as a design file, and MUST fail
when a directive, or a design file it names, appears more than once across `SHORTHAND.md` and
`SHORTHAND-LOCAL.md`, or when a named design file doesn't exist.

### DEV-REQ-0022
**Status:** Active

Before committing, `make export-and-push-template-changes` MUST ask the person for the commit's
title, a short description of the change, suggesting the subject of the latest local commit that
touched the exported files. The source repository MUST be named in the message body, not the
title, and the export MUST NOT commit or push when no title is given.

### DEV-REQ-0023
**Status:** Active

Agents MUST write commit subjects and pull request titles that state the purpose or outcome of the
change, not its mechanics or the files it touched.

### DEV-REQ-0024
**Status:** Active

`make export-and-push-template-changes` MUST offer, as numbered title choices, the subjects of the
local commits that touched the exported files since the project first merged the template, latest
first, and MUST accept a typed title instead. Commits from before the project adopted the template
MUST NOT appear in the choices or the message body.

### DEV-REQ-0025
**Status:** Active

`make export-template-changes-preview` MUST show what the export would push, including its title
choices and message body, and MUST NOT commit or push. Agents MAY run it without approval, so they
can draft a title for the person who runs the export.

### DEV-REQ-0026
**Status:** Active

The `Makefile` MUST read a project's own targets from `Makefile.local` when that file exists, and
MUST work unchanged when it doesn't. `TEMPLATE-MANIFEST.md` MUST list `Makefile.local` as excluded.

### DEV-REQ-0027
**Status:** Active

`make export-and-push-template-changes` MUST push, to a new branch of the template based on the
template version the project last merged, only the files listed as included in
`TEMPLATE-MANIFEST.md` whose committed contents differ from that version, and the files listed as
excluded that the project has committed and that version doesn't have. It MUST NOT export other
excluded files, MUST NOT delete template files, and MUST NOT commit or push in a dry run.

*Supersedes:* DEV-REQ-0019.

### DEV-REQ-0028
**Status:** Active

The CI gate MUST fail while any requirement test is unimplemented, unless that test is explicitly
marked skip, on a push to `main` and on a pull request into `main`. On a pull request into any other
branch, it MUST NOT fail for that reason alone. Local checks MUST still pass.

*Rationale:* work in progress on a development branch can record requirements before they're
built, without blocking merges between development branches; `main` still takes only built ones.
*Supersedes:* DEV-REQ-0007.
