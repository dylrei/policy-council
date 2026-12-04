# Learning agents

Prefix: LA

Learning Agents are council agents that build experience by working with their operators, keep that
experience in repositories of their own, and offer it back as advice, while a policy council
configures which agents a project uses and where each one keeps what it learns.

## Scope

Covers version 0.2.0 of policy-council, as set out in `.policy-council/ROADMAP.md`: Learning Agents
and their modes, an agent's repositories and where its transcripts go, the kinds of agents a council
can include, and installing a council with a single file. Doesn't cover migrating existing
transcripts, or what happens to the framework's files (`CORE.md`, the adapters) when agents get
their own repositories; both are later work.

## Requirements

Stated in `requirements/learning-agents.md`. The decisions below rely on LA-REQ-0001,
LA-REQ-0002, LA-REQ-0003, LA-REQ-0004, LA-REQ-0005, LA-REQ-0006, LA-REQ-0007, LA-REQ-0008,
LA-REQ-0009, LA-REQ-0010, LA-REQ-0011, LA-REQ-0012, LA-REQ-0013, LA-REQ-0014, LA-REQ-0015,
LA-REQ-0016, LA-REQ-0017, LA-REQ-0018, LA-REQ-0019, LA-REQ-0020, LA-REQ-0021, LA-REQ-0022,
LA-REQ-0023, LA-REQ-0024 and LA-REQ-0025. LA-REQ-0001, LA-REQ-0005, LA-REQ-0008, LA-REQ-0009 and
LA-REQ-0014 are retired.

## Use cases

## Decisions

### LA-DES-0001. Every council agent is a Learning Agent

Every council agent is a Learning Agent: it builds experience by working with its operators, and
keeps that experience in repositories of its own. The *owner* is whoever holds the agent's private
experience. The *operator* is whoever is using the agent at the moment, such as a client of a Hired
Agent. They're often the same person, but not always, and keeping the two apart lets an agent work
for people other than the one whose experience it carries. In 0.2.0 only Jefferson gets repositories
of its own; the other agents follow later.

Considered and rejected: treating the operator as always the owner.

### LA-DES-0002. Learning Agents work in Build or Advise mode

A Learning Agent works in one of two modes. In *Build* mode it helps the operator with the work and
keeps a full transcript of it, which builds a record that can be reasoned about and, in time,
trusted. In *Advise* mode it draws on the experience it has gained with its operators, and offers
opinions on how they would respond to an issue. The agent is told to enter or leave a mode, so it
always knows which one it's in. `<advise>` and `<build>` switch modes in the same way as the other
control markers: only when typed outside backticks (PC-DES-0014), and recorded in the transcript
with a UTC timestamp. ~~Every session starts in Build mode, since doing the work is the usual
case.~~ (superseded by LA-DES-0026)
Basis: LA-REQ-0001.

### LA-DES-0003. A Learning Agent has public, private and private-project repositories

A Learning Agent keeps what it is and what it has learned in repositories of its own. For Jefferson:

- **Public** (`dylrei/jefferson`): the agent's "source code". It holds the agent's profile, values
  and perspective, any Skills particular to it, and over time a synthesis of what it has learned,
  but no transcripts. Anyone may clone and use it.
- **Private** (`dylrei/jefferson-private`): the transcripts of the agent's work on all of its
  owner's projects.
- **Private-project** (`dylrei/jefferson-<client>`, optional): used in place of the private
  repository for one client's or project's work, to keep that experience apart from the rest.

An agent whose public repository anyone can clone is a *Community Agent*. Basis: LA-REQ-0002.

### LA-DES-0004. Transcripts go to the project and to the agent's private repository

Transcripts of an agent's own development go only to its private repository. Transcripts of an
agent's work on a project go both to the project, which keeps the record of its own work, and to the
agent's private or private-project repository, which keeps the agent's experience. The agent commits
to its private repository from a local clone, on an `agent/*` branch, and opens a pull request, so
the owner still approves what goes in.

This is how transcripts should be kept once it's built. Moving existing transcripts to where they
belong is separate work, with its own one-off choices, and until a new process is adopted,
transcripts are kept as they are now. Basis: LA-REQ-0003.

Considered and rejected: sending project transcripts only to the agent's private repository.

### LA-DES-0005. A council can include four kinds of agent

A policy council configures which agents a project uses. They can be any combination of:

- **Owned Agents:** the council's admin has access to the agent's original private experience.
- **Community Agents:** agents from a third party, which you clone and then train in your own
  domain, building experience that you own.
- **Hired Agents:** Community Agents that offer decisions based on their methodology and, possibly,
  their owner's expertise.
- **Supervised Agents:** Community Agents that come with SLAs and contracts.

In 0.2.0, Hired and Supervised Agents are placeholders, defined for future work; nothing is built
for them. (Extended by LA-DES-0028, which adds Local Agents.)

### LA-DES-0006. Markdown files hold intent, and YAML files hold settings

A council has two files. `policy-council.md` holds the instructions for agents, since Markdown is
good for saying what's intended. `policy-council.yaml` holds the settings that scripts read: the
council's agents, their kinds and roles, the Primary Agent, modes, and where each agent keeps its
experience. YAML suits values that Python reads. Neither name has a leading dot. Basis: LA-REQ-0004.

Considered and rejected: a single file for both; and names with a leading dot.

### LA-DES-0007. A council can be set up at any directory level

A policy council is self-contained, and can be set up at any level: a repository, a directory
within one, or a directory that holds several repositories along with work that isn't code.

Considered and rejected: limiting a council to a whole repository.

### LA-DES-0008. policy-council and each agent are versioned separately

Version 0.2.0 is policy-council's version. Each agent has its own version, which comes from its own
repository, so that it's released on its own schedule. Jefferson's first version is given in 0.2.0.
This replaces the part of PC-DES-0038 under which all agents share the repository's version.
Basis: LA-REQ-0025.

Considered and rejected: giving policy-council and its agents one version.

### LA-DES-0009. This repository becomes a Jefferson project

Work on policy-council continues as one of Jefferson's projects, not as the place where Jefferson
is defined, except where the work builds its experience. Jefferson's definition moves to its own
repositories (LA-DES-0003).

### LA-DES-0010. A DevRoot is the root of an agent's work on a computer

A DevRoot is the directory that holds all of an agent's work on one computer, including work on the
agent itself. It's a council directory (LA-DES-0007) whose Primary Agent is that agent. ~~It holds
clones of the agent's public repository in `repos/public`, of its private repository in
`repos/private`, and of policy-council, the framework, in `repos/framework`.~~ (superseded by
LA-DES-0018) Other subdirectories
will follow as the work needs them. Jefferson's DevRoot on the owner's computer is
`~/Claude/jefferson/`.

This settles where an agent's own repositories are kept, which was an open question that listed two
options: in the council's directory, or in one place on the computer. A DevRoot is both. Basis:
LA-REQ-0008.

### LA-DES-0011. Settings name secrets, and never hold them

`policy-council.yaml` holds only values that aren't secret, such as repository URLs and a GitHub
App's identifiers. Where a secret is needed, it holds the name of the environment variable that
does, e.g. `JEFFERSON_GITHUB_APP_KEY` for the path to Jefferson's private key. `.env.local.example`
lists every such variable, and `.env.local`, which is never committed, sets them on each computer,
along with local defaults such as the tool that `make agent` starts. This also settles where
settings that differ by computer live.

The rule is the same whether or not the YAML file is kept in a repository. A council's files may be
local today and committed later, and one clear rule is simpler and safer than one that depends on
where the file happens to be. Basis: LA-REQ-0006, LA-REQ-0007.

Considered and rejected: letting a YAML file that's only kept locally hold secrets.

### LA-DES-0012. `policy-council.md` designates the Primary Agent

`policy-council.md` says which agent is the council's Primary Agent and what that means for how it
works. `policy-council.yaml` names the same agent, for scripts to read (LA-DES-0006). Both are
written from one answer when a council is set up, and a test checks that they agree. If they ever
disagree, `policy-council.md` is authoritative, since it states the council's intent. For now, only
the part of `policy-council.md` that designates the Primary Agent is defined; installing a council
from the file is later work. Basis: LA-REQ-0009.

Considered and rejected: naming the Primary Agent in only one of the two files.

### LA-DES-0013. Council settings describe agents, repositories and GitHub Apps

`policy-council.yaml` is laid out to anticipate councils with several agents, roles and
affiliations:

```yaml
agents:
  jefferson:
    affiliation: OWNED
    repositories:
      public:
        url: https://github.com/dylrei/jefferson
        github_app: dylrei-jefferson
      private:
        url: https://github.com/dylrei/jefferson-private
        github_app: dylrei-jefferson

primary_agent: jefferson

framework_repository:
  url: https://github.com/dylrei/policy-council

github_apps:
  dylrei-jefferson:
    app_id: 6016208
    installation_id: 188040401
    login: jefferson-policy-council[bot]
    user_id: 363738944
    private_key_path_env: DYLREI_JEFFERSON_GITHUB_APP_KEY
```

- **Agents** are keyed by name. Each has an `affiliation`, one of `OWNED`, `COMMUNITY`, `HIRED` or
  `SUPERVISED` (LA-DES-0005), ~~of which only `OWNED` is supported for now,~~ (superseded by
  LA-DES-0019) and its repositories. (Extended by LA-DES-0028: a `LOCAL` agent has a path in place
  of a public repository.)
- **Repositories are objects**, with a `url` and, optionally, the `github_app` that gives access to
  them. A repository with no app is read without credentials. Each repository gets a token of its
  own, limited to it, from its app; repositories share a credential by naming the same app. No token
  is given for a repository the settings don't list.
- **The framework repository** is policy-council, and is expected to be public and read-only, so it
  needs no app unless one is given.
- **GitHub Apps** hold identifiers that aren't secret, the installation's included, and name the
  environment variable that holds the path to the app's private key (LA-DES-0011). A GitHub App has
  exactly one bot account, so its `login` and `user_id` belong to the app, and an agent that GitHub
  must tell apart from others has an app of its own, as under PC-DES-0034. Apps are named
  `<owner-account>-<agent>`, e.g. `dylrei-jefferson`, which names the account they reach and the
  identity they carry.

Basis: LA-REQ-0010.

Considered and rejected: a flat list of repositories without agents; one GitHub App shared by
several agents, under a generic login, with agents told apart only by commit authors and attribution
lines, which GitHub doesn't enforce; moving `login` to each repository, which can't give agents
separate identities; naming apps for the access they give, e.g. `dylrei-rw`, which stops working
once a second agent needs an app on the same account; letting a repository name a token variable
instead of an app; and one token covering every listed repository.

### LA-DES-0014. A DevRoot is set up in two phases

First, a person runs a bootstrap script from a policy-council working copy, through a target in
its `Makefile.local`. The script prepares the DevRoot, then advises the person to start a Community
Jefferson there, and may give further help or instructions on request. Second, the person starts
that Community Jefferson in the DevRoot, and it guides them through choosing and configuring the
DevRoot's Primary Agent, which may be an owned Jefferson or another agent. Every DevRoot has a
Community Jefferson while it's being bootstrapped, whatever its Primary Agent. Jefferson's task is
done when the DevRoot Diagnostic passes (LA-DES-0021); if it fails, Jefferson helps find and fix the
problem. Basis: LA-REQ-0013; `design/artifacts/learning-agents/BUILD-PROCESS.md`.

Considered and rejected: a Jefferson session in a policy-council clone setting up the DevRoot from
outside it, with a second session in the DevRoot to check the result; and the bootstrap script
starting the Community Jefferson itself.

### LA-DES-0015. Only an empty directory becomes a DevRoot

A directory can become a DevRoot only if it already exists and is empty, apart from any of `.env`,
`.env.local` and the operating system's metadata files, such as `.DS_Store` (extended by
LA-DES-0024). Anything else makes it
ineligible, so setting up a DevRoot never overwrites or mixes with existing work. The bootstrap
never makes the directory: a path that doesn't exist is an error, which also catches a mistyped
one. Basis: LA-REQ-0014;
`design/artifacts/learning-agents/BUILD-PROCESS.md`.

### LA-DES-0016. The bootstrap's settings come from the DevRoot's `.env` and `.env.local`

The bootstrap reads its settings from `.env` and `.env.local` in `DEV_ROOT`, and from nowhere else
but the environment. A script reads them, with python-dotenv; no agent does. `.env.local` overrides
`.env`, as is usual, and a variable already set in the shell overrides both. Unless set, the
settings default to:

- `POLICY_FRAMEWORK_URL`: `https://github.com/dylrei/policy-council`
- `POLICY_FRAMEWORK_BRANCH`: `main`
- `POLICY_AGENT_JEFFERSON_URL`: `https://github.com/dylrei/jefferson`

Frameworks other than policy-council are out of scope, apart from the variable that names one.
Basis: LA-REQ-0015; `design/artifacts/learning-agents/BUILD-PROCESS.md`.

### LA-DES-0017. The Primary Agent's settings are named for its role, and have no default

Variables for the Primary Agent are named for the role, `POLICY_AGENT_PRIMARY_<TYPE>`, never for the
agent that fills it: `POLICY_AGENT_PRIMARY_PUBLIC_URL` and `POLICY_AGENT_PRIMARY_PRIVATE_URL` for
now. Its repositories have no default, since only the person setting up the DevRoot knows them: the
Community Jefferson asks for them, ~~the variables can override them,~~ (superseded by LA-DES-0022)
and the setup can't be finished without them. The configuring session writes them into
`policy-council.yaml`. Helping a person choose an agent is later work. Basis: LA-REQ-0016;
`design/artifacts/learning-agents/BUILD-PROCESS.md`.

### LA-DES-0018. A DevRoot's layout

A DevRoot holds at least:

- `AGENTS.md`, `Makefile` and `policy-council.md`
- ~~`minutes/jefferson/`~~ (superseded by LA-DES-0023) `.policy-council/minutes/jefferson/`, for
  the setup's transcripts (LA-DES-0020)
- `repos/framework`, a clone of the framework
- `repos/community/<agent>`, a clone of each community agent's public repository
- `repos/primary/public` and `repos/primary/private`, clones of the Primary Agent's repositories

The files are copied, as they are, from `devroot-template/` at the framework's root, which holds at
least `Makefile`, `AGENTS.md` and `policy-council.md`. A DevRoot isn't a git repository, so its
`Makefile` holds only the targets for installing and using agents, and none for keeping in step
with a template. This replaces the layout in LA-DES-0010. Basis: LA-REQ-0011;
`design/artifacts/learning-agents/BUILD-PROCESS.md`.

Considered and rejected: `repos/public`, `repos/private` and `repos/framework` (LA-DES-0010), which
has no place for community agents.

### LA-DES-0019. Community agents are read-only

A `COMMUNITY` agent is used through its public repository, which is cloned into
`repos/community/<agent>` without credentials. `policy-council.yaml` lists it with that repository
and no `github_app`. `COMMUNITY` is supported alongside `OWNED`, replacing the limit to `OWNED` in
LA-DES-0013. A community agent's key is its name with `-community` appended, e.g.
`jefferson-community`, so that it never collides with an owned copy of the same agent, as when
Jefferson is also the Primary Agent. Basis: LA-REQ-0017;
`design/artifacts/learning-agents/BUILD-PROCESS.md`.

### LA-DES-0020. Setup transcripts stay in the DevRoot

The Community Jefferson has no private repository, so it keeps the setup's transcripts in
~~`minutes/jefferson/`~~ (superseded by LA-DES-0023) in the DevRoot, named for the "DevRoot
Bootstrap" design project (prefix `ADR`), e.g. `2026-12-03-dylrei--ADR.md`. They aren't committed
anywhere by default. Basis: `design/artifacts/learning-agents/BUILD-PROCESS.md`.

### LA-DES-0021. A DevRoot works when its diagnostic passes

The DevRoot Diagnostic decides whether a DevRoot is correctly configured. It reports pass or fail
for each check, and never pushes or prints a secret. Its checks include that `policy-council.md`
and `policy-council.yaml` name the same single Primary Agent (LA-REQ-0012), and the rest are agreed
when it's built. ~~The person runs it from a session with the Primary Agent in the DevRoot, using a
prompt the Community Jefferson gives them.~~ (superseded by LA-DES-0025) Basis: LA-REQ-0018;
`design/artifacts/learning-agents/BUILD-PROCESS.md`.

### LA-DES-0022. Settings already given are confirmed with the person

When a value the Community Jefferson needs is already set in the environment or the DevRoot's
`.env` or `.env.local`, such as `POLICY_AGENT_PRIMARY_PUBLIC_URL`, it's confirmed with the person
during setup, and a value the person gives instead prevails. The Community Jefferson never reads
the env files: a script shows it the values it needs, which aren't secret, and it asks the person.
This replaces the variables overriding the person's answers in LA-DES-0017. Basis: LA-REQ-0016.

Considered and rejected: a variable silently overriding what the person said.

### LA-DES-0023. Setup transcripts follow the council's path

The Community Jefferson keeps the setup's transcripts in `.policy-council/minutes/jefferson/` in the
DevRoot: the same path that `CORE.md` and Jefferson's profile give, so it has one instruction
wherever it works. They're still named for the "DevRoot Bootstrap" design project (`ADR`), and
still aren't committed anywhere by default. This replaces `minutes/jefferson/` in LA-DES-0018 and
LA-DES-0020.

Considered and rejected: `minutes/jefferson/` at the DevRoot's top level, which contradicted
`CORE.md` and the profile.

### LA-DES-0024. An IDE's project folder doesn't stop a directory becoming a DevRoot

A directory that would otherwise be eligible under LA-DES-0015 may also hold `.idea`, the project
folder that JetBrains IDEs such as PyCharm make when a directory is opened in them. Opening the
directory to prepare its `.env.local` is a natural step before bootstrapping, and the folder holds
only the IDE's own settings. Other folders and files still make a directory ineligible. Basis:
LA-REQ-0019.

### LA-DES-0025. The Primary Agent checks its DevRoot quietly at each session start

At the start of each session in a configured DevRoot, the Primary Agent runs the diagnostic in the
background and says nothing about it unless a check fails; then it tells the person which, in plain
words, and helps fix them. This catches a DevRoot that breaks later, not only one that's broken at
setup. The Community Jefferson also uses the diagnostic to learn what's left to do, but reports
failures only once it has been through the setup steps at least once, when the person asks about
progress, status or something not working as expected, or when a check that passed before now
fails. After each run it adds a one-line note to its transcript, e.g. `Diagnostic: 6 of 9 pass
(layout, settings, ...)`, so that a later session knows what passed. Before handing over, it runs
the diagnostic itself, and its task is done when the Primary Agent's session starts without
reporting a failure. This replaces the person running the diagnostic from a Primary Agent session,
in LA-DES-0021. Basis: LA-REQ-0018.

Considered and rejected: reporting every failure as soon as it's found, which greets the person
with warnings about steps that simply haven't been done yet; and the person running the diagnostic
by hand.

### LA-DES-0026. What an agent does in Advise mode

In Advise mode, an agent reads, answers questions and gives opinions, drawing on its experience. It
doesn't edit files, commit, push, or run commands that change anything, but it still keeps its
transcript. An agent started with `make advise` is in Advise mode; any other session starts in
Build mode, the default. This replaces "Every session starts in Build mode" in LA-DES-0002.
Switching modes within a session is later work. Basis: LA-REQ-0020, LA-REQ-0021.

### LA-DES-0027. `make advise` starts an agent in Advise mode

`make advise AGENT=<name>` starts that agent in Advise mode, with its profile, or the council's
Primary Agent if no agent is named. It works two ways: interactively, for a person; or, given a
question, e.g. `make advise AGENT=yesman QUESTION="..."`, it answers once, prints the answer and
exits. Agents may run the second form, which is how one agent consults another. Each consultation
is a model run, using the person's usage like any session. The target is in the DevRoot template's
`Makefile` and in policy-council's `Makefile.local`. Basis: LA-REQ-0022.

Considered and rejected: keeping `make advise` for people only, like `make claude`, which would stop
agents consulting each other.

### LA-DES-0028. `LOCAL` agents are defined inside the council

A fifth affiliation, `LOCAL`, is for an agent defined within a policy council or DevRoot, including
in any subfolder or working copy inside it. In place of a public repository's URL, it's configured
with a `path` to the folder that defines it, relative to the directory that holds
`policy-council.yaml` and never leading outside it. Its profile is that folder's `<NAME>.md`, e.g.
`YESMAN.md`, or `PROFILE.md`. A `LOCAL` agent may also have a private repository, though neither
of the first two does. For example, in `~/Claude/jefferson/`:

```yaml
agents:
  yesman:
    affiliation: LOCAL
    path: repos/framework/.policy-council/yesman
```

Where a council has no `policy-council.yaml`, as in policy-council itself, an agent's profile is
found in `.policy-council/<agent>/`, as the launch targets already do. This extends the
affiliations in LA-DES-0005 and LA-DES-0013. Basis: LA-REQ-0023.

Considered and rejected: `LOCAL` meaning only agents defined in the council's own
`.policy-council/`, which wouldn't cover agents defined in a framework's working copy inside a
DevRoot; and leaving such agents unlisted, found by searching the framework.

### LA-DES-0029. YesMan and MopeyMarvin are test agents

YesMan and MopeyMarvin are two `LOCAL` agents, defined in policy-council's
`.policy-council/yesman/` and `.policy-council/mopeymarvin/`, with trivial, predictable behaviour in
Advise mode. They're for specifying and testing Advise mode, and as simple examples for testing
later features. In Advise mode, YesMan answers affirmatively within four interactions, whatever the
question, and MopeyMarvin never gives a usable answer, only pessimistic feedback. An interaction is
one message and its reply, started by a person or by another agent. In Build mode they work like
any agent. They have no GitHub identity and no private repository. Basis: LA-REQ-0024.

### LA-DES-0030. Model behaviour is verified by recorded paid runs

Automated tests check configuration: what an agent is told, and how it's started. What a model
actually says is checked by a small number of paid runs, once there are good candidates, and the
observations are recorded. Paid runs are never part of the automated tests, which must stay free
and repeatable.

### LA-DES-0031. The attribution line names the agent's operator

An agent's attribution line names the GitHub account of the person operating it, after the agent's
version: `Agent-Attribution: <Agent>/<version> (<operator>); <Model>/<version>`, e.g.
`Agent-Attribution: Jefferson/0.1.1 (dylrei); Claude Opus/5.5`. An agent may be used by different
operators, each with their own history, so who operated it is part of the record (LA-DES-0001). The
account is the GitHub handle the Community Jefferson asks for when it sets up a DevRoot, kept as
`operator` in `policy-council.yaml`. `make agent` passes it to the session as
`POLICY_COUNCIL_OPERATOR`; the commit hook then refuses a line that doesn't name it, and
`scripts/agent-gh` names it in merge commits. Outside a DevRoot there's no operator, and the line
keeps the form of PC-DES-0037. This extends PC-DES-0037. Basis: LA-REQ-0025.

Considered and rejected: the owner of the agent's public repository, which needs no new setting but
is wrong when someone operates an agent whose repositories another account owns.

### LA-DES-0032. Where an agent's version comes from depends on where it's defined

An OWNED or COMMUNITY agent, defined in its own public repository, takes its version from that
repository's tags, whichever repository it's working in: the DevRoot's launch targets set
`POLICY_COUNCIL_AGENT_REPO` to its clone, `repos/primary/public` for the Primary Agent and
`repos/community/<agent>` for a Community agent, and `scripts/agent_attribution.py`, which
`agent-gh` uses for merge commits too, reads the tags there. An agent defined in the repository it
works in, such as a LOCAL agent, has no such clone, so its version comes from the tags of the
repository it runs in. This is how LA-DES-0008 is carried out. Basis: LA-REQ-0025.

Considered and rejected: always the repository it runs in, which gave a Primary Agent the
framework's version in the framework and `unversioned` in its private repository.

## Open questions

- How an agent's private repository is laid out, and where a project's clones go within a DevRoot
  (see `FUTURE.md`).
