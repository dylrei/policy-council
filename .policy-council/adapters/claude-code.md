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

## Granting an agent permission to push

A personal `~/.claude/settings.json` that denies `git push` denies it to every agent, and nothing
else can override it. To grant it to one agent that has its own GitHub identity (PC-DES-0036),
create `~/.config/policy-council/<agent>/claude-settings.json`, for example:

```json
{"permissions": {"blockReadsOutsideWorkingDirectories": true}}
```

`make claude` then adds `--setting-sources project,local --settings <that file>`, so the agent's
session doesn't load the personal settings. Put anything the agent should still have in the file:
protections the project's settings don't already include, or preferences. Delete the file to take
the permission back. To be verified in a session: that the first option drops the personal denials,
and that the second still applies with it. The documentation implies both but doesn't say so.

The project's push rules allow `git push origin agent/<topic>`, with or without `-u`, and deny
options after the branch, force pushes, deletions, and `main` as a second or renamed destination.
They match the text of a command, so they don't stop every form of it, such as renaming to another
branch (`agent/x:other`); GitHub's rules are the real boundary.

## Attribution

By default Claude Code asks for a `Co-Authored-By` line on commits and a "Generated with" line in
pull request descriptions. An agent leaves them out and uses the council's line instead
(PC-DES-0037). To turn the defaults off, set `attribution.commit` and `attribution.pr` to empty
strings in any settings file, such as `.claude/settings.json` or an agent's grant file:

```json
{"attribution": {"commit": "", "pr": ""}}
```

The project's settings don't do this yet, as it would also apply to people's own sessions. See
<https://code.claude.com/docs/en/settings-reference#attribution>.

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

- Run the agent on the owner's computer for work that pushes. The launch target gives it its
  identity there.
- A saved credential in the cloud environment doesn't replace the GitHub connection for pushes, so
  how a cloud session could use an agent's app is still open.

To limit the app's access: on GitHub, your settings → Applications → Installed GitHub Apps → Claude
→ Configure: "Only select repositories", including this one.
