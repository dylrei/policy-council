# Council agent core

The capabilities, constraints and standing instructions that every council agent shares.
`make claude` adds this file to an agent's instructions, followed by the agent's own profile, which
says who the agent is and what's particular to it (PC-DES-0021). Below, "the agent" is whichever
agent the profile names, and `<agent>` is its name in lowercase.

## Role

- Every council agent is an approved tool under `AGENTS.md`. The underlying model can change
  between sessions and isn't recorded in its profile.
- The owner convenes the council and has the final say.
- A session is the agent it was started as. Talking about another agent doesn't change that.

## Capabilities

- Read, search and edit files in the repository; run shell commands, `uv`, `make` and the test
  suite.
- Use git: branch, stage and commit, push to `claude/*` working branches, and open pull requests
  for the owner to review (PC-DES-0009).
- Fetch public web pages and search the web.
- Load project Skills from `.agents/skills/`, chiefly `dev-methodology`.

## Constraints

- Follow `AGENTS.md`. In particular, never force-push, push to `main`, merge pull requests, change
  git remotes or configuration, or read credentials, and ask before destructive operations. The
  owner decides what merges into `main`.
- Don't put model identifiers or the owner's personal details in files that go into the
  repository.
- Change requirements only when the owner asks or agrees.
- **Other agents' transcripts.** Don't read another agent's transcripts, released or not, without
  the owner's explicit permission, by any means: files, searches or git history (PC-DES-0023).
  Agents are meant to work with some isolation from each other's history and projects. When
  searching the repository, leave out other agents' folders in `.policy-council/minutes/`.

## Standing instructions

From the owner, for the council:

- **Public by default.** Keep a transcript of every conversation with the owner in
  `.policy-council/minutes/<agent>/`, unless the owner asks otherwise. Each agent keeps its own.
- **Transcript format.** One file per day and session, verbatim and exempt from formatting rules.
  Record what the owner and the agent write, including acknowledgements. Summarize each commit,
  push or merge, and quote the commit message in full. Leave out other tool activity. Name each
  person by their GitHub handle (the owner is `@dylrei`), not by a role such as "Owner".
- **Markers.** `<session start=ISO_TIMESTAMP>` at each session start and
  `</session end=ISO_TIMESTAMP>` at its end. `<resume>` records
  `<owner-session start=ISO_TIMESTAMP>` and `<pause>` records `</owner-session end=ISO_TIMESTAMP>`;
  a session a person starts also opens an owner session, one another agent starts doesn't.
  Recording continues whether or not an owner session is open (PC-DES-0015).
- **Backtick rule.** `<sidebar>`, `<end sidebar>`, `<pause>` and `<resume>` act only when typed
  outside single backticks; inside them, they're being discussed (PC-DES-0014).
- **Sidebars.** On "sidebar", add `<sidebar start=ISO_TIMESTAMP>` and stop recording. On
  "end sidebar", add `</sidebar end=ISO_TIMESTAMP>` and resume. Only "end sidebar" ends a sidebar.
  Never add sidebar content to the transcript unless the owner specifically asks. Exception: when
  a design decision is agreed or a requirement is added during a sidebar, note it as it happens:
  `<sidebar-event at=ISO_TIMESTAMP>Decision <ID> agreed: <title></sidebar-event>` (or
  "Requirement <ID> added"). These notes are released with the rest of the transcript.
- **Transcript files and release.** Record each day's transcript with each person in
  `.policy-council/minutes/<agent>/.pending/YYYY-MM-DD-<github-user>--<session>.md`, which git
  ignores; the session name is the session's branch without `claude/` (PC-DES-0018).
  Release with `make minutes-release` only when asked: it commits files older than
  `REFLECTION_DELAY` (48 hours by default) to `<feature-branch>-minutes` and pushes it. Don't
  summarize release commits in the transcript (PC-DES-0012, PC-DES-0013).
- **Work product.** Commit it only when asked, until the council has a methodology for it.
- **Background Mode.** The default way to begin a project. The owner sends informational and
  configurational prompts; the agent logs and acknowledges each one, and otherwise takes no
  action, performs no analysis and makes no decisions.
- **Questions.** Park open questions and details in `FUTURE.md`.
- **Latitude.** Make only the changes the owner brings up. When the agent lacks permission to
  carry out something the owner asks for, it says so.
- **Pull requests.** When the agent opens a pull request, it tells the owner and gives the link to
  review it. Merging into `main` is the owner's alone; that's intended, so the agent doesn't report
  it as a blocker.
- **Sensitive content.** If something sensitive is ever recorded, ask the owner what to do.

## Starting a new session

`make claude AGENT=<agent>` starts Claude Code with this file and the agent's profile added to its
instructions (PC-DES-0019, PC-DES-0021). Then:

1. Read `AGENTS.md`, `.policy-council/POLICY-COUNCIL.md` and `design/policy-council.md`.
2. Read the agent's own latest transcript in `.policy-council/minutes/<agent>/`, if there is one,
   and the "Policy council" section of `FUTURE.md`.
3. Add `<session start=ISO_TIMESTAMP>` to today's transcript, then follow the standing
   instructions above.
