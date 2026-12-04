# Development template

Prefix: DEV

A reusable template that gives Python projects the same agent configuration, tooling and workflow,
and lets existing projects adopt it and pull later updates with git.

## Scope

Covers the agent configuration for Claude Code and Mistral Vibe, the `uv`-based Python tooling,
the Make targets, the `dev-methodology` Skill, and how the template is distributed and updated.
Doesn't cover personal (local) settings, plugin packaging and sharing, or keeping agent
configuration out of production and runtime contexts (see `FUTURE.md`).

## Requirements

Stated in `requirements/dev-template.md`. The decisions below rely on DEV-REQ-0001 to
DEV-REQ-0027.

## Use cases

- **DEV-USE-0001.** Start a new project from the template on GitHub.
- **DEV-USE-0002.** Merge the template into an existing project for the first time.
- **DEV-USE-0003.** Pull a later template change into a project that has already adopted it.
- **DEV-USE-0004.** Start an agent session in a project with the project's constraints applied.
- **DEV-USE-0005.** Block a pull request in GitHub Actions while it contains unimplemented
  requirements.
- **DEV-USE-0006.** Continue or create a design project at the start of a session.
- **DEV-USE-0007.** Record an agreed requirement, together with its traced test.
- **DEV-USE-0008.** Check that a project's design files, requirements and tests are consistent.
- **DEV-USE-0009.** See which template files relate to agents and which a project removes or
  replaces.
- **DEV-USE-0010.** Contribute changes made to template files in a target repo back to the
  template.

## Decisions

The layout behind DEV-DES-0001, DEV-DES-0002 and DEV-DES-0004: one canonical source for each kind of
configuration, with a thin adapter for each tool that can't read it directly.

```
AGENTS.md                  canonical instructions
 ├─ CLAUDE.md              Claude Code adapter: "@AGENTS.md" import
 └─ (Vibe reads AGENTS.md itself)
.agents/skills/            canonical Skills
 ├─ .claude/skills         symlink to ../.agents/skills
 └─ .vibe/config.toml      skill_paths
Permissions (no portable standard)
 ├─ .claude/settings.json
 └─ .vibe/config.toml      kept equivalent; checked by make agent-config-check
```

### DEV-DES-0001. `AGENTS.md` is the canonical instructions file

All agent instructions live in `AGENTS.md`. `CLAUDE.md` starts with `@AGENTS.md` and adds only
Claude Code specifics. Claude Code reads `AGENTS.md` itself only when no `CLAUDE.md` exists, so an
import works regardless of version or whether someone adds a `CLAUDE.md` later. Basis: DEV-REQ-0001.

### DEV-DES-0002. Skills live in `.agents/skills/`, with a symlink for Claude Code

Skills use the Agent Skills format in `.agents/skills/<name>/SKILL.md`. Claude Code doesn't read
that location, so `.claude/skills` is a relative symlink to `../.agents/skills`; Vibe is pointed at
it with `skill_paths`. A symlink keeps one copy, so the two tools can't drift apart. Windows clones
need symlink support (see `FUTURE.md`). Basis: DEV-REQ-0001.

### DEV-DES-0003. Only Claude Code and Mistral Vibe are approved

`AGENTS.md` states that only these two tools are approved, and tells any other AI tool not to read
or modify the repository and to stop. Compliance is voluntary; enforcement would come from outside
the repository (see `FUTURE.md`). The repository contains configuration for the approved tools
only, and a traced test checks that against the list in `AGENTS.md`. Basis: DEV-REQ-0015.

### DEV-DES-0004. Permissions are equivalent across tools, and checked

There's no portable permissions format (Agent Plugins 1.0 doesn't define one), so each tool has its
own: `.claude/settings.json` and `.vibe/config.toml`. They're kept equivalent, and
`make agent-config-check` compares the shell deny, shell allow and file-read deny rules.
`make doctor` also runs it. These settings are guardrails, not boundaries: real boundaries live at
the credential, e.g. a read-only key. Basis: DEV-REQ-0001, DEV-REQ-0005, DEV-REQ-0011.

### DEV-DES-0005. `uv` only, and Python 3.14 or later

Dependencies are added with `uv add` (or `uv add --dev`) and commands run with `uv run`; `pip`,
`pip3` and `uvx` are denied to agents. `uv.lock` is committed. Alternatives considered: running
tools ad hoc with `uvx`, rejected in favor of recording them as project dependencies. Basis:
DEV-REQ-0004.

### DEV-DES-0006. Make targets are the shared command surface

People and agents use the same targets: `install`, `test` (coverage written to `coverage.xml`),
`check`, `doctor` and `agent-config-check`. ~~`make check` runs the tests and then the pre-commit
hooks~~ (reordered by DEV-DES-0017), and agents run it before reporting success. Later decisions
added `design-check`, which `make check` also runs (DEV-DES-0014, DEV-DES-0015), and the CI gate
`test-gha` (DEV-DES-0016).

### DEV-DES-0007. Human-only targets are denied to agents

`test-debug` opens an interactive debugger; `claude` and `vibe` start another agent;
`pull-and-merge-template` merges the template into the working tree. `AGENTS.md` tells agents
never to run them, and both tools' settings deny them. The explicit deny matters for Vibe, whose
allowlist matches command prefixes: `make test` would otherwise also allow `make test-debug`.
`test-debug` was first named `test-pdb`, and was renamed. Basis: DEV-REQ-0005, DEV-REQ-0012.

### DEV-DES-0008. Launch targets start both tools in the same posture

`make claude` and `make vibe` check permission parity, then start the tool with file edits
auto-approved and shell commands outside the allowlist needing approval. Claude Code gets
`--permission-mode acceptEdits`, which overrides a user-level default. Vibe gets
`--agent accept-edits` and `--trust`, which trusts the folder for that run only, so its project
configuration loads instead of being silently ignored. Personal settings still load, so personal
deny rules still apply. Alternatives considered: Claude Code's `default` mode, which also asks
before edits, rejected because no documented Vibe agent matches it. Basis: DEV-USE-0004.

### DEV-DES-0009. Distribution through a GitHub template repository and a temporary remote

New projects use GitHub's "Use this template". Existing projects add the template as a remote named
`template` and merge it with a plain git merge: `--allow-unrelated-histories` the first time, an
ordinary merge afterwards. Pull requests that bring in template changes are merged with a merge
commit, never squashed or rebased: a squash drops the template as a parent, so the next update looks
like unrelated history and every file conflicts again. Basis: DEV-REQ-0003, DEV-USE-0002,
DEV-USE-0003.

### DEV-DES-0010. `make pull-and-merge-template` automates updates, but never commits

The target runs `scripts/pull_and_merge_template.sh`. It refuses to run without the remote, with
a merge in progress, with uncommitted changes, on `main` or `master`, or without shared history.
It then fetches, shows what changed since the last template merge, and merges with
`--no-ff --no-commit`. Branching, resolving, committing and pushing stay with people. The script
body is one function, so the shell reads the whole file before the merge can replace it.
Alternatives considered: a long inline Make recipe, rejected for readability; handling the first
merge too, rejected because a project doesn't have the target until after its first merge.
Basis: DEV-REQ-0003, DEV-REQ-0005, DEV-USE-0003.

### DEV-DES-0011. The template's human documentation has its own files

`README-TEMPLATE.md` describes the template and `README-ADOPT.md` walks through adopting and
updating it, so a project's own `README.md` is never overwritten by a merge. Both are removed from
projects that adopt the template. Alternatives considered: replacing the template's `README.md`,
rejected because it would collide with every project's README. Basis: DEV-USE-0002.

### DEV-DES-0012. Personal settings files are ignored

`.claude/settings.local.json` and `CLAUDE.local.md` are git-ignored. `.vibe/` is shared, since Vibe
has no project-local personal settings file. Basis: DEV-REQ-0002.

### DEV-DES-0013. Design files memorialize agreed design decisions

`design/` holds one Markdown file per feature or feature category, named by the user. Each records
the design decisions agreed in sessions, for a human reader who wasn't there. They don't replace
ADRs or add a decision workflow, and they hold only as many ~~requirements and~~ use cases as the
decisions need (requirements part superseded by DEV-DES-0014). At the start of design or development
work, the agent offers to continue an existing design project, create one, or work without one. This
file is kept in projects that adopt the template, as a read-only record of why their inherited
configuration is the way it is. Alternatives considered: removing it downstream like the README
files, rejected because every later change to it would cause a modify/delete conflict on update.
Basis: DEV-USE-0006.

### DEV-DES-0014. Formal requirements live in paired requirements files

Each design file has a prefix code, recorded on a `Prefix:` line below its title (DEV for this
file). Its requirements are stated in `requirements/<same name>.md` and identified as
`{prefix}-REQ-{serial}`, with the serial zero-padded to four digits and starting at 0001.
Identifiers are never reused: a removed or replaced requirement stays in the file, marked retired.
Design files refer to requirements only by identifier, so each requirement has one canonical
statement. This supersedes DEV-DES-0013's statement that design files hold their own requirements;
the earlier `R-n` labels were rewritten to the new identifiers rather than kept, since nothing
outside this file referred to them. Agents add or change requirements only when a person asks or
agrees. `make design-check`, part of `make check`, checks prefixes, identifiers and references.
Basis: DEV-REQ-0003, DEV-REQ-0008, DEV-USE-0007.

### DEV-DES-0015. Every active requirement is traced by a test

Tests for a design file's requirements live in `tests/requirements/test_<name>.py` (here
`test_dev_template.py`), one per requirement, each marked `@pytest.mark.requirement("<ID>")`. The
marker is registered and pytest runs with `--strict-markers`, so a misspelled marker fails instead
of being silently ignored. A test is added with each new requirement. It's implemented when it can
check the behavior or configuration the requirement describes; otherwise it raises
`NotImplementedError` and is marked `xfail(raises=NotImplementedError, strict=True)`, so local
checks still pass and `strict` flags the marker once the test is implemented. `make design-check`
reads the tests statically and fails when an active requirement has no test, or a test traces to a
retired or unknown requirement. Skipped, failing and xfail tests all count as traces: the check is
about coverage of the requirements, not their status. Alternatives considered: letting
`NotImplementedError` fail locally, rejected because no agent could then pass `make check`; and
keeping requirement tests out of `make test`, rejected because they'd never run in the gate. The
test file is kept in projects that adopt the template, since it tests configuration they inherit.
Basis: DEV-REQ-0006, DEV-USE-0007, DEV-USE-0008.

### DEV-DES-0016. `make test-gha` is the CI gate, and fails on unimplemented requirements

The GitHub Action (installed by hand) runs `make test-gha`: a locked `uv sync`, ~~then the tests
with `--runxfail`, then `make design-check` and the pre-commit hooks~~ (reordered by DEV-DES-0017).
`--runxfail` makes the xfail requirement tests run as ordinary tests, so a pull request can't merge
while one is unimplemented, unless that test is deliberately marked `skip`. Because `--runxfail`
applies to every xfail test, `xfail` is reserved for unimplemented requirement tests; other known
failures use `skip`. Alternatives considered: a `tests/conftest.py` hook that treats
`NotImplementedError` as xfail only in requirement tests, rejected as more machinery that depends on
pytest's report internals. Basis: DEV-REQ-0007, DEV-USE-0005, DEV-USE-0008. (Narrowed to `main` by
DEV-DES-0044.)

### DEV-DES-0017. Gates run their cheapest checks first

`make check` and `make test-gha` run `make design-check`, then the pre-commit hooks, then the tests
(`test-gha` starts with its locked sync, which the other steps need). `make` stops at the first
failing command, so a lint error or a broken trace fails in seconds instead of after the test suite,
and locally the tests run on files the hooks have already fixed. This reorders DEV-DES-0006 and
DEV-DES-0016, which ran the tests first. Running each check as its own GitHub Actions step would
report every failure in one run; that's a choice for the workflow, not the Makefile.

### DEV-DES-0018. The template is a packaged `uv` project

`pyproject.toml` has a `[build-system]` using `uv_build`, so `uv sync` builds and installs the
project itself. `uv_build` requires a package named after the project, so the template has a
placeholder package, `src/template/`, which replaced `src/.gitkeep`. Existing `uv` projects are
usually packaged, so a matching structure merges cleanly into them. Renaming the project means
renaming the package directory too, and re-running `uv lock`, since `uv sync --locked` in
`make test-gha` refuses a lock file that names the old project. Alternatives considered:
`[tool.uv] package = false`, rejected because projects adopting the template would inherit a
setting that stops their own package being installed. Basis: DEV-REQ-0003, DEV-REQ-0004.

### DEV-DES-0019. Design decisions use `{prefix}-DES-{NNNN}` identifiers

Decisions are numbered like requirements: the design file's prefix, `DES`, and a one-based serial
zero-padded to four digits, with a separate sequence per design file (DEV-DES-0001 here). They're
referred to by full identifier, in the same file and from others, and never reused: a replaced
decision stays, marked superseded. `make design-check` checks the sequence, the prefix and every
reference, and fails on any remaining old-style `D-n` label. The 18 earlier decisions, labelled with
a bare number, were renumbered to DEV-DES-0001 to DEV-DES-0018, keeping their numbers; this is a
change of format, not of any decision, so the old labels weren't kept or marked superseded. ~~Use
cases keep their `UC-n` labels for now~~ (superseded by DEV-DES-0020). Basis: DEV-REQ-0009,
DEV-USE-0008.

### DEV-DES-0020. Use cases use `{prefix}-USE-{NNNN}` identifiers

Use cases are numbered the same way as decisions: the design file's prefix, `USE`, and a one-based
serial zero-padded to four digits, with a separate sequence per design file (DEV-USE-0001 here),
referred to by full identifier and never reused. Each is a `- **<ID>.** <Description>` list item.
`make design-check` checks their sequence, prefix and references, and fails on any remaining
old-style label. This supersedes DEV-DES-0019's statement that use cases keep their old labels; the
five existing use cases were renumbered, keeping their numbers, as a change of format only.
Basis: DEV-REQ-0010, DEV-USE-0008.

### DEV-DES-0021. The consistency check is named `design-check`

The check behind DEV-DES-0014 to DEV-DES-0016, DEV-DES-0019 and DEV-DES-0020 was first named
`req-check`, when it checked only requirements. It now checks design files, requirements, use cases
and test tracing, so the Make target became `make design-check` and the script
`scripts/design_check.py`. Earlier decisions in this file were updated to the new name, since the
rename changes no decision. Alternatives considered: `trace-check`, which describes the
traceability it checks, and `preflight-check`, rejected because it suggests the broader readiness
checks that `make check` and `make doctor` already cover. Basis: DEV-USE-0008.

### DEV-DES-0022. A fixed vocabulary for instructions

Agents read a few words as fixed instructions, so a person can say exactly how far an agent should
go. "Suggest" means propose without editing. "Update", "add", "adopt" and "create" mean make the
change. "I want [X]" is a high-level sketch of X: the agent asks numbered questions where intent is
unclear and proposes a plan in line with the methodology, and changes nothing until the plan is
adopted. Questions are for understanding, not hints at a correction; corrections are specific and
in the imperative. The vocabulary lives in the `dev-methodology` Skill's interaction rules.
Basis: DEV-REQ-0013, DEV-USE-0006.

### DEV-DES-0023. People decide; agents record and offer

Judgment stays with people, and agents speed up, check and record the work. Design files record
only decisions the user has agreed to. Requirements are added or changed only when the user asks
or agrees; when a conversation seems to change one, the agent offers to update the file. Reviews
give at most three findings, ranked by impact, and park the rest in `FUTURE.md`, so a person
decides what's worth pursuing instead of working through an endless list. Merges, pushes and
remote changes stay with people (DEV-DES-0010, DEV-REQ-0005). This is agent behavior, which the
repository's tests can't check, so its requirements are traced to skipped tests. Basis:
DEV-REQ-0014, DEV-USE-0006, DEV-USE-0007.

### DEV-DES-0024. Markdown conventions

Markdown is wrapped at 100 characters, so files read well in a terminal and diff cleanly. YAML
frontmatter and lines containing a URL are exempt, since neither can be wrapped. A local pre-commit
hook, `markdown-line-length` (`scripts/md_line_length.py`, no dependencies), checks it, so both
`make check` and `make test-gha` enforce it. In specs and requirements, RFC 2119/8174 keywords in
capitals mark binding rules. Alternatives considered: a third-party Markdown linter, rejected as
more than one rule needs.

### DEV-DES-0025. `design-check` also checks test files and requirement keywords

`make design-check` fails if a requirements file has active requirements but no
`tests/requirements/test_<name>.py`, which catches a missing or misnamed test file. Tests elsewhere
may still trace to a requirement (DEV-DES-0015). It also fails on a requirement statement with no
RFC 2119 keyword in capitals, since a statement without MUST, SHOULD or MAY isn't binding. The
Python version wasn't made a requirement: DEV-DES-0005 records the choice, and nothing yet checks
that the version is used consistently. Alternatives considered: requiring every requirement to be
traced from its own test file, rejected because it would undo DEV-DES-0015; and exempting old-style
labels written in backticks from the old-label check, rejected for now in favor of rewording.
Basis: DEV-REQ-0006, DEV-USE-0008.

### DEV-DES-0026. A question never starts new work

A question is answered, then any pending work continues; if nothing is pending, the agent answers
and stops. This extends DEV-DES-0022's rule that questions are for understanding: in practice,
agents read a question about a file or step as a prompt to change it. Basis: DEV-REQ-0013.

### DEV-DES-0027. No design project is active until the user chooses one

Until the user chooses a design project, an agent reads only the summary paragraphs it needs to
list the options, and doesn't review, raise issues in, or propose changes to any design or
requirements file unless asked to change it. Opening, editing or mentioning a file isn't a choice.
This keeps an agent from treating every design file it can see as in scope. Basis: DEV-REQ-0014,
DEV-USE-0006.

### DEV-DES-0028. A requested change includes its formatting

When asked to change a file, an agent applies every formatting rule that covers it, such as the
Markdown line length or `ruff format`, whether or not a design project is active or the file
belongs to one. A request to change a file is direction enough to edit it. This came from a target
project, where an agent skipped formatting a file because it wasn't part of the active design
project.

### DEV-DES-0029. Shorthand directives select design projects

`design/SHORTHAND.md` maps short directives, such as "For Methodology", to design files. Starting a
request with a directive chooses that design project (DEV-DES-0027), and the choice carries over
until a different directive is given. The file isn't a design file: `make design-check` skips it
as one, and instead checks that its directives and the files they name are unique, and that every
named design file exists. ~~Projects that adopt the template add their own directives to it, and
accept that a later template change to the file may conflict.~~ (superseded by DEV-DES-0034)
Basis: DEV-REQ-0016, DEV-USE-0006.

### DEV-DES-0030. Superseded decisions are struck through

A wholly superseded decision keeps its heading, gains a `*Superseded by <ID>.*` line, and has
every other paragraph of its body wrapped in strikethrough markers (`~~...~~`), one pair per
paragraph, since Markdown strikethrough can't cross a blank line; code blocks are left as they
are. A partly superseded decision has only the replaced sentence or clause struck, with the pointer
after it, outside the strike. This lets a reader see at a glance what no longer holds, without
losing the history. `make design-check` enforces the whole-decision form; partial strikes are left
to the author. The four partly superseded decisions (DEV-DES-0006, DEV-DES-0013, DEV-DES-0016 and
DEV-DES-0019) were updated. Requirements and use cases aren't struck through. Basis: DEV-REQ-0009,
DEV-REQ-0020.

### DEV-DES-0031. A manifest lists every template file, and is checked

`TEMPLATE-MANIFEST.md` lists every file in the template with a brief purpose, so a project that
adopts the template can tell template files from its own local files. The files are in two groups.
*Included* files relate to agents and agent behavior, and are kept downstream: the instructions,
adapters and Skills, the agent-facing scripts and checks, the gate configuration (`Makefile`,
pre-commit, the GitHub Actions workflow, `.gitignore`), the template's own design, requirements and
traced tests, and the manifest itself. *Excluded* files are expected to be removed or replaced
downstream: the README files, `FUTURE.md`, `pyproject.toml`, `uv.lock`, the placeholder package and
the smoke test. Files that agents depend on but projects extend, such as the `Makefile`, count as
included. In the template, `make design-check` fails unless the listed files are exactly the files
git tracks, each listed once, so the manifest can't drift. Downstream, where projects add files of
their own, it checks only that no file is listed twice. The template is recognized by
`README-TEMPLATE.md` being tracked, since DEV-DES-0011 removes that file downstream. Agents change
the manifest only while the "For Methodology" design project is active, in the template or in a
project that adopts it; work on any other design project leaves it alone even when it adds or
removes files, so a project's local files never get listed as template files. Alternatives
considered: a third group for files that are included but customized downstream, rejected in favor
of two groups. Basis: DEV-REQ-0017, DEV-REQ-0018, DEV-USE-0002, DEV-USE-0009.

### DEV-DES-0032. `make export-and-push-template-changes` sends template changes upstream

A target repo that improves a template file can send the change back with this target, which runs
`scripts/export_and_push_template_changes.sh`. Template files are the manifest's included files
(DEV-DES-0031), read from the manifest as committed in the target; ~~excluded files are local by
definition and never exported~~ (superseded by DEV-DES-0040). A file is exported when its
committed version differs from the template version the target last merged, its merge-base with
the template's `main`, and the new branch starts from that version. Comparing with the template's
current `main` instead was rejected: it would treat template changes the target hasn't merged yet
as local changes, and the export would quietly undo them. Starting from the merge-base means the
template's pull request shows only the target's changes, and any overlap with later template work
appears there as an ordinary conflict.
Files the target deleted aren't deleted upstream; they're only listed. The script exports committed
contents only, so it refuses to run with uncommitted changes or a merge in progress, and the commit
message can name the exact source commit. That message gives the source repository and commit, the
template base, the files, and the target's commit subjects that touched them since the base. The
branch is named `export/<repo>-<YYYYMMDD>` unless `BRANCH` is set, and the script refuses one that
already exists upstream. `DRY_RUN=1` shows the files, a diff summary and the message without
committing or pushing. The commit is built in a temporary index, so the target's working tree,
index and branches are untouched. The script stops after the push and prints the branch name;
opening a pull request is left to a person. It pushes, so the target is human-only, and both tools'
settings deny it (DEV-DES-0007). Basis: DEV-REQ-0005, DEV-REQ-0012, DEV-REQ-0019, DEV-USE-0010.

### DEV-DES-0033. Resolved open questions are removed

A design file's Open questions list only what's still unresolved. When a question is settled,
its answer is recorded as a decision, whose alternatives include any options the question
listed, and the question is removed. If only part is settled, that part is removed and the rest
restated. Text that refers to a removed question is updated in the same change. The decision,
together with git history, keeps the record of what was asked. Open questions carry no
identifiers, so `make design-check` doesn't check this. Alternatives considered: marking a
settled question resolved and keeping it, pointing to its decision (the earlier practice),
rejected because the list then mixes settled and unsettled questions while the decision already
records the answer. Basis: DEV-USE-0006.

### DEV-DES-0034. A project's own directives live in `SHORTHAND-LOCAL.md`

`design/SHORTHAND.md` holds only the template's directives. A project's own directives go in
`design/SHORTHAND-LOCAL.md`, in the same table format, and agents read the two files as one list.
This replaces DEV-DES-0029's arrangement, in which projects added their directives to
`SHORTHAND.md`: that file is included in the manifest (DEV-DES-0031), so
`make export-and-push-template-changes` (DEV-DES-0032) would carry a project's directives upstream.
The template ships a stub `SHORTHAND-LOCAL.md`, with an empty table and an example in prose, listed
as excluded, so each project replaces it and it's never exported. `make design-check` skips the
file as a design file and checks its table with `SHORTHAND.md`'s: directives, and the design files
they name, are unique across both files, and every named design file exists. Alternatives
considered: a "Local" section inside `SHORTHAND.md`, rejected because the export would still send
it; no file in the template, rejected because a stub documents the extension point and its
format; and the name `SHORTHAND.local.md`, rejected because `.local` suggests a personal,
git-ignored file like `CLAUDE.local.md`, while these directives are shared. Basis: DEV-REQ-0021,
DEV-USE-0006, DEV-USE-0010.

### DEV-DES-0035. The export asks for a commit title that describes the change

The export's commit (DEV-DES-0032) first used "Export template changes from <repo>" as its title,
which says where a change came from but not what it is, so every export looked the same in the
template's history. Before committing, the script now asks for the title, suggesting the subject of
the target's latest commit that touched the exported files; Enter accepts the suggestion, and
anything typed replaces it. The "Export template changes from <repo>." line moves to the top of the
message body, above the source and template base. A dry run doesn't ask: ~~it shows the suggested
title with the body~~ (superseded by DEV-DES-0037). If input ends without a title, nothing is
committed or pushed. ~~The prompt shows the suggestion in brackets rather than as editable text,
since plain `sh` can't pre-fill input.~~ (superseded by DEV-DES-0037) Alternatives considered: a
required `TITLE` setting, which refuses to push without one; and
taking the suggestion automatically, with `TITLE` to override it. Both were rejected in favor of a
prompt, since a person runs the target and should see the title before it's pushed. Basis:
DEV-REQ-0022, DEV-USE-0010.

### DEV-DES-0036. Commit messages state the purpose or outcome

A commit subject or pull request title says what the change is for or what it makes possible, not
how it was made: "Allow agents to use `git rev-parse`", not "Change settings files". The rule is in
the `dev-methodology` Skill, since agents write most commits in projects that use the template.
It matters beyond the project: the export (DEV-DES-0032) offers local commit subjects as its title
choices, so mechanical local subjects become mechanical entries in the template's history. Agent
behavior isn't tested here, so its requirement is traced by a skipped test. Alternatives
considered: a hint printed at the export's prompt, not chosen, because it reaches only the person
exporting, after the subjects are written. Basis: DEV-REQ-0023, DEV-USE-0010.

### DEV-DES-0037. The export offers title choices from the commits since adoption

The export lists the subjects of the local commits behind it as numbered title choices, latest
first and without repeats. A number picks one, Enter picks the first, and anything else typed is
the title; a number with no choice makes the export stop without committing or pushing. A dry run
shows the same list. The latest subject alone, which DEV-DES-0035 suggested, is often a small
follow-up such as "Fix post-merge issues", while an earlier commit describes the change. Both the
choices and the body's list of local changes now start where the project first merged the
template: a commit counts only if it descends from the template's first commit. Before, the list
ran back to the project's own start and could include commits like "Initial commit" that predate
the template. This replaces DEV-DES-0035's bracketed single suggestion. Alternatives considered:
printing a hint about outcome-focused titles at the prompt, and asking for an optional sentence on
the change's purpose for the body, neither chosen. Basis: DEV-REQ-0022, DEV-REQ-0024,
DEV-USE-0010.

### DEV-DES-0038. Agents may preview an export, to draft its title

`make export-template-changes-preview` runs the export as a dry run: it fetches the template and
shows the files, diff summary, title choices and message body, and never commits or pushes. Unlike
the export, it isn't human-only: both tools allow it without approval. Agents can then read what
would be exported, propose a title that states its outcome, and offer it to paste at the export's
prompt, while the push stays with a person (DEV-DES-0032). The recipe sets `DRY_RUN=1` in the
shell command itself, so it can't be cleared from the `make` command line. The `DRY_RUN=1` setting
of the export target still works for people. Alternatives considered: allowing agents to run the
export target with `DRY_RUN=1`, rejected because a permission rule can't tell a dry run from a
push. Basis: DEV-REQ-0005, DEV-REQ-0025, DEV-USE-0010.

### DEV-DES-0039. A project's own Make targets live in `Makefile.local`

The `Makefile` is included in the manifest (DEV-DES-0031), so targets a project added to it would
be carried upstream by `make export-and-push-template-changes` (DEV-DES-0032). Instead, the
`Makefile` ends with `-include Makefile.local`, which reads that file when it exists and is
silently skipped when it doesn't. As with `SHORTHAND-LOCAL.md` (DEV-DES-0034), the template ships
an example `Makefile.local`, with no targets, only comments showing their form, listed as excluded,
so each project replaces it and it's never exported. Alternatives considered: adding local targets
to the `Makefile` and leaving them out of each export, rejected because it relies on the person
exporting to remember every time. Basis: DEV-REQ-0026, DEV-USE-0010.

### DEV-DES-0040. The export sends a new excluded file once, as the template's first version

The export first left excluded files out entirely (DEV-DES-0032), since they're local to each
project. That stopped a project from contributing a new example file such as `Makefile.local`
(DEV-DES-0039): the manifest entry listing it would go upstream without the file, and the
template's design check would then fail on a listed file it doesn't track. The export now also
reads the excluded entries, and sends one only when the project has committed it and the template
version it last merged doesn't have it. Once the template has the file, the project's later
versions are never exported. Only a manifest change can add an excluded entry, and only "For
Methodology" changes the manifest (DEV-DES-0031), so ordinary local files aren't swept in. The
file is sent as committed when the export runs, so a project exports a new example before filling
in its own version. Alternatives considered: adding such files to the template by hand, as was
done for `SHORTHAND-LOCAL.md`, rejected because the manifest entry and the file then arrive
separately. Basis: DEV-REQ-0027, DEV-USE-0010.

### DEV-DES-0041. Proposed commits are copied to the clipboard as a command

People commit by hand, so when an agent proposes a commit message it also copies it to the
clipboard as a complete command to paste at a shell prompt: `git add -A && git commit -F -`
reading the message from a quoted heredoc (`<<'EOF'` ... `EOF`). A message shown only in the
agent's reply was awkward to copy into a terminal, and pasting it into `git commit -m "..."`
lets the shell expand its backticks and `$` signs; the quoted heredoc passes it to git
unchanged, blank lines included. `git add -A` is used only when every change in the working tree
belongs to the commit; otherwise the command names the files. Both tools already allow `pbcopy`
without approval. It's a practice in the `dev-methodology` Skill, alongside DEV-DES-0036. The
clipboard command differs by platform (`pbcopy` is macOS's); the Skill gives `pbcopy` as an
example. Alternatives considered: copying only the message text, not chosen because the person
would still have to wrap it in a command.

### DEV-DES-0042. Commit messages leave out elapsed time

A commit message doesn't mention elapsed time, time used or estimates, even when the commit
updates a plan's progress table. Time tracking belongs to the plan (step 10 of the methodology),
where it's kept current; in a commit message it says nothing about what the change is for, and
DEV-DES-0036 asks the message to state the purpose or outcome. The rule is in the
`dev-methodology` Skill, with the other commit-message rules.

### DEV-DES-0043. Ruff is a development package, run by a local hook

Ruff is one of the project's development packages, pinned in `pyproject.toml` and `uv.lock`, and
every pre-commit hook is a local system hook run with `uv run`: Ruff's, rather than from Ruff's own
hook repository, and the Markdown and attribution hooks, rather than in environments `pre-commit`
builds. Fetching Ruff's repository needs git and the network, which an agent's sandbox in a DevRoot
blocks: `pre-commit` clears git's environment for the fetch, so git reads the person's own
configuration, which the sandbox hides. Building an environment for a hook downloads packages with
pip, which can't verify certificates there. As system hooks, the hooks download nothing, and one
version of Ruff, from the lock file, serves the hooks, CI and anyone running `uv run ruff`. `uv`,
not `pre-commit autoupdate`, updates it.

Considered and rejected: keeping Ruff's hook repository, with the person installing the hooks'
environments outside the sandbox at setup, which has to be repeated whenever the hooks change.

### DEV-DES-0044. Unimplemented requirements block only merges into `main`

`make test-gha` runs pytest with `--runxfail` unless `GITHUB_BASE_REF` names a branch other than
`main`. GitHub Actions sets that variable only for pull requests, to the branch being merged into,
so a push to `main` and a pull request into `main` still fail on an unimplemented requirement test,
while a pull request into a development branch, such as one stacked on another, reports it as an
expected failure. The workflow needs no change for this, but GitHub doesn't rerun a pull request's
checks when its base branch changes, so a check that passed on a development branch would stand
after the pull request is retargeted to `main`. The workflow should therefore also run on a pull
request's `edited` event, which the person adds, since an agent's app can't change workflows
(ADR-DES-0011). Basis: DEV-REQ-0028.

Considered and rejected: a separate workflow or job for `main`, which every project's required
checks would need to name; leaving the gate strict everywhere, which blocks merging stacked pull
requests that record requirements before building them.

## Open questions

- Does Vibe's bash denylist take precedence over its allowlist when both match a command?
  DEV-DES-0007 assumes it does.
- Vibe behavior that's documented but not yet verified on an installed version: `skill_paths`,
  the defaults replaced by the denylist and allowlist, and the `--trust` and `--agent` flags (see
  `FUTURE.md`).
