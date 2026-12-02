# Giving Jefferson its own GitHub identity

How to give Jefferson a GitHub identity separate from the owner's, so that GitHub itself can tell
the two apart (PC-DES-0034, PC-DES-0035). The same steps work for another agent, with its name in
place of Jefferson's. The repository settings are in `../GITHUB-SETTINGS.md`.

## Why

Without it, everything Jefferson does on GitHub is attributed to `@dylrei`, so anything `@dylrei`
may do, Jefferson may do, and `@dylrei` can't approve the pull requests Jefferson opens. With it,
Jefferson can write to the repository but has no right to bypass the rules on `main`.

## Setting it up

1. **Create a GitHub App.** Your GitHub settings → Developer settings → GitHub Apps → New GitHub
   App.
   - Name: e.g. `jefferson-policy-council`. Nobody else may have it, as an app or an account.
     Homepage URL: this repository's.
   - Webhook: turn off "Active".
   - Repository permissions: **Contents** and **Pull requests** read and write; Metadata read-only.
     Nothing else, in particular not Administration or Workflows.
   - Where it can be installed: only on this account.
2. **Generate a private key** on the app's page. Keep it outside the repository, readable only by
   you. Never paste it into a chat with an agent.

   ```bash
   mkdir -p ~/.config/policy-council/jefferson
   ```

   ```bash
   mv ~/Downloads/YOUR-KEY.private-key.pem ~/.config/policy-council/jefferson/github-app.pem
   ```

   ```bash
   chmod 600 ~/.config/policy-council/jefferson/github-app.pem
   ```

3. **Install the app** (the app's page → Install App), choosing "Only select repositories" and this
   repository.
4. **Collect its identifiers.** None of them is secret.
   - App ID: on the app's page.
   - Installation ID: the number at the end of the address of the installation's page.
   - User ID of its bot account:

     ```bash
     gh api '/users/jefferson-policy-council[bot]' --jq .id
     ```

5. **Add them** in `.policy-council/jefferson/github-app.env`, committed with the repository:

   ```
   GITHUB_APP_ID=
   GITHUB_APP_INSTALLATION_ID=
   GITHUB_APP_LOGIN=jefferson-policy-council[bot]
   GITHUB_APP_USER_ID=
   GITHUB_REPOSITORY=dylrei/policy-council
   ```

To let Jefferson push, if your own tool settings deny it, also follow "Granting an agent permission
to push" in the tool's adapter (PC-DES-0036).

From then on the launch targets use it, and stop with an error if the key is missing. Check with
`make agent-identity AGENT=jefferson`.

## How it works

A launch target sets the identity in the session's environment, so your own `git` and `gh` settings
don't change.

- **Commits** are authored by the app's bot account.
- **`git`** gets a new token from `scripts/agent_identity.py` each time it needs one. Other
  credential helpers are dropped, and GitHub's SSH addresses become HTTPS.
- **`gh`:** agents use `scripts/agent-gh`, which runs `gh` with a new token and only for certain
  pull request commands. Only the Primary Agent may merge with it, and only its own pull requests
  once a code owner approves them (PC-DES-0042). Plain `gh` gets a token that doesn't work, so it
  fails instead of using your login.
- **Tokens** last an hour and reach only this repository's contents and pull requests.

**Limits:** on your computer Jefferson still runs as your system user, so guardrails, not GitHub,
keep it from your own login. Cloud sessions don't use this identity yet; see the tool's adapter in
`../adapters/`.

## Checking it worked

In a session started as Jefferson:

- A commit Jefferson pushes, and a pull request it opens, show the app as author.
- The pull request shows "Review required" until `@dylrei` approves it, and the app can't merge it
  before then. After the approval, the Primary Agent can merge it.
- A push that changes `.github/workflows/` is refused.

Only then turn on the "With agent identities" settings in `../GITHUB-SETTINGS.md`. The code owners
are in `CODEOWNERS`, at the repository root.

For Jefferson these were checked on 2026-12-01 with pull request #14, except that the app didn't
try merging, since agents may not.
