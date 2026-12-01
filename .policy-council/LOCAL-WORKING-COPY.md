# Local working copy

How to run agent sessions in a working copy on your own computer, so that uncommitted work and
unreleased transcripts stay on your machine instead of in a temporary cloud container. Running
an agent inside a local clone is the recommended way for it to change this repository
(PC-DES-0016). Each session gets its own git worktree (PC-DES-0017).

Cloud sessions still work as before, with no extra restrictions. But their uncommitted work and
unreleased transcripts exist only in the container, and are lost when it's reclaimed.

## Recommended layout

| What | Where |
|---|---|
| The clone | `~/code/policy-council` |
| One worktree per session | `~/code/policy-council-worktrees/<topic>` |
| A session's unreleased transcripts | `<worktree>/.policy-council/minutes/<agent>/.pending/` |
| A session's transcript file names | `YYYY-MM-DD-<github-user>--<topic>.md` |
| Shared settings (default agent, reflection delay) | `policy-council.env`, committed |
| Your own overrides of those settings | `.env` in each worktree, e.g. `REFLECTION_DELAY=7d` |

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
   `.policy-council/Jefferson/JEFFERSON.md`, are added to its instructions, and it waits for your
   first message. A tool's adapter says if it can't load them yet. To start as another agent, use
   `make <tool> AGENT=<name>`.
3. **Start talking.** The agent records `<session start=…>` and works from its profile.

Each session is independent: its own branch, its own uncommitted work and its own unreleased
transcripts. Two sessions never share a worktree.

## What lives where

| Thing | Where it lives |
|---|---|
| Uncommitted work | The session's worktree, on your computer |
| Unreleased transcripts | The worktree's `.pending/` folders, ignored by git |
| Committed and pushed work | The session's `agent/<topic>` branch on GitHub |
| Transcripts of work in a pull request | The session's `agent/<topic>` branch on GitHub |
| Other released transcripts | The `agent/<topic>-minutes` branch on GitHub |
| Merged work | `main`, after you merge the pull request |

When the agent runs on your computer, its pushes and GitHub requests use your local logins, so
GitHub records them as `@dylrei` (see `Jefferson/GITHUB-IDENTITY.md`).

## Ending a session and removing its worktree

A worktree's unreleased transcripts are deleted with it. Before removing one:

1. Release what's due: ask the agent to run `make minutes-release`, or run it yourself.
2. Keep anything not yet due: copy `.policy-council/minutes/*/.pending/` somewhere safe, or wait
   until it's due and release it.

Then, once the branch's pull request is merged or abandoned:

```bash
git -C ~/code/policy-council worktree remove ~/code/policy-council-worktrees/<topic>
```

## Moving a cloud session's state to a local worktree

A cloud session's uncommitted work and unreleased transcripts are only in its container. To keep
them:

- **Work:** ask the cloud session to commit and push it to its branch, then create the
  local worktree from that branch instead of `origin/main`:

  ```bash
  git -C ~/code/policy-council worktree add ~/code/policy-council-worktrees/<topic> <branch>
  ```

- **Unreleased transcripts:** ask the cloud session to show each `.pending/` file's contents, for
  example in a sidebar, and save them into the same path in the local worktree. They're not
  committed early this way.
