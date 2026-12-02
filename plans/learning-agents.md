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
2. **Jefferson's repositories.** The owner creates `dylrei/jefferson` and
   `dylrei/jefferson-private` and installs Jefferson's GitHub App on both. Jefferson lays out the
   public repository (profile, values, perspective) and the private repository's transcript layout.
   *Done:* both exist, Jefferson can push to `agent/*` in each, and the public repository has its
   first version.
3. **Configuration.** A schema for `policy-council.yaml` (agents, kind, role, Primary Agent, modes,
   where each agent keeps its experience) and a Python loader with tests.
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

- [ ] Step 1
- [ ] Step 2
- [ ] Step 3
- [ ] Step 4
- [ ] Step 5
- [ ] Step 6
- [ ] Step 7
