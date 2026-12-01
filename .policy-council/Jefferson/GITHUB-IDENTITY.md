# Giving Jefferson its own GitHub identity

How to give Jefferson a GitHub identity separate from the owner's, so that GitHub itself can
enforce what Jefferson may do. The council plans to do this soon; until then it relies on the
agents' guardrails (PC-DES-0011). The settings to apply afterwards are in `../GITHUB-SETTINGS.md`.

## Why

Today, everything Jefferson does on GitHub is attributed to `@dylrei`: its pushes, and the pull
requests it opens. GitHub can't tell the two apart, so:

- anything `@dylrei` may do, Jefferson may do, including merging into `main`;
- `@dylrei` can't approve pull requests Jefferson opens, because GitHub sees them as their own, so
  `main` can't require the owner's approval without blocking all of Jefferson's work.

With its own identity, Jefferson gets write access but no right to bypass the rules on `main`.
`main` then requires `@dylrei`'s approval, which only the owner can give, and Jefferson's pull
requests can receive it.

## Choosing an identity

| | Machine user | GitHub App |
|---|---|---|
| What it is | A separate account used only for automation | An app installed on the repo |
| Shown as | `@<account>` | `@<app-name>[bot]` |
| Credentials | A fine-grained access token, renewed by hand | A key that mints short-lived tokens |
| Setup effort | Low | Higher: needs a small step to mint tokens |
| Cost | Free | Free |

**Recommended: a machine user.** It's simpler and works with ordinary `git` and `gh`. GitHub's terms
allow a person to control a machine account alongside their own, provided it's used only for
automation; check the current terms before creating it.

## Setting up a machine user

1. **Create the account.** Sign out, or use a private window, and create a GitHub account, e.g.
   `dylrei-jefferson`, with its own email address. Turn on two-factor authentication.
2. **Give it access.** As `@dylrei`, invite it as a collaborator on this repository with the
   **Write** role (Settings → Collaborators). Accept the invitation as the machine user. Don't add
   it to the `protect-main` bypass list.
3. **Create its token.** As the machine user: Settings → Developer settings → Personal access
   tokens → Fine-grained tokens. Resource owner `dylrei`, only this repository, with:
   - Contents: Read and write
   - Pull requests: Read and write
   - Metadata: Read-only

   Set an expiry and a reminder to renew it. Keep the token in a password manager. Never paste it
   into a chat with an agent.
4. **Point Jefferson at it.** This depends on where Jefferson runs; see the next section.
5. **Turn on GitHub's enforcement.** Add `.github/CODEOWNERS` with `* @dylrei` and switch the
   ruleset to the "With agent identities" column of `../GITHUB-SETTINGS.md`.
6. **Update the council's records.** Update the runtime context in `JEFFERSON.md` and record the
   change as a decision in `design/policy-council.md`.

## Pointing Jefferson at the new identity

### Claude Code on the owner's computer

- Authenticate `gh` as the machine user for Jefferson's sessions, e.g. by setting `GH_TOKEN` to its
  token in the environment that starts Claude Code, so the owner's own `gh` login is untouched.
- Let `git` push with the same token, e.g. through `gh auth setup-git` in that environment.
- Set the commit author for Jefferson's checkout to the machine user's name and its GitHub
  `noreply` email. Agents may not run `git config`, so the owner does this.

### Claude Code cloud sessions

Cloud sessions reach GitHub through the Claude GitHub App on behalf of the GitHub account connected
to the claude.ai account that runs the session. That's why Jefferson currently acts as `@dylrei`.
Two ways to change it, to be verified against Claude Code's current documentation:

- Run Jefferson's sessions from a claude.ai account whose GitHub connection is the machine user,
  with the Claude GitHub App given access to this repository.
- Or run Jefferson on the owner's computer for work that pushes, as above.

A saved credential in the cloud environment doesn't replace the GitHub connection for pushes, so
the first option is the likely route.

## Checking it worked

- A commit Jefferson pushes, and a pull request it opens, show the machine user as author.
- The pull request shows "Review required" until `@dylrei` approves it.
- Jefferson can't merge it, even through the API: GitHub refuses, not just Jefferson's settings.
