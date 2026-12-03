---
name: devroot-permissions
description: Set a DevRoot's Primary Agent's privileges and guardrails to match the person's preferences, and check its GitHub repositories against them. Use when a DevRoot's bootstrap has just been verified, when a Primary Agent's session starts and `policy-council.yaml` has no `permissions:` entry, or when the person asks to change what the Primary Agent may do.
---

# DevRoot permissions

How a Learning Agent helps a person decide what a DevRoot's Primary Agent may do, and puts that in
place: the tools' settings in the DevRoot, the changes only the person can make outside it, and the
GitHub settings that back them up. Paths are relative to the DevRoot. Follow the steps in order, one
at a time, and skip any step whose result is already in place.

## When to offer it

- **After the bootstrap.** A Community Jefferson offers it once the person confirms that the Primary
  Agent's first session started without reporting a failure.
- **At a Primary Agent's session start,** when `make diagnose` passes and `policy-council.yaml` has
  no `permissions:` entry: the bootstrap ended before it was offered.
- **When the person asks** to change what the Primary Agent may do.

Offer it in a sentence or two, and accept "no" or "later". Don't offer it again once
`policy-council.yaml` records an outcome.

## Ground rules

- **The person decides.** Ask; never assume a preference. Say what each choice allows, and what it
  costs, in plain words.
- **Write only inside the DevRoot.** For anything outside it (the person's own tool settings, the
  agent's grant file, the GitHub App, GitHub's settings), tell the person exactly what to change,
  and let them change it.
- **Never read secrets.** Never read `.env` or `.env.local`, a private key or a token.
- **Some things are always denied,** whatever the preferences: force-pushing; pushing to `main`;
  merging, except the Primary Agent's own pull requests through `scripts/agent-gh` once a code owner
  approves them; changing git remotes or configuration; reading credentials, secrets, `.env` files
  or private keys; and changing GitHub's settings. Preferences can only widen what's allowed inside
  those limits.
- **Keep the tools equivalent.** Claude Code's and Mistral Vibe's settings allow and deny the same
  things.
- **Tool settings are guardrails; GitHub's rules are the boundary.** A tool's settings match the
  text of a command and can be worked around. GitHub enforces its rules whatever the agent runs.

## Steps

### 1. Preferences

Ask, in one message:

1. **How much may the agent do without asking?**
   - **Cautious:** read and edit files in the DevRoot. Everything else asks first.
   - **Standard:** also read-only commands, `git status`, `diff`, `log`, `add`, `commit`, `switch`,
     `fetch` and `pull`, pushing to `agent/*` branches, the project's `make` and test targets, and
     opening and viewing pull requests with `scripts/agent-gh`.
   - **Broad:** also fetching web pages, and adding packages with `uv`.

   Then ask whether to add or remove anything.
2. **Should the agent be kept from reading outside the DevRoot?** If so, it runs in a sandbox. The
   framework's scripts still need some paths outside it (step 3).
3. **Do you intend to grant the agent's GitHub App "Administration: Read-only"?** Point the person
   to `ADMINISTRATION-READ.md`, beside this file, for the trade-offs, and let them decide.

### 2. The DevRoot's settings

Read the DevRoot's `.claude/settings.json`, `.claude/settings.local.json` and `.vibe/config.toml`,
if they exist. Then write `.claude/settings.json` and `.vibe/config.toml` with:

- the allow rules for the chosen level, with the person's additions and removals;
- deny rules for everything that's always denied (above), so they hold even when the person's own
  settings don't load;
- the same rules in both files. If the framework's `make agent-config-check` can compare them, run
  it.

Leave `.claude/settings.local.json` alone unless the person asks: it's theirs. Show the person what
you wrote.

### 3. Outside the DevRoot

Ask the person, rather than looking:

- **Do you have a grant file,** `~/.config/policy-council/<agent>/claude-settings.json`? When it
  exists, `make agent` starts Claude Code without the person's own `~/.claude/settings.json`, so
  that file's denials don't apply. Anything the person wants kept from it goes in the grant file or
  the DevRoot's settings. See `.policy-council/adapters/claude-code.md`.
- **Does your own `~/.claude/settings.json` deny `git push`?** A deny there overrides every
  project's allow rules, so it stops the Primary Agent from pushing to `agent/*` branches unless
  there's a grant file.
- **For a sandbox,** give the settings that confine reads to the DevRoot, with exceptions for what
  the framework's scripts need: `uv`'s cache, the person's global git configuration, and the
  directory that holds the app's private key, for the scripts that read it. VERIFY the sandbox's
  setting names against Claude Code's current documentation, and say that Mistral Vibe has no
  documented equivalent yet.

Give each change as exact text for the person to paste, and wait until they say it's done.

### 4. Administration read

- **If the person intends to grant it,** guide them: on GitHub, your settings → Developer settings
  → GitHub Apps → the agent's app → Permissions & events → Repository permissions →
  Administration: "Read-only" → Save; then accept the updated permissions on the app's installation.
  Remind them never to grant "Read and write", which would let the agent loosen its own guardrails.
- **Either way, verify the grant matches the intent.** A new installation token lists the
  permissions it was given. If the app has Administration access the person didn't intend, or write
  access of any kind beyond contents and pull requests, say so, and offer to help remove it.

### 5. GitHub settings

Check the Primary Agent's public and private repositories against the recommendations in
`.policy-council/GITHUB-SETTINGS.md`, and against the person's preferences:

- **With Administration read,** read the rulesets, the repository settings and the Actions
  permissions yourself.
- **Without it,** give the person the read-only `gh api` commands from `GITHUB-SETTINGS.md`, with
  the repository's name in place of `dylrei/policy-council`, and read what they paste back. The
  bypass list is visible only to admins: ask the person to check it in the web interface.
- **`CODEOWNERS`** you can check in each clone.

Report each difference in plain words: the setting, what it is, what's recommended, and what it lets
the agent do. Where a repository is more permissive than the person intends, offer to help build the
guardrail: the ruleset, `CODEOWNERS`, or the app's access. The person applies GitHub's settings;
agents can't. Recommendations that don't fit a repository, such as a required `test` check in a
repository with no tests, or rulesets that GitHub's plan doesn't offer for a private repository, are
reported as not applicable, with the reason, rather than as failures.

### 6. Tests

If the Primary Agent's public repository has no tests configured, offer to add the framework's
`test` workflow, `.github/workflows/test.yml`, so that GitHub Actions shows what is and isn't
working. It runs `make test-gha`, so the repository needs that target and something for it to run.
Once it runs, offer to make the `test` check required, as `GITHUB-SETTINGS.md` recommends.

### 7. Record it

Add, or update, the `permissions:` entry in `policy-council.yaml`, e.g.

```yaml
permissions:
  status: configured   # or declined
  date: 2026-12-03
  level: standard
  sandbox: false
  administration_read: true
```

When the person declines in step 1, record `status: declined` and the date only. Then run
`make diagnose`, and tell the person what's now in place and what's left for them to do.
