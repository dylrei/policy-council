# DevRoot Bootstrap

Prefix: ADR

Running the DevRoot bootstrap: setting up a DevRoot for a Primary Agent with a Community Jefferson.

## Scope

Covers setting up a DevRoot for its Primary Agent, and then configuring the Primary Agent's
privileges and guardrails to match the person's preferences, with the `devroot-permissions` skill.
Doesn't cover how a Community Jefferson's own skills are packaged (Jefferson's own design project).

## Requirements

Stated in `requirements/devroot-bootstrap.md`. The decisions below rely on ADR-REQ-0001,
ADR-REQ-0002, ADR-REQ-0003, ADR-REQ-0004, ADR-REQ-0005, ADR-REQ-0006, ADR-REQ-0007, ADR-REQ-0008,
ADR-REQ-0009, ADR-REQ-0010 and ADR-REQ-0011.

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

### ADR-DES-0005. Standard includes `agent-gh api`, except merging

Standard lets the agent run `scripts/agent-gh api` without asking, so it can read pull request
comments and checks, and act on pull requests, through its own GitHub App. Merging still goes only
through `agent-gh pr merge`, which checks the conditions for merging and adds the attribution line:
`scripts/agent-gh` refuses `api` requests that merge, through REST's merge endpoint or GraphQL's
merge and auto-merge mutations, and the tool settings deny the merge endpoint too. Everything else
`agent-gh api` can do is bounded by the app's permissions, contents and pull requests, and by the
repositories' rules. Basis: ADR-REQ-0005; ADR-USE-0001.

Considered and rejected: denying `agent-gh api`, which also stops the agent reading pull request
comments and checks; asking first each time, which prompts often for reads.

### ADR-DES-0006. With a sandbox, the person trusts the agent with the app's key

`scripts/agent-gh` and `git push` make GitHub tokens inside the agent's sandbox, so the sandbox has
to let the agent's shell commands read the app's private key. When the person chooses Standard or
Broad with a sandbox, the skill says so: the person trusts the agent not to read the key. Keeping
the key out of the sandbox's reach is the alternative, and costs `agent-gh` and `git push`. What
the key exposes is bounded: it makes tokens only with the app's permissions, on the repositories
the app is installed on, and GitHub's rules still apply. Basis: ADR-REQ-0002.

Considered and rejected: denying the key with a `Read` rule, which Claude Code applies to the
sandbox too, and which stops the scripts making tokens.

### ADR-DES-0007. The sandbox needs few exceptions, and they go in the grant file

When the sandbox is on, `make agent` points `uv`'s and `pre-commit`'s caches, git's global
configuration and `gh`'s configuration into the DevRoot, and gives `gh` the system's certificate
authorities, so none needs an exception. What's left is the folder holding the app's key, which
holds nothing else, and `claude` itself, for the diagnostic. Those exceptions go in the grant file
when there is one: its settings, passed with `--settings`, make Claude Code ignore the DevRoot's
exceptions under a path they deny. `uv` is installed outside the home folder, so it needs none.
Basis: ADR-REQ-0002.

Considered and rejected: an exception for `~/.config/gh`, which holds the person's own `gh` sign-in;
exceptions for `uv` in the home folder and its cache, and for the person's git configuration, which
the environment settings make unnecessary; `permissions.blockReadsOutsideWorkingDirectories`, which
blocks the DevRoot itself for shell commands when combined with exceptions.

### ADR-DES-0008. The parity check runs on the DevRoot's files

The skill checks that Claude Code's and Mistral Vibe's settings match by running the framework's
parity check on the DevRoot's files: `make agent-config-check` takes the folder to check.
Basis: ADR-REQ-0003.

Considered and rejected: comparing the files by hand; running the check on the framework's own
files, which aren't the ones the Primary Agent uses.

### ADR-DES-0009. The person checks the app's permissions on its installation page

The agent can't see everything the app was granted: its tokens are limited to contents and pull
requests when they're made, and the person's `gh` login can't read a private app or its
installations. So the person opens the installation's page on GitHub, which shows the permissions
they accepted and the repositories the app covers, and reports back. Basis: ADR-REQ-0008.

Considered and rejected: reading the permissions from a new token, which shows only what the token
asked for; `gh api /apps/<name>` and `gh api /user/installations` with the person's login, which
GitHub refuses.

### ADR-DES-0010. The person runs their own commands in their own terminal

Commands the person runs as themselves, such as the read-only `gh api` checks, go in their own
terminal, not after `!` in the agent's session, where `make agent`'s placeholder `GH_TOKEN` makes
`gh` fail. The agent gives each in a code block and mentions `/copy`, which copies it without the
console's line wrapping. Basis: ADR-REQ-0002, ADR-REQ-0006.

Considered and rejected: copying commands to the clipboard from the agent's sandbox, which would
need the sandbox to reach the clipboard, and so let the agent read it too.

### ADR-DES-0011. The skill makes a minimal test setup, and the person adds the workflow

When the Primary Agent's public repository has no tests, the agent opens a pull request with a
`make test-gha` target that runs the framework's design check, its pre-commit hooks (ruff, the
Markdown line length and the attribution line) and pytest, with tests traced to the repository's
active requirements. The framework's `.pre-commit-config.yaml`, the scripts the checks run and the
framework's packages are copied into the repository, so it's checked as the framework is. The
person adds the `test` workflow file: GitHub refuses workflow files from an app without the
"Workflows" permission, and the skill recommends against granting it, since the agent could then
change the workflow behind a required check on its own work. This answers whether the framework or
the skill provides the test setup. Basis: ADR-REQ-0007.

Considered and rejected: a minimal test setup in the framework, which each agent's repository would
still need to copy and adapt; granting the app "Workflows".

### ADR-DES-0012. GitHub recommendations assume paid features, with a next best for free accounts

`.policy-council/GITHUB-SETTINGS.md`'s best recommendations assume the operator has GitHub's paid
features. Where a free account lacks one, such as rulesets on a private repository, the guide marks
it and offers a next best set of settings for free accounts to follow, and the skill recommends
whichever set suits the operator's account. Recommendations that need CI say so. This answers the
design file's open question about marking them. Basis: ADR-REQ-0007.

Considered and rejected: recommending only what a free account can do, which would leave paid
accounts less protected than they could be.

### ADR-DES-0013. `make jefferson` starts the Community Jefferson at any time

Beside `make setup`, a DevRoot's `make jefferson` starts the Community Jefferson whenever the person
needs it, for what it manages, such as adding a repository with its `add-repo` skill. It starts the
same way: read-only, with the framework's core and its public profile, and with
`POLICY_COUNCIL_ROLE=community` set so its commands can tell it from a Primary Agent, and from an
agent in Advise mode (LA-DES-0027), which gets `advise`. Advise mode is for agents that do work,
whose advice comes from that work; the Community Jefferson provisions and configures, so it doesn't
advise. `POLICY_COUNCIL_TASK` tells the two targets apart: `setup` for `make setup`, which, when
the diagnostic already passes, has nothing left to do, so Jefferson says the DevRoot is set up and
that its other capabilities are under `make jefferson`; `manage` for `make jefferson`. Its sandbox,
when the DevRoot's settings turn one on, gets the same environment as the Primary Agent's
(ADR-DES-0007). The DevRoot's `AGENTS.md` lists what it manages and tells the Primary Agent to ask
the person to run `make jefferson` in a new terminal when asked for one of those things. Basis:
ADR-REQ-0010.

Considered and rejected: the Primary Agent doing it when it's Jefferson, which ties provisioning to
a DevRoot where Jefferson happens to be the Primary Agent.

### ADR-DES-0014. The Primary Agent never edits `policy-council.yaml`

On principle, whichever agent it is, the Primary Agent doesn't edit the DevRoot's settings. `make
agent` starts Claude Code with `--disallowedTools` rules denying its file tools the file, by
absolute path. Its shell is bounded by the sandbox: the `devroot-permissions` skill adds the file to
the grant file's `sandbox.filesystem.denyWrite`, which only the Primary Agent loads, since the
DevRoot's shared settings also apply to the Community Jefferson. Mistral Vibe doesn't load an agent
yet; its rules follow when it does. Basis: ADR-REQ-0010.

Considered and rejected: denying the file in the DevRoot's shared settings, which would deny the
Community Jefferson too; making the file read-only on disk, which an agent can undo; detecting
changes afterwards, which doesn't prevent them; keeping the file outside the DevRoot, which the
Community Jefferson couldn't edit either.

### ADR-DES-0015. A new clone uses an empty git template

When the sandbox is on, `make agent` and `make jefferson` set `GIT_TEMPLATE_DIR` to the DevRoot's
`.cache/git-template`, an empty folder. Git copies its template, sample hooks included, into each
new repository, and the sandbox denies writes to `.git/hooks`, so `git clone` failed. With an empty
template there's nothing to copy, and the protection of existing hooks stays as it is. Basis:
ADR-REQ-0011.

Considered and rejected: an exception in the sandbox for `.git/hooks` under `repos/`, which would
also let the agent change existing repositories' hooks; `git clone --template=` each time, which
every clone would have to remember.

### ADR-DES-0016. Added repositories live in `repos/<name>`, and the diagnostic checks them

A repository recorded for the Primary Agent beside `public` and `private` is cloned into
`repos/<name>`, where `<name>` is its key in `policy-council.yaml`. The diagnostic's clones and git
access checks cover each one, as its tokens check already did, and the settings refuse a name that
isn't a plain folder name or is `framework`, `primary` or `community`. Configuring a DevRoot again
isn't supported: once its diagnostic passes, setup is done. Basis: ADR-REQ-0011.

Considered and rejected: a `path` key for each repository, which the name already gives.

### ADR-DES-0017. The Community Jefferson has its own grant file

The Community Jefferson's Claude Code sessions load their own grant file,
`~/.config/policy-council/jefferson-community/claude-settings.json`, named for its key in the
settings, which `make jefferson` and `make setup` pass with `--settings` when it exists, as `make
agent` passes the Primary Agent's. The two need opposite things: the Primary Agent reads the app's
key and is denied `policy-council.yaml` (ADR-DES-0014); the Community Jefferson has no GitHub
identity, so it never reads the key, and it edits `policy-council.yaml`. Without a grant file it has
only the DevRoot's shared settings, which in a sandbox deny it even the DevRoot, so with a sandbox
the file is required. Neither agent can read its grant file; Claude Code reads it at the start. The
DevRoot's own `allowRead` names it by absolute path, since `"."` doesn't. On principle, its rights
overlap the Primary Agent's as little as possible: it changes the DevRoot's settings and its
transcripts, never scripts or repositories, so its grant file denies it writes to `repos/`, through
the sandbox and its file tools. Its one exception is a fixed clone command in Jefferson's clone,
which the grant file runs outside the sandbox, since the sandbox stops `git clone` (Jefferson's own
design records it); that's safe only because it can't write the script. Basis: ADR-REQ-0010.

Considered and rejected: sharing the Primary Agent's grant file, which would give the Community
Jefferson the key and deny it the settings; widening the DevRoot's shared settings, which every
agent there loads.

### ADR-DES-0018. The Community Jefferson's diagnostic doesn't check what needs the key

When the Community Jefferson runs `make diagnose` (`POLICY_COUNCIL_ROLE=community`), the key,
tokens and git access checks, which need the app's private key, are reported as `SKIP`, not
checked, with the reason, and don't count as failures; the summary says how many weren't checked.
The Community Jefferson never reads the key (ADR-DES-0017), so in its session those checks would
fail whatever the DevRoot's state. The `add-repo` skill asks the person to run `make diagnose` in
their own terminal to check them for a new repository. Basis: ADR-REQ-0011.

Considered and rejected: letting the Community Jefferson read the key for the diagnostic, which
would undo the separation; leaving them as failures, which reads as something broken.

## Open questions

- Should the agent be denied edits to its own settings files (`.claude/`, `.vibe/`)?
  `policy-council.yaml` is settled by ADR-DES-0014. The sandbox already stops its shell commands
  writing `.claude/settings*.json`, but not its file tools.
- Could the agent's tokens be made outside its sandbox, so the sandbox no longer needs to reach the
  app's key (ADR-DES-0006)?
