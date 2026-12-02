# Setting up a DevRoot

How a person and Jefferson set up a DevRoot for a Learning Agent: the root directory for all of the
agent's work on one computer, its own development included (LA-DES-0010). Jefferson asks the
questions, runs the setup, and guides the person through the steps only they can do. The settings
are described in `design/learning-agents.md` (LA-DES-0011 to LA-DES-0013).

## The sequence

1. The person clones `dylrei/policy-council`, starts a session as Jefferson in it
   (`make claude AGENT=jefferson`), and says they want to set up a DevRoot.
2. Jefferson asks the questions below, and works out what's already in place.
3. The person does whatever is still needed from "What the person does".
4. Jefferson asks for permission to work in `DEV_ROOT` (below).
5. Jefferson runs `make devroot`, and the person fills in `.env.local`.
6. The person starts a new session in `DEV_ROOT` with `make agent`, and works from there.

## What Jefferson asks

1. **The agent's name**, e.g. `jefferson`.
2. **The public repository's URL**, e.g. `https://github.com/dylrei/jefferson`. It holds the
   agent's profile, values and perspective, and never transcripts (LA-REQ-0002).
3. **The private repository's URL**, e.g. `https://github.com/dylrei/jefferson-private`. It holds
   the agent's transcripts.
4. **`DEV_ROOT`**, the local directory, e.g. `~/Claude/jefferson/`.
5. **The agent's GitHub App:** does the agent already have one on the account that owns the
   repositories, and is it installed on both? If so, its app ID, installation ID, bot login and
   bot user ID. None of these is secret. For an agent that already has a
   `.policy-council/<agent>/github-app.env` in policy-council, they're read from there.
6. **The framework**, if it isn't `https://github.com/dylrei/policy-council`.

## What the person does

Only the person can do these. Jefferson says which are needed, and never asks for the private key
or its contents.

1. **Create the repositories** on GitHub, empty: no README, licence or `.gitignore`, so that the
   agent's first pull requests set them up.
2. **Create the agent's GitHub App**, if it has none on this account, as in `GITHUB-IDENTITY.md`:
   contents and pull requests read and write, metadata read-only, no webhook, installable only on
   this account. Each agent that GitHub must tell apart has its own app (LA-DES-0013).
3. **Install the app** on the public and private repositories: the app's page → Install App →
   configure → select repositories.
4. **Keep the private key outside the repositories**, readable only by its owner, e.g.
   `~/.config/policy-council/<agent>/github-app.pem` with `chmod 600`.
5. **Fill in `.env.local`** after the first run of `make devroot` (step 5 of the sequence).

## Permission to work in `DEV_ROOT`

`DEV_ROOT` is outside the clone the session runs in, so Jefferson asks the person to allow it. In
Claude Code, the person runs `/add-dir <DEV_ROOT>` in the session, or approves the first change
there when asked. Check the tool's adapter in `adapters/` for others.

## Running the setup

Jefferson runs, from the policy-council clone:

```bash
make devroot DEVROOT_ARGS="--agent <agent> --public <url> --private <url> --dev-root <DEV_ROOT>"
```

with `--app-id`, `--installation-id`, `--login` and `--user-id` as well where they aren't known
already. It writes the DevRoot's files, then clones the framework and the public repository. The
first time, the private repository can't be cloned yet, because the key's path isn't set; the
command says so and leaves everything else in place. Then:

1. The person copies `.env.local.example` to `.env.local` in `DEV_ROOT`, and sets the variable it
   names, e.g. `DYLREI_JEFFERSON_GITHUB_APP_KEY`, to the key's path. Jefferson doesn't read or
   write `.env.local`.
2. Jefferson runs `make devroot` again with the same arguments. Existing files and clones are kept,
   and the private repository is cloned. `--force` rewrites the files, never the clones.

## Checking it worked

In a new terminal, the person runs `make agent` in `DEV_ROOT`. Then:

- The session starts as the agent, with its profile: from `repos/public/PROFILE.md` once that's
  merged, and from the framework until then.
- A commit the agent pushes to an `agent/*` branch of `repos/public` or `repos/private`, and a pull
  request it opens with `repos/framework/scripts/agent-gh pr create`, show the app's bot as author.
- `make agent` stops before starting the tool if the key's variable isn't set, or the key is
  readable by others, and says which.

## What goes where

| Path | Contents |
|---|---|
| `AGENTS.md`, `CLAUDE.md` | Instructions for agents in the DevRoot |
| `policy-council.md` | The council's intent, including its Primary Agent (LA-DES-0012) |
| `policy-council.yaml` | Settings for scripts, never secrets (LA-DES-0011, LA-DES-0013) |
| `.env.local.example` | The variables `.env.local` sets |
| `.env.local` | Their values, and local defaults such as `TOOL`; never committed |
| `.gitignore` | Keeps `.env.local` and `repos/` out of git, if `DEV_ROOT` becomes a repository |
| `Makefile` | `make agent` |
| `repos/public`, `repos/private`, `repos/framework` | The clones (LA-REQ-0008) |
