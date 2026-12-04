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

Stated in `requirements/policy-council.md`. The decisions below rely on PC-REQ-0001,
PC-REQ-0002, PC-REQ-0003, PC-REQ-0004, PC-REQ-0005, PC-REQ-0006, PC-REQ-0007, PC-REQ-0008,
PC-REQ-0009, PC-REQ-0010, PC-REQ-0011, PC-REQ-0012 and PC-REQ-0013.

## Use cases

## Decisions

### PC-DES-0001. The council's primary task is managing this repository

The owner and Jefferson, a council agent, together manage this repository and make top-level
decisions about it. The council's founding document is `.policy-council/POLICY-COUNCIL.md`.

### PC-DES-0002. Conversations are public and recorded by default

Unless the owner asks otherwise, each agent keeps a transcript of its conversations with the owner
under `.policy-council/minutes/<agent>/`; Jefferson's are in `.policy-council/minutes/jefferson/`.
Recording starts at the beginning of the session in which this was decided. The details of keeping
transcripts are still being settled (see `FUTURE.md`).

### PC-DES-0003. Sidebars are off the record

When the owner says "sidebar", the transcript gets a `<sidebar start=ISO_TIMESTAMP>` marker and
recording stops, so the owner and the agent can have a trusted side conversation. When the owner
says "end sidebar", recording resumes and the transcript gets a `</sidebar end=ISO_TIMESTAMP>`
marker. The transcript shows that a sidebar happened and when, but not what was said; what was
said is added only if the owner specifically asks. A sidebar ends only when the owner says
"end sidebar"; nothing ends it automatically, including the end of a session.
Refined by PC-DES-0008 and PC-DES-0014.

### PC-DES-0004. Projects begin in Background Mode

Background Mode is how the owner and an agent begin projects, by default. In it, the owner provides
a series of informational and configurational prompts. The agent logs each prompt to the
transcript and acknowledges it, but takes no other action, performs no analysis and makes no
decisions.

### PC-DES-0005. Transcripts are verbatim daily records of what was written

Transcripts record what the owner and the agent write, word for word, including the agent's
acknowledgements in Background Mode. They aren't held to the repository's formatting rules, such
as the Markdown line-length limit. They don't record the agent's tool activity, except that each
commit, push or merge the agent makes is summarized, with the commit message quoted in full.
~~There is one transcript file per day, named `YYYY-MM-DD.md`.~~ (superseded by PC-DES-0012)
Each session start is marked
`<session start=ISO_TIMESTAMP>`. ~~When the owner says `<pause>` or `<resume>`, the transcript
records `<pause at=ISO_TIMESTAMP>` or `<resume at=ISO_TIMESTAMP>`.~~ (superseded by PC-DES-0015)

Considered and rejected: reflowing lines to fit the line-length limit, which changes the text as
written; recording all tool calls and command output; and one file per session or per project.
Each choice is "for now" and may be revisited. Refined by PC-DES-0010.

### PC-DES-0006. Transcript entries wait seven days before they're committed

*Superseded by PC-DES-0012.*

~~Starting after the owner's message that set this rule, transcript entries are committed only once
they're seven days old. The buffer gives the owner time to reflect before a conversation becomes
part of the public record. Its exact purpose, and how held-back entries are kept until then, are
still open (see `FUTURE.md`).~~

### PC-DES-0007. Each agent has a profile in the council

Each member agent has a profile that records its capabilities and the context of its sessions, so
that the owner can reuse it and other agents can work with it. Jefferson's is
`.policy-council/jefferson/JEFFERSON.md`.

### PC-DES-0008. Decisions and requirements made in a sidebar are noted in the transcript

If a design decision is agreed or a requirement is added during a sidebar, the agent notes the
event in the transcript when it happens, between the sidebar's markers, even though the rest of
the sidebar stays off the record. Each note gives the time and the decision's or requirement's
identifier and title, e.g.
`<sidebar-event at=ISO_TIMESTAMP>Decision PC-DES-0009 agreed: Title</sidebar-event>`.
~~Notes are subject to the same seven-day delay as other transcript entries (PC-DES-0006).~~
(superseded by PC-DES-0012) This
keeps the public record complete about what was decided, and when, without opening the trusted
conversation behind it. It refines PC-DES-0003.

### PC-DES-0009. Agents commit, push working branches and open pull requests; the owner merges

Agents may commit, push to `agent/*` working branches and open pull requests~~, without asking each
time~~ (superseded by PC-DES-0028). They may not force-push, push to `main`~~ or merge~~ (superseded
by PC-DES-0042). The repository disallows pushes to `main` and requires code-owner approval to merge
into it, so the owner remains the final gatekeeper while the agents keep their work published. The
permission applies equally to every approved tool, so their settings stay equivalent. It replaces
the template's rule that agents never push (DEV-REQ-0005), which kept work stranded in temporary
cloud containers.

Considered and rejected: granting the permission to Jefferson alone, which would make the tools'
settings differ; allowing pushes to `main`, which the repository forbids and which would
bypass the owner's review; and changing the template so every project can configure this, which is
deferred along with other methodology changes. Basis: PC-REQ-0001, PC-REQ-0002.

### PC-DES-0010. Transcripts name people by their GitHub handle

In transcripts, each human party is named by their GitHub handle, e.g. `@dylrei`, not by a role
such as "Owner". A handle identifies the person unambiguously, matches how they appear in commits
and pull requests, and still works as more people join the council. The change was applied
retroactively to the transcripts already recorded, except inside quoted commit messages, which stay
as they were committed. It refines PC-DES-0005.

### PC-DES-0011. Guardrails for now; a separate GitHub identity for agents soon

On GitHub, Jefferson acts as `@dylrei`, so GitHub's rules can't stop it from doing anything the
owner can, such as merging into `main`. For now the council relies on the agents' own guardrails:
their tool settings deny merging, and `AGENTS.md` and PC-REQ-0002 forbid it. In the near future
Jefferson gets its own GitHub identity, and `main` then requires the owner's approval for every
merge. `.policy-council/GITHUB-SETTINGS.md` records the recommended settings for both stages, and
`.policy-council/jefferson/GITHUB-IDENTITY.md` describes the change.

~~Considered and rejected for now: requiring the owner's approval on `main` straight away, which
would block every pull request Jefferson opens, since GitHub sees the owner as its author; and
letting the owner bypass the rules, which Jefferson would inherit.~~ (superseded by PC-DES-0033)
Basis: PC-REQ-0002.

### PC-DES-0012. Transcripts are released per file, after a configurable reflection delay

*Superseded by PC-DES-0028.*

~~Each transcript file covers one agent, one person and one day, and is named
`.policy-council/minutes/<agent>/YYYY-MM-DD-<github-user>.md`, e.g.
`minutes/jefferson/2026-12-01-dylrei.md`, so that people working with the same agent don't edit
the same file and cause merge conflicts. (superseded by PC-DES-0018)
The agent updates transcript files locally as events
happen. A file that has changed is committed once it's older than the reflection delay,
`REFLECTION_DELAY`, which is read from the repository's `.env` file and defaults to 48 hours
(superseded by PC-DES-0020).
Release works on whole files: entries carry no timestamps of their own. Commits that release
transcripts contain only transcript files; work product is committed by a separate process.~~

~~The delay keeps time for reflection before a conversation becomes part of the public record, and
making it configurable lets the owner change it without a new decision. Releasing whole files is
simpler than tracking the age of each entry.~~

~~Considered and rejected: one file per day shared by everyone, which invites merge conflicts once
several people take part; releasing entry by entry, which needs every entry timestamped and
commits of partial files; and a fixed seven-day delay (PC-DES-0006). It replaces PC-DES-0006 and
refines PC-DES-0005 and PC-DES-0008. Refined by PC-DES-0026.~~

### PC-DES-0013. Transcripts are released by a script, on request, to a minutes branch

*Superseded by PC-DES-0028.*

~~`make minutes-release` (`scripts/minutes_release.py`) releases transcripts under PC-DES-0012. The
agent records transcripts in `.policy-council/minutes/<agent>/.pending/`, which git ignores, so an
unreleased transcript exists only on the machine that recorded it; for now that's the owner's
computer, and a transcript recorded in a temporary cloud session may be lost. The script commits
each due file that has changed to a minutes branch that branches from the current feature branch,
named `<feature-branch>-minutes`, and pushes it. A transcript belongs with the work it records: if
that work never merges into `main`, its transcript isn't needed. Releases run only when a person
asks for one, and release commits aren't summarized in the transcript, since the repository keeps
the record of them. Refined by PC-DES-0026. Until the council has a methodology for work product,
agents commit work product only when asked.~~

~~Considered and rejected: committing transcripts to whichever branch is current, which mixes them
with work product; one shared minutes branch, which keeps transcripts of work that's abandoned;
keeping unreleased transcripts somewhere that lasts, deferred for now; and releasing automatically
at the start and end of each session. Basis: PC-DES-0012.~~

### PC-DES-0014. Control markers act only when typed outside backticks

`<sidebar>`, `<end sidebar>`, `<pause>` and `<resume>` act only when a person types them as plain
text. Typed inside single backticks, e.g. `` `<pause>` ``, they're part of a conversation about how
the markers work, and the agent takes no action. The transcript records the person's words as
typed either way. This lets the council discuss its own controls without triggering them. Only
single backticks count for now; code blocks and quoted lines aren't treated specially. It refines
PC-DES-0003 and PC-DES-0015.

### PC-DES-0015. Owner sessions are marked, and don't affect recording

An owner session is a stretch of time in which a person is working with the agent, as distinct
from the agent's own session. `<resume>` starts an owner session, recorded as
`<owner-session start=ISO_TIMESTAMP>`, and `<pause>` ends it, recorded as
`</owner-session end=ISO_TIMESTAMP>`. A new agent session started by a person also starts an owner
session; one started by another agent doesn't. The end of every agent session is recorded as
`</session end=ISO_TIMESTAMP>`, whether or not an owner session is open. Recording continues
throughout: everything that would normally go into the transcript still does, whatever the owner
session's status. For now the markers only record events; time tracking may come later.

Considered and rejected: keeping the separate `<pause at=…>` and `<resume at=…>` markers, in favor
of a start and end pair like the sidebar markers; and having a pause stop recording, which is what
a sidebar is for. It replaces the pause and resume markers of PC-DES-0005.

### PC-DES-0016. Agents change the repository from a local clone, by preference

The recommended way for an agent to change this repository is a session started inside a clone on
the owner's computer. Its uncommitted work ~~and unreleased transcripts~~ (superseded by
PC-DES-0028) then stay on that computer, where they last and the owner can see them. Cloud sessions
keep working as before, with no added restrictions; their uncommitted work ~~and unreleased
transcripts~~ may still be lost when the container is reclaimed ~~(PC-DES-0013)~~ (superseded by
PC-DES-0028). `.policy-council/LOCAL-WORKING-COPY.md` describes the setup.

Considered and rejected: requiring every change to be made locally, and limiting cloud sessions to
reading and planning; and attaching cloud sessions to a folder shared from the owner's computer,
which keeps the files local but isn't how the owner works.

### PC-DES-0017. Each local session works in its own git worktree

Each agent session on the owner's computer gets its own git worktree of the local clone, on its own
`agent/<topic>` branch, e.g. `~/code/policy-council-worktrees/<topic>`. Sessions are independent:
each has its own uncommitted work ~~and its own unreleased transcripts in its worktree's `.pending/`
folders~~ (superseded by PC-DES-0028). Separate worktrees stop sessions running at the same time
from overwriting each other's work. ~~Removing a worktree deletes its unreleased transcripts, so
they're released or copied first.~~ (superseded by PC-DES-0028)

Considered and rejected: one working copy that sessions take turns in; and one `.pending/` folder
shared by every worktree of the clone.

### PC-DES-0018. Transcript file names include a session name

*Superseded by PC-DES-0027.*

~~Each transcript file covers one agent, one person, one day and one session, and is named
`.policy-council/minutes/<agent>/YYYY-MM-DD-<github-user>--<session>.md`, e.g.
`minutes/jefferson/2026-12-01-dylrei--local-working-copy.md`. The session name is the session's
branch without its `agent/` prefix, which for a local session is also its worktree's name. Since
sessions are independent (PC-DES-0017), two sessions on the same day would otherwise write files
with the same name on different minutes branches, and conflict when both merge. The double hyphen
separates the handle from the session name unambiguously, because GitHub handles never contain
one. `make minutes-release` releases only files named this way.~~

~~Considered and rejected: one file per agent, person and day (PC-DES-0012), which conflicts across
parallel sessions; and the agent's internal session identifier, which means nothing to a reader. It
replaces the file naming of PC-DES-0012.~~

### PC-DES-0019. Launch targets start as a named council agent

Each approved tool has a launch target, `make <tool>`. `make <tool> AGENT=<name>` starts the tool as
the council agent `<name>`, whose profile is `.policy-council/<name>/<name>.md`, matched without
regard to case (e.g. `jefferson` finds `.policy-council/jefferson/JEFFERSON.md`). Without `AGENT`,
the default agent is Jefferson. If there's no profile for the name, the target stops with an error.
The tool starts with the profile in its instructions and waits for input. Each tool's adapter says
how it does this, or that it can't yet. The council-specific logic lives in `Makefile.local`; the
template's `Makefile` only passes on extra options.

Considered and rejected: `make <tool> <name>`, which Make would read as a second target; and
passing the profile as an opening message, which the agent would answer straight away instead of
waiting. ~~Where the default agent is configured is still open.~~ (superseded by PC-DES-0020)

### PC-DES-0020. Repository-wide settings live in `policy-council.env`

The council's settings that everyone shares, such as the default agent (`AGENT=jefferson`) ~~and the
default reflection delay (`REFLECTION_DELAY=48h`)~~ (superseded by PC-DES-0028), live in
`policy-council.env` at the repository root. It's committed, holds no secrets, and has one plain
`KEY=value` per line. A setting comes from the first of: the command line or the environment, the
same key in the person's own `.env` (ignored by git), `policy-council.env`, then the built-in
default. `Makefile.local` reads it with its `setting` function ~~and the scripts with
`scripts/settings.py`; each reads only the keys it needs~~ (superseded by PC-DES-0028). The
repository had no committed place for shared settings: `.env` is personal and may hold secrets, so
it can't carry a shared default.

Considered and rejected: a `[tool.policy-council]` table in `pyproject.toml`, which is where
Python tools keep settings but which Make can't read without running Python, and which is a
template file; and keeping defaults in `Makefile.local`, which scripts can't read. It replaces
where PC-DES-0012 and PC-DES-0019 said their settings come from.

### PC-DES-0021. Council agents share one core profile

Every council agent shares the core capabilities, constraints and standing instructions in
`.policy-council/CORE.md`. An agent's own profile holds only what's particular to it: identity,
perspective and additional capabilities. A tool's launch target gives the tool the core, followed by
the profile. The shared rules were moved out of Jefferson's profile, where a second agent could have
had them only as a copy that would drift from the first.
It refines PC-DES-0007 and PC-DES-0019. Basis: PC-REQ-0003.

### PC-DES-0022. Hamilton joins the council

Hamilton is the second council agent, and the first of several meant to bring different
perspectives and capabilities to the owner's work. Its profile is
`.policy-council/hamilton/HAMILTON.md` and its transcripts are in
`.policy-council/minutes/hamilton/`. Its role, perspective and additional capabilities are left
open; until they're decided it has the core capabilities only. Basis: PC-REQ-0003,
PC-REQ-0004.

### PC-DES-0023. Agents read each other's transcripts only with the owner's permission

An agent doesn't read another agent's transcripts, committed or not, without the owner's explicit
permission. Agents are intended to work with some isolation from each other's history and projects.
For now this is enforced with guardrails: `CORE.md` states the rule, and where a tool supports it,
its launch target starts each agent with the other agents' transcript folders denied. A denial
doesn't cover every way a command or script could reach a file, such as git history, so the rule in
`CORE.md` is what covers the rest. Each tool's adapter says what it can deny.
How and when agents should read each other's transcripts will be revisited (see `FUTURE.md`). Basis:
PC-REQ-0005.

Considered and rejected: letting agents read each other's released transcripts, which are already
public, but not unreleased ones.

### PC-DES-0024. The council and its agents are vendor-neutral

A council agent is defined by its name, role, perspective, capabilities and history, not by the tool
or model it runs in, so any council agent can run in any approved tool. The council's documents
describe agents and processes without assuming a vendor. What a tool needs is kept in thin adapters,
which hold only tool-specific facts and never define an agent or a council rule:
`.policy-council/adapters/<tool>.md`, the launch targets, and the tools' own settings. Where a tool
can't yet support something, its adapter says so. Which tools are approved is a separate matter,
decided in `AGENTS.md`.

Working branches are named `agent/<topic>`, in place of a prefix that named a vendor. Earlier
decisions were corrected in place, once, when this was agreed, since nothing depended on them yet;
superseding applies again from here. Basis: PC-REQ-0001, PC-REQ-0006.

Considered and rejected: also allowing the vendor's own branch prefix, as an adapter exception for
cloud sessions.

### PC-DES-0025. Transcripts aren't changed once written

Recorded transcript text is left as it is, committed or not, even when names, rules or decisions
change later. New entries are added at the end. A file may be renamed, moved or committed without
changing its text. The only exception is the owner asking for a change, e.g. for sensitive content.
Transcripts are the council's history. Basis: PC-REQ-0007.

### PC-DES-0026. Pull requests carry their session's transcripts

*Superseded by PC-DES-0028.*

~~When an agent creates a pull request, all of the session's buffered transcripts are committed to
the pull request's branch, whatever their age, so that the reasoning and dialog that document and
explain the change are reviewed and merged in sync with the work itself. The agent adds what's been
recorded since when it later adds commits to the pull request. Transcripts that don't accompany a
pull request are still released as before. This refines PC-DES-0012 and PC-DES-0013, whose delay,
minutes branch and release on request don't apply to these transcripts. It will be refined along
with support for more than one pull request in a day (see `FUTURE.md`).~~

### PC-DES-0027. Each project has its own transcript files

An agent keeps separate transcripts for separate design projects. Each file covers one agent,
person, day and project, and is named
`.policy-council/minutes/<agent>/YYYY-MM-DD-<github-user>--<PREFIX>.md`, e.g.
`minutes/jefferson/2026-12-01-dylrei--PC.md`, where the prefix is the project's code. Entries go in
the active project's file. When no project is active they go in the file of the agent's default
project, which its profile sets; Jefferson's is `PC`. Files with the same name therefore describe
work on the same project. Existing transcripts were renamed to match, which put the two sessions of
2026-12-01 in one file, in order and with their text unchanged.

Considered and rejected: keeping the session name in the file name (PC-DES-0018). It comes from the
branch, and open pull requests need different branches, so they'd never share a transcript. The
cost is that sessions working on the same project on the same day share a file (see PC-DES-0030). It
replaces PC-DES-0018. Basis: PC-REQ-0008.

### PC-DES-0028. Transcripts are kept in place and committed with the work they describe

A transcript is an ordinary file in the working copy. It has one location, whether or not it's
committed, and the agent adds to it as events happen. It's committed together with the work it
documents, so both are reviewed and merged in sync. Agents commit, push and open pull requests only
when asked; that gives enough opportunity for reflection without a separate mechanism. Entries made
after a commit go in the next one.

Considered and rejected: the reflection delay, with transcripts buffered in a separate folder and
released by a script to a minutes branch (PC-DES-0012, PC-DES-0013), which kept copies of a file in
different places depending on whether it was committed. It replaces PC-DES-0012, PC-DES-0013 and
PC-DES-0026, and refines PC-DES-0009. Basis: PC-REQ-0009.

### PC-DES-0029. The council's best practices guide suggestions, and aren't rules

The council states its own best practices in `CORE.md`, apart from its rules. Agents observe them
when making suggestions, unless specifically asked to suspend them. If an instruction appears to
contradict one, the agent advises the owner, then does as the owner decides; it never enforces one
as a rule. This applies only to the best practices the council has stated. How agents treat
generally accepted practice is unchanged.

Considered and rejected: covering generally accepted practice as well.

### PC-DES-0030. Best practice: stack pull requests that edit the same transcript

When several open pull requests edit the same transcript file, they should be stacked, each
branching from the one before, so that they don't conflict. They're expected to be work on the same
project (PC-DES-0027). This is a best practice (PC-DES-0029), not a rule. Stacking works cleanly
with merge commits, so `.policy-council/GITHUB-SETTINGS.md` recommends allowing only those.

### PC-DES-0031. Council folders named for agents are lowercase

A folder named for an agent is in lowercase, for profiles as for transcripts, e.g.
`.policy-council/jefferson/JEFFERSON.md` and `.policy-council/minutes/jefferson/`. Profile folders
were capitalized and transcript folders weren't, so one convention replaces two. Lookup by name
still ignores case (PC-DES-0019). Paths in earlier decisions were updated in place.

### PC-DES-0032. Sessions don't become a council agent automatically

A session is a council agent only when it's launched as one or the owner says so. Other sessions
don't load an agent's core and profile. With several agents, loading one automatically would have
to guess which, and it would make ordinary sessions council sessions.

Considered and rejected: loading an agent automatically in a session that wasn't started with a
launch target.

### PC-DES-0033. The owner's bypass and one required approval stay until Jefferson has its identity

GitHub requires one approval to merge into `main` and lets repository admins bypass its rules, which
is how the owner merges pull requests that GitHub sees as their own. Agents acting as `@dylrei`
inherit the bypass, so only their guardrails stop them from using it. The owner accepts this for a
short time: giving Jefferson its own identity is in the next tranche of work, and the bypass ends
with it. It replaces what PC-DES-0011 rejected.

Considered and rejected: removing the bypass and requiring no approvals until then.

### PC-DES-0034. Each agent acts on GitHub through its own GitHub App

An agent's GitHub identity is a GitHub App owned by the owner and installed only on this repository.
It may write contents and pull requests. It has no administration or workflow permission, so it
can't change the repository's rules or CI. Jefferson is first; Hamilton's comes later. This carries
out PC-DES-0011. On the owner's computer an agent still runs as the owner's system user, so
guardrails keep it from the owner's own login; that's enough for now.

Considered and rejected: a machine user with a fine-grained token, which GitHub doesn't support for
contributing to a repository where the user is only a collaborator; and a machine user with a
classic token, which is long-lived, and which GitHub's terms limit to one free account, so agents
would share it. Basis: PC-REQ-0010.

### PC-DES-0035. The launch targets give an agent its identity

A tool's launch target sets the agent's GitHub credentials and commit author for that session only,
through the environment, so the owner's own `gh` and `git` settings are untouched and any tool can
use it. Tokens are short-lived and made by a script. The app's private key stays outside the
repository, and agents may not read it. An agent without an identity is unaffected. Basis:
PC-REQ-0010.

### PC-DES-0036. Pushing is denied by default, and the owner grants it to an agent

A person's own tool settings may deny pushing everywhere. The owner grants it to one agent with a
personal settings file for that agent, outside the repository, which the agent may not read. When
the file exists and the agent has its own GitHub identity, the tool's launch target uses the file in
place of the person's own settings, and the project's settings then allow the agent to push
`agent/*`. Nothing changes for other agents or other sessions. How a tool does this is in its
adapter. The project's push rules were tightened to match, since they no longer have the person's
own denial behind them. It refines PC-DES-0035. Basis: PC-REQ-0001, PC-REQ-0010.

Considered and rejected: replacing the personal denial with a hook that lets one agent push, which
means removing the denial and which lets a command through if the hook fails; and a separate
configuration folder for the agent, which is heavier.

### PC-DES-0037. Agents' commits carry an attribution line

Every commit an agent makes ends with one git trailer naming the agent and its version, and the
model and its version: `Agent-Attribution: <Agent>/<version>; <Model>/<version>`, e.g.
`Agent-Attribution: Jefferson/unversioned; Claude Opus/5.5`. It replaces any attribution a tool adds
by default. Pull request descriptions end with the same line, in place of the tool's. A new
session's marker records the same two versions. A council agent doesn't depend on a vendor or model
(PC-DES-0024), but which model did the work is part of the record. Attribution describes a commit,
and never defines an agent: profiles and the core still name no model.

A commit hook refuses an agent's commit if the line is missing or malformed, names a different
agent, or gives the wrong version. It can check that a model is named, but not that it's the right
one, since each session reports its own. People's commits are unaffected. Existing commits,
descriptions and markers aren't changed. It refines PC-DES-0005 and PC-DES-0015.
Basis: PC-REQ-0011.

Considered and rejected: two trailers, one for the agent and one for the model, which are easier to
search but aren't one line; and leaving pull request descriptions alone.

### PC-DES-0038. An agent's version is the repository's latest semantic version

An agent's version is the highest tag with a semantic version name, such as `v1.2.0` or `1.2.0`,
among the tags that its working copy's current commit includes. Pre-releases don't count. If there's
none, it's `unversioned`. ~~All agents share it, because the core and the profiles are released
together.~~ (superseded by LA-DES-0008) Using only tags the current commit includes means
that a branch made before a release doesn't claim that release. A GitHub release always has a
tag, so tags cover both, and the version can be found without contacting GitHub. Basis: PC-REQ-0011.

Considered and rejected: the latest tag overall; and counting pre-releases.

### PC-DES-0039. Agents report on only the worktree they're working in

When an agent makes observations about the state of working copies, it restricts them to the
worktree it's currently working in. The clone and its worktrees can be at different commits, so the
same file can be merged in one and look like a new change in another, and reporting on both
confuses what the work's state is. It refines PC-DES-0017.

### PC-DES-0040. Transcripts use UTC

Transcript markers give their time in UTC, written with a trailing `Z`, e.g.
`2026-12-02T05:00:44Z`. The date in a transcript's file name is the UTC date, and the agent records
each entry in the file for the UTC date when it's written. When the UTC date changes during a
conversation, the next entry goes in the new day's file. Times in transcripts and file names then
agree everywhere, whatever time zone the owner or the agent's computer is in, and nobody has to know
where a transcript was recorded to read it.

A new day's file begins with a continuation note that names the file it continues and gives the
start time of each session still open, the agent's and the owner's. How long the current session
has been open can then be read from one file, and each session still has one start marker.

Entries already recorded in a file for the owner's local date were moved to the file for their UTC
date without notes. That corrected an initial misconfiguration and didn't change the history. It
refines PC-DES-0005 and PC-DES-0027. Basis: PC-REQ-0008.

Considered and rejected: the owner's local date, which was used for file names while the markers
were already in UTC, and which splits a day differently for each person once more people take part.

### PC-DES-0041. Jefferson is this repository's Primary Agent

A repository may have one Primary Agent, named in its council's founding document, in the agent's
profile and in `policy-council.env`. Jefferson is this repository's. The Primary Agent carries its
own work through to `main`: it commits, pushes and opens a pull request, a code owner approves it,
and then the Primary Agent reviews and merges it. Other agents still stop at the pull request, and
the owner merges their work. The owner keeps the final say through the approval, which GitHub
requires before any merge. Basis: PC-REQ-0012.

### PC-DES-0042. The Primary Agent merges only its own pull requests, once a code owner approves

The Primary Agent merges only pull requests it opened, through its own GitHub identity, and only
when GitHub would let it without a bypass: a code owner has approved the latest commit, the required
checks pass, and the branch is up to date. It uses merge commits only, never bypasses a rule, and
doesn't turn on auto-merge. For now it merges only when asked, while the conditions under which it
would merge are established; the aim is for it to merge on its own once the procedure and guardrails
are in place. It records each merge in the transcript. The merge commit, which GitHub makes, ends
with the agent's attribution line, like every commit an agent makes (PC-DES-0037): the agent gives
the model, and `scripts/agent-gh` adds the line. For now its review before merging is a placeholder:
`scripts/agent-gh` confirms that the conditions hold and that nothing has changed since the
approval. What the review should cover will be decided when it holds up progress. It replaces the
rule that agents never merge (PC-DES-0009, PC-REQ-0002) for the Primary Agent only. Basis:
PC-REQ-0012.

Considered and rejected: letting every agent with its own identity merge; letting the Primary Agent
merge other agents' and people's pull requests; and the owner merging everything, as before.

### PC-DES-0043. Design artifacts are kept beside the design files they inform

Material a person writes to inform a design project's decisions, such as sketches, process
outlines and notes, is kept in `design/artifacts/<project>/`, where `<project>` is the design
file's name without `.md`, e.g. `design/artifacts/learning-agents/` for `design/learning-agents.md`.
Design files stay flat in `design/`, and `make design-check` reads only those, so an artifact is
never taken for one. The design file remains the record of what was agreed, and the requirements
file the binding rules: once a decision is recorded, it prevails over an artifact that says
otherwise. An artifact belongs to its author. Agents read it and refer to it, change it only when
asked, and keep it as written once it has informed decisions, as a record of that input. A decision
that draws on an artifact names it in its basis. Artifacts are exempt from the Markdown line-length
hook, so a person's draft isn't rewritten to pass it.

This is recorded here for now. It belongs in the `dev-methodology` Skill's "Design projects"
section, which changes only under "For Methodology" (`FUTURE.md`).

Considered and rejected: a folder per project such as `design/learning-agents/`, which looks like a
second place for the design file; and a top-level `design-artifacts/`, which separates artifacts
from the design files they inform.

### PC-DES-0044. The Primary Agent also merges its own pull requests into `agent/*` branches

Beyond PC-DES-0042, the Primary Agent merges its own approved pull requests into `agent/*` branches,
as when pull requests are stacked, so that work merged between development branches doesn't wait
on the owner. The conditions are the same as for `main`: it opened the pull request, GitHub would
merge it without a bypass, and a code owner's approval covers its latest commit. GitHub enforces
code owners' approval on `main` but not, as a rule, on development branches, so `scripts/agent-gh`
checks it: the approval must come from a user named on the last `*` line of `main`'s CODEOWNERS
file, which the agent can't change without approval, rather than the development branch's, which it
can. A team's approval doesn't count there. It merges into no other branch. Basis: PC-REQ-0013.

Considered and rejected: any approval, not only a code owner's, on development branches; reading
CODEOWNERS from the branch being merged into.

### PC-DES-0045. A stacked pull request merges through GitHub's asynchronous merge

GitHub refuses `gh pr merge` for a pull request it counts as part of a stack, asking for its
asynchronous REST merge instead. When it does, `scripts/agent-gh pr merge` sends that request
itself, after the same checks as before (PC-DES-0042, PC-DES-0044): a merge commit with GitHub's
default title, the same message and attribution line, the head commit that was approved, a direct
merge, and no bypass. It waits up to two minutes for the merge to finish and reports the result. `gh
api` still refuses merge requests, so merging stays in `agent-gh`. Basis: PC-REQ-0013.

Considered and rejected: allowing the asynchronous endpoint through `gh api`, which would skip the
checks; leaving such merges to the owner.

## Open questions

- How the inherited methodology changes for consensus-building projects.
- How Background Mode is entered and exited, and whether it applies to the Foundations project.
