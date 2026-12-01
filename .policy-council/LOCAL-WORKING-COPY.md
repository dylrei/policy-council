# Local working copy

How to run agent sessions in a working copy on your own computer, so that uncommitted work,
including transcripts, stays on your machine instead of in a temporary cloud container. Running an
agent inside a local clone is the recommended way for it to change this repository (PC-DES-0016).
Each session gets its own git worktree (PC-DES-0017).

Cloud sessions still work as before, with no extra restrictions. But their uncommitted work,
including transcripts, exists only in the container, and is lost when it's reclaimed.

## Recommended layout

| What | Where |
|---|---|
| The clone | `~/code/policy-council` |
| One worktree per session | `~/code/policy-council-worktrees/<topic>` |
| Transcripts | `<worktree>/.policy-council/minutes/<agent>/` |
| Transcript file names | `YYYY-MM-DD-<github-user>--<PREFIX>.md`, with the project's prefix |
| Shared settings, such as the default agent | `policy-council.env`, committed |
| Your own overrides of those settings | `.env` in each worktree, e.g. `AGENT=hamilton` |

Keep the worktrees next to the clone, not inside it, so tools that scan the clone don't pick them
up. Any other parent folder works too.

## Setting up the clone (once)

You need `git`, [`uv`](https://docs.astral.sh/uv/) and a tool approved in `AGENTS.md` installed.
Check the tool's adapter in `adapters/` for anything else it needs.

```bash
git clone https://github.com/dylrei/policy-council ~/code/policy-council
```

```bash
cd ~/code/policy-council && make install
```

## Starting a session

1. **Create a worktree on a new branch from the latest `main`.** Pick a short topic name:

   ```bash
   git -C ~/code/policy-council fetch origin
   ```

   ```bash
   git -C ~/code/policy-council worktree add -b agent/<topic> \
     ~/code/policy-council-worktrees/<topic> origin/main
   ```

2. **Set it up and start an agent in it,** with `make <tool>`, e.g. `make claude` or `make vibe`:

   ```bash
   cd ~/code/policy-council-worktrees/<topic> && make install && make <tool>
   ```

   The launch target checks the agents' permission settings, then starts the tool as Jefferson:
   the council agents' shared core, `.policy-council/CORE.md`, and Jefferson's profile,
   `.policy-council/jefferson/JEFFERSON.md`, are added to its instructions, and it waits for your
   first message. A tool's adapter says if it can't load them yet. To start as another agent, use
   `make <tool> AGENT=<name>`.
3. **Start talking.** The agent records `<session start=…>` and works from its profile.

Each session is independent, with its own branch and its own uncommitted work. Two sessions never
share a worktree. Sessions working on the same project on the same day write a transcript of the
same name, so stack their pull requests (PC-DES-0030).

## What lives where

| Thing | Where it lives |
|---|---|
| Uncommitted work and transcripts | The session's worktree, on your computer |
| Committed and pushed work and transcripts | The session's `agent/<topic>` branch on GitHub |
| Merged work | `main`, after you merge the pull request |

An agent with its own GitHub identity, such as Jefferson, pushes and opens pull requests as its own
app when it's started with a launch target (`jefferson/GITHUB-IDENTITY.md`). Any other agent on your
computer uses your local logins, so GitHub records its actions as `@dylrei`.

## Ending a session and removing its worktree

A worktree's uncommitted work and transcripts are deleted with it, so ask the agent to commit them
first. Then, once the branch's pull request is merged or abandoned:

```bash
git -C ~/code/policy-council worktree remove ~/code/policy-council-worktrees/<topic>
```

## Moving a cloud session's state to a local worktree

A cloud session's uncommitted work and transcripts are only in its container. To keep them, ask the
cloud session to commit and push them to its branch, then create the local worktree from that branch
instead of `origin/main`:

```bash
git -C ~/code/policy-council worktree add ~/code/policy-council-worktrees/<topic> <branch>
```
