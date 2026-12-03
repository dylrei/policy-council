# Plan: Learning agents, version 0.2.0

Adopted 2026-12-02. Builds out `design/learning-agents.md` ("For Learning Agents") toward version
0.2.0 of policy-council, as set out in `.policy-council/ROADMAP.md`. Jefferson is versioned
separately. Steps are taken one at a time, each adopted before it starts.

## Steps

1. **Record the decisions.** Turn the owner's answers into LA decisions and requirements:
   Learning Agents and the distinction between owner and operator; Build and Advise modes, entered
   and left with `<advise>` and `<build>`, starting in Build; an agent's repositories (public,
   private, private-project) and what makes it a Community Agent; where transcripts go (agent
   development to the private repository only; project work to the project and to the private or
   private-project repository); the four kinds of council agent, with Hired and Supervised as
   placeholders; `.md` files for intent and `.yaml` files for settings; councils at any directory
   level; policy-council and Jefferson versioned separately; and this repository becoming a
   Jefferson project.
   *Done:* the decisions and requirements are agreed and `make check` passes.
2. **Jefferson's DevRoot.** Revised 2026-12-02, replacing "Jefferson's repositories". A DevRoot is
   the root directory on a computer for all of an agent's work. This step sets one up for Jefferson
   at `~/Claude/jefferson/` on the owner's computer, and establishes how DevRoots are set up in
   general.
   - **2a. Record the decisions:** what a DevRoot is, a council directory whose Primary Agent is
     the agent, with clones in `repos/public`, `repos/private` and `repos/framework` (the last from
     `dylrei/policy-council`); that `policy-council.yaml` names the environment variables that hold
     secrets, never their values, with `.env.local.example` listing them and an uncommitted
     `.env.local` setting them and local defaults, wherever the YAML file is kept; and how
     `policy-council.md` designates the Primary Agent, without installing from it (step 7). Add
     requirements with traced tests, and update the open question below.
   - **2b. An identity for several repositories:** `scripts/agent_identity.py` gets a token for the
     repository a push goes to, from those listed in `policy-council.yaml`, and reads the key's path
     from the variable it names. The owner adds both new repositories to the app's installation.
   - **2c. The generator:** `make devroot` (`scripts/devroot.py`) asks for the agent's name, the
     public and private repositories and `DEV_ROOT`. It writes `AGENTS.md`, `policy-council.md`,
     `policy-council.yaml`, `.env.local.example` and a `Makefile` from templates in policy-council,
     and clones the three repositories. `make agent` starts the Primary Agent with Claude Code, or
     Mistral Vibe if `.env.local` or `TOOL=` says so. It reads the agent's profile from
     `repos/framework` until the public repository has it.
   - **2d. The procedure:** a document for setting up a DevRoot: a person starts Jefferson in a
     clone of policy-council, Jefferson asks what it needs, gets permission for `DEV_ROOT`, sets it
     up and guides the person through their steps, and the person then starts work there.
   - ~~**2e. Jefferson's DevRoot:** set up `~/Claude/jefferson/` from a policy-council session,
     while a second Jefferson session started there with `make agent` checks it and lays out the
     public repository (README, profile, values, perspective, `CODEOWNERS`, a minimal `AGENTS.md`)
     and the private repository's README, each through a pull request.~~
   - ~~**2f. A DevRoot for a new agent on an unused computer** (placeholder): scoped once 2a to 2e
     are done, together with who that DevRoot's Primary Agent is.~~

   ~~*Done (2a to 2e):* `make agent` in `~/Claude/jefferson/` starts Jefferson, Jefferson can push
   to `agent/*` in both repositories and open pull requests, and the public repository's first
   contents are merged.~~

   **Revised 2026-12-03: bootstrapping DevRoots.** 2e and 2f are replaced by 2g to 2m, from the
   owner's `design/artifacts/learning-agents/BUILD-PROCESS.md`, which prevails where it conflicts
   with 2a to 2d. What 2a to 2d built is reused where it fits. Setting up a DevRoot has two phases:
   a person runs a bootstrap script from a policy-council working copy, and a Community Jefferson
   it starts then configures the DevRoot for its Primary Agent.
   - ✓ **2g. Record the decisions** in "For Learning Agents", with traced tests (xfail until built):
     the two phases; which directories are eligible; `.env` and `.env.local` read from `DEV_ROOT`
     only, `.env.local` overriding `.env` and the shell overriding both, and the defaults for
     `POLICY_FRAMEWORK_URL`, `POLICY_FRAMEWORK_BRANCH` and `POLICY_AGENT_JEFFERSON_URL`; the layout
     (`repos/framework`, `repos/community/<agent>`, `repos/primary/public`,
     `repos/primary/private`, `minutes/jefferson/`); the `POLICY_AGENT_PRIMARY_<type>` naming, with
     no default for the Primary Agent's URLs; setup transcripts kept uncommitted in `minutes/`; and
     a DevRoot works when the diagnostic passes. Retire LA-REQ-0008, apply LA-REQ-0009 only to a
     correctly configured DevRoot, and extend LA-DES-0013 to allow `COMMUNITY`. Create the
     "DevRoot Bootstrap" design project (prefix `ADR`, "For Bootstrap") for running the bootstrap,
     without switching to it; the Community Jefferson's transcripts are named for it.
   - ~~**2h. Jefferson's public repository, first contents.**~~ Dropped: `dylrei/jefferson` stays
     empty until the owner fixes it when it blocks the work.
   - ✓ **2i. The template and the bootstrap script:** `devroot-template/` at the framework's root,
     replacing `.policy-council/devroot/`, and `scripts/bootstrap_devroot.py` behind a target in
     `Makefile.local`, run by a person. It checks that `origin`'s URL contains "policy-council",
     asks for `DEV_ROOT` and checks it's eligible, reads the env files with python-dotenv, clones
     the framework at its branch and checks the template, clones the community Jefferson, asks for
     the tool, copies the template, and advises the person to start the Community Jefferson in
     `DEV_ROOT`, with the framework's `CORE.md` and the profile from `repos/community/jefferson`,
     giving further help on request (LA-DES-0014). The DevRoot's
     `Makefile` holds only targets for installing and using agents.
   - ✓ **2j. What the Community Jefferson configures with:** `scripts/devroot.py` reworked from
     `create` into what the configuring session runs with the person's answers (the Primary Agent's
     URLs, the GitHub App's identifiers, and the tool for Primary Agent sessions, asked separately).
     It writes `policy-council.yaml`, the Primary Agent in `policy-council.md` and
     `.env.local.example`, and clones into `repos/primary/`. `make agent` follows the new paths and
     the chosen tool. What's replaced and not reused moves to `_to_delete/`.
   - ✓ **2k. The DevRoot Diagnostic:** agree what "works" means, then build `make diagnose` in the
     DevRoot, which reports pass or fail for each check without pushing or printing secrets.
   - ✓ **2l. Jefferson's DevRoot:** the owner runs the bootstrap for `~/Claude/jefferson/`, the
     Community Jefferson configures it with Jefferson as Primary Agent, and the owner starts the
     Primary Agent with `make agent` and runs the diagnostic, troubleshooting until it passes.
   - **2m. A DevRoot for a new agent on an unused computer** (placeholder). Deferred 2026-12-03,
     in favour of step 3.

   *Done (2g to 2l):* the diagnostic passes in `~/Claude/jefferson/`. Met 2026-12-03.
3. **Advise mode, with two test agents.** Added 2026-12-03. Define Advise mode, and add two agents
   whose Advise behaviour is trivial and predictable, so that Advise mode can be specified and
   tested and later features have simple examples to test against. Both live in policy-council for
   now, have no GitHub identity, and join an existing council as extra agents.
   - **YesMan** always answers affirmatively within four interactions, whatever the question.
   - **MopeyMarvin** never gives a usable answer, only pessimistic feedback.

   An interaction is one message and its reply, started by a person or by another agent.
   - **3a. Record the decisions:** what an agent does and doesn't do in Advise mode; that an agent
     started with `make advise` is in Advise mode, and Build is the default otherwise; a `LOCAL`
     affiliation for agents defined in the council's scope, which need no repositories; and the two
     agents' behaviour. Change LA-REQ-0001 to allow starting in Advise mode. Add requirements with
     traced tests.
   - **3b. Advise mode and `make advise`:** Advise mode's instructions, and a `make advise` target
     that starts the agent `AGENT` names in Advise mode, with its profile, or the Primary Agent if
     none is named, both in the DevRoot template's `Makefile` and in policy-council's
     `Makefile.local`.
   - **3c. YesMan and MopeyMarvin:** their profiles in policy-council, and their listing in
     `~/Claude/jefferson/`.
   - **3d. Try them:** in `~/Claude/jefferson/`, each agent behaves as specified in Advise mode, and
     like any agent in Build mode. Once there are good candidate runs for each, verify with a small
     number of paid runs of the model and record what's observed. Paid runs are never part of the
     automated tests.

   *Done:* both agents behave as specified when started with `make advise` in
   `~/Claude/jefferson/`.
4. **Configuration.** The rest of the YAML work: a schema for `policy-council.yaml` (agents, kind,
   role, Primary Agent, modes, where each agent keeps its experience) and a Python loader with
   tests.
   *Done:* the launch target reads agents from the YAML file instead of from fixed paths.
5. **Modes.** The rest of the work on modes, building on step 3: Build mode's instructions, how an
   agent enters and leaves each mode within a session, and how that's recorded in the transcript.
   *Done:* the agent always states its mode, and changes are recorded.
6. **Transcripts in two places.** When an agent commits project work, it also commits the
   transcript to its private repository, from a local clone, on an `agent/*` branch with a pull
   request.
   *Done:* demonstrated with a real commit to each repository.
7. **Single-file install (MVP).** A new directory holding only `policy-council.md`, which points to
   the methodology's repository and makes Jefferson the Primary Agent, becomes a working council.
   *Done:* tested in a fresh directory.
8. **Release.** Tag policy-council `0.2.0`, and give Jefferson its own first version.

## Open

Where fetched repositories are kept, where settings that differ by computer live, and how an
agent's private repository is laid out are settled together when the work first needs them, likely
in step 6 or 7 (`FUTURE.md`). Until another process is adopted, transcripts are kept as they are
now. Steps 2 and 6 go only as far as they can without that question settled.

## Pull requests

Pull requests are stacked, each branching from the one before, until 0.2.0 is complete or the work
can't continue until a change is merged into `main`. The first is #20, from `agent/primary-agent`.

## Progress

- [x] Step 1
- [ ] Step 2
- [ ] Step 3
- [ ] Step 4
- [ ] Step 5
- [ ] Step 6
- [ ] Step 7
- [ ] Step 8
