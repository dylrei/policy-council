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
     `policy-council.md` designates the Primary Agent, without installing from it (step 6). Add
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
   - **2e. Jefferson's DevRoot:** set up `~/Claude/jefferson/` from a policy-council session, while
     a second Jefferson session started there with `make agent` checks it and lays out the public
     repository (README, profile, values, perspective, `CODEOWNERS`, a minimal `AGENTS.md`) and the
     private repository's README, each through a pull request.
   - **2f. A DevRoot for a new agent on an unused computer** (placeholder): scoped once 2a to 2e are
     done, together with who that DevRoot's Primary Agent is.

   *Done (2a to 2e):* `make agent` in `~/Claude/jefferson/` starts Jefferson, Jefferson can push to
   `agent/*` in both repositories and open pull requests, and the public repository's first
   contents are merged.
3. **Configuration.** The rest of the YAML work: a schema for `policy-council.yaml` (agents, kind,
   role, Primary Agent, modes, where each agent keeps its experience) and a Python loader with
   tests.
   *Done:* the launch target reads agents from the YAML file instead of from fixed paths.
4. **Modes.** Instructions for Build and Advise, how an agent enters and leaves each, and how that's
   recorded in the transcript.
   *Done:* the agent always states its mode, and changes are recorded.
5. **Transcripts in two places.** When an agent commits project work, it also commits the
   transcript to its private repository, from a local clone, on an `agent/*` branch with a pull
   request.
   *Done:* demonstrated with a real commit to each repository.
6. **Single-file install (MVP).** A new directory holding only `policy-council.md`, which points to
   the methodology's repository and makes Jefferson the Primary Agent, becomes a working council.
   *Done:* tested in a fresh directory.
7. **Release.** Tag policy-council `0.2.0`, and give Jefferson its own first version.

## Open

Where fetched repositories are kept, where settings that differ by computer live, and how an
agent's private repository is laid out are settled together when the work first needs them, likely
in step 5 or 6 (`FUTURE.md`). Until another process is adopted, transcripts are kept as they are
now. Steps 2 and 5 go only as far as they can without that question settled.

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
