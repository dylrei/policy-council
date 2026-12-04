---
name: dev-methodology
description: How to run design and development work in this repo step by step. Use when starting or carrying out a non-trivial task, starting or continuing a design project, adding or retiring requirements, making or recording decisions, reviewing work, comparing an independent attempt, or checking scope against an estimate.
---

# Development methodology

A step-wise way of working that keeps humans in charge of judgment and uses agents to accelerate,
check, and record the work. Repository rules in `AGENTS.md` (tooling, `make check`, safety) still
apply; this Skill adds *how* to work, not what's allowed.

## Interaction rules
- **Work step by step.** Do the step that was asked, report, then stop and wait for direction.
- **Questions are for understanding.** Answer them, then continue any pending work. A question
  never starts new work: if nothing is pending, answer and stop. Don't read a question as
  criticism or infer a correction from it. Corrections are specific and in the imperative.
- **"Suggest" means propose without editing.** "Update", "add", "adopt", or "create" means make
  the change.
- **"I want [X]" is a high-level sketch of X.** Ask numbered questions to clarify intent where
  necessary or advisable, and propose a plan for implementing it that follows this methodology.
  Make the changes only once the plan is adopted.
- **Clarify before acting** when intent is unclear: batch the questions, number them, and state
  any assumption you'd otherwise make.
- **Disclose choices.** When you decide something on the user's behalf, say what and why, briefly,
  so it can be overridden.
- **Edit only what was asked.** Keep the author's wording where it still works; treat files a
  person wrote as theirs.
- **Close every tool-using step with a "Work done" list:** files created or changed, and commands
  with side effects.

## Workflow
Scale it to the task: a one-line fix needs steps 1, 5, and 6; a design decision needs all of them.

1. **Frame.** State the goal, constraints, and what "done" means. Ask numbered questions for
   anything that would change the outcome.
2. **Decide and record.** Mark each decision *Agreed* or *Proposed*. Record significant ones
   where they'll be found (an ADR for architecture; the relevant doc otherwise). When a design
   project is active, also record each agreed design decision in its design file.
3. **Write the rubric first.** Define what "good" means before generating anything, so output is
   judged against a standard rather than accepted because it looks plausible.
4. **Respect "you-first."** If a person is attempting something first, don't read the target
   material or draft anything for it until they say they're done.
5. **Build the simplest thing that lets work proceed,** and say so in one line. Prefer
   vendor-neutral, canonical files with thin tool-specific adapters.
6. **Verify at the source.** Run `make check`. Settle factual questions with the code, tests,
   current docs, or a small experiment, not by confidence. Verify vendor and tool facts against
   current documentation, cite it, and flag where docs disagree or look stale.
7. **Review with a stopping rule.** Give at most three findings, ranked by impact on the stated
   goal. Park everything else in `FUTURE.md` instead of discussing it.
8. **Compare independently when it matters.** A session that has already seen the answer can't
   give a second opinion. Use a fresh session or subagent with only the inputs a real user would
   supply, keep other material unreachable (not just unmentioned), and check afterwards what it
   actually read.
9. **Record outcomes.** Update `FUTURE.md` with what was deferred, any decision record that
   changed, and the active design file. If the user keeps a learning log (e.g. a journal or
   key-points file), add to it.
10. **Check scope.** Track estimate vs. actual. Flag when a task passes 1.1× its estimate; that's
    a prompt to continue, re-scope, or park, not a deadline. Don't trim a plan to fit an estimate.

## Design projects
A design project is one Markdown file in `design/` that memorializes the design decisions agreed
for a feature or feature category. Its primary reader is a person who wasn't in the session; it
isn't agent-facing context, a decision workflow, or a replacement for ADRs.

- **Starting a session.** At the start of design or development work, ask whether to *continue*
  an existing design project, *create* a new one, or work *without* one. For "continue", list each
  `design/*.md` file with its summary paragraph.
  - **Continue:** read the whole design file, and its requirements file if there is one, before
    anything else.
  - **Create:** ask for the name, a prefix code, and a one-sentence summary. The user chooses the
    name; convert it to lowercase kebab-case (`design/<name>.md`, flat, no subdirectories). The
    prefix is 2-5 uppercase letters, unique across `design/`, and never changes once requirements
    use it. Create `design/` if it doesn't exist.
- **No project is active until the user chooses one.** Until then, read only the summary
  paragraphs needed to list the options; don't read further, review, raise issues in, or propose
  changes to any design or requirements file unless asked to change it. Opening, editing, or
  mentioning a file isn't a choice. A shorthand directive from `design/SHORTHAND.md` or
  `design/SHORTHAND-LOCAL.md` (e.g. "For Methodology") is a choice, and carries over until a
  different one is given.
- **One at a time.** One design project is active per session; switch only when asked.
- **Structure.** Sections may be empty.
  1. `# <Title>`, a `Prefix: <CODE>` line, then a one-sentence summary paragraph.
  2. **Scope:** what the design covers, and what it doesn't.
  3. **Requirements:** a pointer to the requirements file and the identifiers the decisions rely
     on. Requirement text lives only in the requirements file (see Requirements).
  4. **Use cases**, one `- **<ID>.** <Description>` list item each: only as many as the
     decisions need.
  5. **Decisions**, one `### <ID>. <Title>` heading each: what was decided, why, the
     alternatives considered and why they were rejected, and the requirements (by identifier,
     e.g. `DEV-REQ-0001`) and use cases behind it. Record only alternatives that were actually
     considered.
- **Decision and use case identifiers.** `{prefix}-DES-{serial}` for decisions (e.g.
  `DEV-DES-0001`) and `{prefix}-USE-{serial}` for use cases (e.g. `DEV-USE-0001`): one-based,
  zero-padded to four digits, with a separate sequence of each per design file. Identifiers are
  never reused. Refer to them by full identifier, in the same file and from others.
  6. **Open questions:** what's unresolved. When one is settled, record the answer as a decision,
     making sure its alternatives include any options the question listed, then remove the
     question. If only part is settled, remove that part and restate the rest. Update any text
     that refers to a removed question.
- **Only agreed decisions.** Write to the design file directly, but record a decision only once
  the user has agreed to it. Nothing under discussion goes in.
- **Write for a human reader.** Plain prose that makes sense to someone who wasn't there: what was
  decided and why. Not notes for an agent.
- **Keep the history.** Never remove or renumber an entry; the new entry says what it replaces.
  - **A wholly replaced decision** keeps its heading as it is. Add `*Superseded by <ID>.*` as its
    own paragraph, not struck through, and wrap every other paragraph of its body in
    strikethrough markers (`~~...~~`), one pair per paragraph; leave code blocks as they are.
    `make design-check` checks this.
  - **A partly replaced decision:** strike through only the replaced sentence or clause, and put
    the pointer after it, outside the strike, e.g. `~~old clause~~ (superseded by <ID>)`.
- **Keep it to design.** No task lists, progress notes, or implementation detail. Include code or
  diagrams only where they make a decision's logic clearer. Deferred work goes to `FUTURE.md`.

## Requirements
Formal requirements for a design project live in `requirements/<name>.md`, paired by name with
`design/<name>.md`. Design files refer to them only by identifier, so each requirement has one
canonical statement.

- **File layout.** `# <Title>: requirements`, the same `Prefix: <CODE>` line as the design file,
  a one-line summary, then one entry per requirement in identifier order.
- **Identifiers.** `{prefix}-REQ-{serial}`, e.g. `DEV-REQ-0001`: the serial is one-based and
  zero-padded to four digits, with a separate sequence per prefix. Identifiers are never reused.
- **Entry format:**
  ```
  ### DEV-REQ-0001
  **Status:** Active

  <Statement, with RFC 2119 keywords in capitals.>
  ```
  An optional *Rationale:* line may follow. A replacement adds *Supersedes:* with the identifier it
  replaces.
- **Retiring.** Never delete or renumber an entry. Change its status to
  `**Status:** Retired. Superseded by <ID>.` or `**Status:** Retired. Removed: <reason>.`
- **Humans decide.** Add or change a requirement only when the user asks or explicitly agrees;
  users may also edit the file by hand. If the conversation seems to add or change a requirement,
  offer to update the file, and make no change without that agreement.
- **Check.** `make design-check` (also run by `make check` and `make test-gha`) verifies prefixes;
  the format and sequence of requirement, decision and use case identifiers; status lines; that
  every referenced identifier exists; that no old-style `D-n` or `UC-n` labels remain; and the test
  tracing below.

### Traced tests
Every active requirement is traced by at least one test, marked
`@pytest.mark.requirement("<ID>")`. Tests for design file `design/<name>.md` live in
`tests/requirements/test_<name_in_snake_case>.py`, one test per requirement. `make design-check`
fails if a requirements file has active requirements and that test file doesn't exist.

- **Add the test with the requirement.** When a requirement is added (with the user's agreement),
  add its traced test in the same change.
- **Meaningful, or explicitly unimplemented.** Implement the test when it can check the behavior or
  configuration the requirement describes; a test that only checks that a file exists doesn't
  count. If the feature isn't implemented yet, or it isn't clear how to test the requirement, write
  the test as:
  ```python
  @pytest.mark.requirement("DEV-REQ-0003")
  @pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented")
  def test_dev_req_0003_<short_name>():
      raise NotImplementedError("<what a real test would need to do>")
  ```
- **What each gate does with it.** `make test` and `make check` report it as an expected failure
  and pass. `make test-gha` (the CI gate) runs with `--runxfail`, so it fails until the test is
  implemented or deliberately marked `skip`, except on a pull request into a branch other than
  `main`, where it reports an expected failure. When the test is implemented and passes,
  `strict=True` fails it until the `xfail` marker is removed.
- **Use `xfail` only for unimplemented requirement tests.** `--runxfail` applies to every xfail
  test, so mark any other known failure `skip`, with a reason.
- **Retiring.** When a requirement is retired, move its test to the replacing requirement or remove
  the test function. `make design-check` fails on a test that traces to a retired or unknown
  identifier, and on an active requirement with no test; skipped, failing and xfail tests all
  count as traces.

## Bootstrapping from, and updating with, the project template
Projects start from, or pull updates from, a shared template repository. Git does the merging;
humans own the remote and the final decisions.

- **New project:** create it from the template ("Use this template" on GitHub), then set up and
  verify it, and fill in the placeholder sections of `AGENTS.md`.
- **Existing project, first merge:**
  1. Start from a clean working tree on a dedicated branch.
  2. A human adds the template as a temporary remote named `template` and fetches it. (Agents
     can't change remotes; that's deliberate.)
  3. Merge without committing: `git merge --no-commit --allow-unrelated-histories template/main`.
  4. **Review the additions, not just the conflicts.** Files that exist only in the template are
     added silently. Check `git status` and `git diff --cached --stat`, resolve conflicts, and
     `git rm` any template file the project doesn't want; the recorded deletion keeps it out of
     later merges.
  5. Resolve dependency conflicts semantically: merge `pyproject.toml`, keep the project's
     `uv.lock`, then regenerate it with `uv lock` (never hand-merge a lock file).
  6. Adjust template assumptions that don't fit (e.g. the `src/` layout in coverage and pytest
     settings), commit the merge, then verify setup and fill in `AGENTS.md`.
- **Later updates:** re-add the remote if needed, fetch, and `git merge --no-commit template/main`
  (no `--allow-unrelated-histories` after the first merge), then review as in step 4.
- An agent may prepare, preview, and review these merges, and must ask before running the merge
  itself. It reports every file added, changed, or removed.
- **Sending changes back:** a person runs `make export-and-push-template-changes`. It pushes the
  project's committed changes to included manifest files, and any excluded file the template
  doesn't have yet, to a new template branch, based on the template version last merged, after
  asking for a commit title: a number picks one of the listed
  local commit subjects, or the person types one. Agents never run it.
- **Drafting the export title:** when a person is about to export, an agent may run
  `make export-template-changes-preview`, which never commits or pushes. From its diff summary,
  title choices and message body, the agent proposes a title that states the export's purpose or
  outcome (see "Commit messages"), recommends a listed choice if one already does, and offers the
  title in a form the person can paste at the prompt.

## Grounding rules
- Ground claims in what the evidence actually shows. A test's name says what it's meant to
  verify; only its assertions show what it does verify.
- Context has a source and an age. Know what's in the context (which files, which versions)
  before trusting a result.
- An AI reviewer never runs out of findings; the stopping rule in step 7 is what ends a review.

## Files and changes
- `TEMPLATE-MANIFEST.md` lists the template's files, so target repos can tell template files from
  local ones. Change it only while the "For Methodology" design project is active: then add, move
  or remove a file's entry in the same change as the file, with a brief purpose, as included
  (relates to agents and agent behavior) or excluded (removed or replaced downstream). Otherwise,
  don't change it, even when adding or removing files.
- Everything in the repo must have a known purpose. Remove something only when it's redundant
  with high confidence (verified behavior, not unofficial reports); when in doubt, keep it explicit
  and record what needs verifying in `FUTURE.md`. No placeholder files, except where one is the
  only way to keep a required empty directory in git.
- Never delete: move unwanted files to `_to_delete/` (outside the repo where possible) and say so.
  Keep a backup before rewriting a file.
- Keep tool permissions equivalent across agent tools; `make agent-config-check` verifies this.
- Wrap Markdown at 100 characters; frontmatter and lines containing a URL are exempt. The
  `markdown-line-length` pre-commit hook checks this. In specs and requirements, use RFC 2119/8174
  keywords in capitals when a rule is binding; every requirement statement needs at least one, and
  `make design-check` checks that.
- **Commit messages.** A commit subject or pull request title states the purpose or outcome of
  the change, not its mechanics or the files it touched: "Allow agents to use `git rev-parse`",
  not "Change settings files". The body, if any, says briefly why it matters. Leave out elapsed
  time, time used and estimates, even when the commit updates a plan's progress. Local subjects
  become the title choices when changes are exported to the template, so this matters downstream
  too.
- **Proposing a commit.** Show the proposed message, and also copy it to the clipboard (e.g.
  `pbcopy` on macOS) as a complete command the person can paste at a shell prompt:
  `git add -A && git commit -F - <<'EOF'`, then the message, then `EOF`. The quoted `'EOF'` keeps
  backticks and `$` in the message from being expanded. Use `git add -A` only when every change
  in the working tree belongs to the commit; otherwise name the files to add.
- **A requested change includes its formatting.** When asked to change a file, apply every
  formatting rule that covers it (e.g. Markdown line length, `ruff format`), whether or not a
  design project is active or the file belongs to one. A request to change a file is direction
  enough to edit it.

## Safety and cost
- Real boundaries live at the credential (e.g. read-only keys); agent settings are guardrails.
- Follow the restrictions in `AGENTS.md` (pushing only as it allows; no remote or config changes,
  or credential reads unless explicitly asked in the current session).
- Ask before actions that spend money or can't be undone. For API usage, estimate first and ask
  before each $10 increment.
