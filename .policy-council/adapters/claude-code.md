# Adapter: Claude Code

What council agents need to know to run in Claude Code. It holds only facts about the tool; it
doesn't define any agent or council rule (PC-DES-0024).

## Starting an agent

`make claude AGENT=<name>` adds `.policy-council/CORE.md` and the agent's profile to Claude Code's
system prompt with `--append-system-prompt`, then waits for input. `make -n claude` shows the
command. In a session that wasn't started this way, such as a cloud session, read both files.

## Instructions, Skills and permissions

- Claude Code reads `CLAUDE.md`, which imports `AGENTS.md`.
- It finds project Skills through `.claude/skills`, a symbolic link to `.agents/skills/`. On
  Windows, turn on Developer Mode or set `core.symlinks=true` before cloning, or it won't find them.
- Project permissions are in `.claude/settings.json`. A person's own `~/.claude/settings.json` also
  applies on their computer, and a deny rule there overrides the project's allow rules: one that
  denies `git push` stops an agent from pushing.

## Other agents' transcripts

`make claude` passes `--disallowedTools` with a `Read` rule for each other agent's transcript
folder, in any working copy (PC-DES-0023). As documented, the denial covers Claude Code's file tools
and the file commands it recognizes, such as `cat`. It doesn't cover a command that reads files
without naming them, such as `grep -r`, or scripts or git history; the rule in `CORE.md` covers
those.

## Additional capabilities

- Publish pages and documents to the owner's claude.ai account, private by default.
- Message, create and schedule other Claude Code sessions, and set reminders.
- Suggest separate follow-up tasks to the owner as task cards.

## Cloud sessions

A cloud session clones the repository into a temporary container; anything not pushed is lost when
the container is reclaimed. It reaches GitHub through the Claude GitHub App, on behalf of the GitHub
account connected to the claude.ai account that runs the session. That's why an agent there acts as
`@dylrei`.

To give an agent its own GitHub identity there (`../jefferson/GITHUB-IDENTITY.md`), to be verified
against Claude Code's current documentation:

- Run its sessions from a claude.ai account whose GitHub connection is the machine user, with the
  Claude GitHub App given access to this repository.
- Or run the agent on the owner's computer for work that pushes.

A saved credential in the cloud environment doesn't replace the GitHub connection for pushes, so the
first option is the likely route.

To limit the app's access: on GitHub, your settings → Applications → Installed GitHub Apps → Claude
→ Configure: "Only select repositories", including this one.
