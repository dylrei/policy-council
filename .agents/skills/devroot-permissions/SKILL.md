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
- **The person's commands run in their own terminal.** Commands the person runs as themselves, such
  as `gh api`, go in their own terminal, not after `!` in the agent's session: `make agent` sets
  `GH_TOKEN` to a placeholder, so `gh` fails there (ADR-DES-0010). Give each command in a code
  block, and mention `/copy`, which copies it without the console's line wrapping. Put a long one in
  a short script in the agent's temporary folder instead.

## Steps

### 1. Preferences

Ask, in one message:

1. **How much may the agent do without asking?**
   - **Cautious:** read and edit files in the DevRoot. Everything else asks first.
   - **Standard:** also read-only commands, `git status`, `diff`, `log`, `add`, `commit`, `switch`,
     `fetch` and `pull`, pushing to `agent/*` branches, the project's `make` and test targets,
     opening and viewing pull requests with `scripts/agent-gh`, and `scripts/agent-gh api`, except
     its requests that merge (ADR-DES-0005).
   - **Broad:** also fetching web pages, and adding packages with `uv`.

   Then ask whether to add or remove anything.
2. **Should the agent be kept from reading outside the DevRoot?** If so, it runs in a sandbox. The
   framework's scripts still need some paths outside it (step 3). Say, when the person chooses
   Standard or Broad with a sandbox, that the agent's scripts make GitHub tokens inside the sandbox,
   so its shell commands can read the app's private key: the person trusts the agent not to. The
   alternative is to keep the key out of reach, which costs `scripts/agent-gh` and `git push`
   (ADR-DES-0006).
3. **Do you intend to grant the agent's GitHub App "Administration: Read-only"?** Point the person
   to `ADMINISTRATION-READ.md`, beside this file, for the trade-offs, and let them decide.

### 2. The DevRoot's settings

Read the DevRoot's `.claude/settings.json`, `.claude/settings.local.json` and `.vibe/config.toml`,
if they exist. Then write `.claude/settings.json` and `.vibe/config.toml` with:

- the allow rules for the chosen level, with the person's additions and removals;
- deny rules for everything that's always denied (above), so they hold even when the person's own
  settings don't load;
- the same rules in both files. Check them with the framework's parity check, run on the DevRoot's
  files: `make -C repos/framework agent-config-check DIR=../..` (ADR-DES-0008).

Leave `.claude/settings.local.json` alone unless the person asks: it's theirs. Show the person what
you wrote.

### 3. Outside the DevRoot

Ask the person, rather than looking:

- **Do you have a grant file,** `~/.config/policy-council/<agent>/claude-settings.json`? When it
  exists, `make agent` starts Claude Code without the person's own `~/.claude/settings.json`, so
  that file's denials don't apply. Anything the person wants kept from it goes in the grant file or
  the DevRoot's settings. See `.policy-council/adapters/claude-code.md`.
- **The Community Jefferson's grant file,**
  `~/.config/policy-council/jefferson-community/claude-settings.json`, which `make jefferson` and
  `make setup` pass, apart from the Primary Agent's (ADR-DES-0017). With a sandbox it's required:
  without it, the Community Jefferson has only the DevRoot's settings, which don't let its shell
  work. Its rights overlap the Primary Agent's as little as possible: it may change the DevRoot's
  settings and its transcripts, and never scripts or repositories. The person makes it with:
  - `sandbox.allowUnsandboxedCommands: false`, and `sandbox.filesystem.allowRead` for the DevRoot,
    by absolute path, and Claude Code's own files (`claude`, `~/.local/bin/claude`,
    `~/.local/share/claude/`), but never the folder holding the app's key;
  - `sandbox.filesystem.denyWrite` for `<DevRoot>/repos`, and `permissions.deny` for
    `Edit(//<DevRoot>/repos/**)`, since the sandbox binds only shell commands (an `Edit` rule
    covers every tool that edits files; `Write` and `NotebookEdit` rules never match); no
    `denyWrite` for `policy-council.yaml`, which it edits;
  - `sandbox.excludedCommands` and a `permissions.allow` `Bash(...)` rule for its one clone
    command, `/usr/bin/python3 -I repos/community/jefferson/skills/add-repo/clone_repo.py *`,
    which runs outside the sandbox, as the sandbox stops `git clone` (in Jefferson's design).
    It's safe only because the agent can't write the script.
- **Does your own `~/.claude/settings.json` deny `git push`?** A deny there overrides every
  project's allow rules, so it stops the Primary Agent from pushing to `agent/*` branches unless
  there's a grant file.
- **For a sandbox,** give the settings that confine reads to the DevRoot, with as few exceptions as
  possible (ADR-DES-0007). VERIFY the setting names against Claude Code's current documentation, and
  say that Mistral Vibe has no documented equivalent yet. What has worked:
  - In the DevRoot's `.claude/settings.json`: `sandbox.enabled: true`,
    `sandbox.failIfUnavailable: true`, `sandbox.filesystem.denyRead: ["~/"]` with `allowRead`
    naming the DevRoot by its absolute path (`"."` doesn't name it), and
    `sandbox.network.allowedDomains` for GitHub and PyPI.
  - In the grant file, when there is one: `sandbox.allowUnsandboxedCommands: false`, and every
    exception to `denyRead`, as `sandbox.filesystem.allowRead`. Settings passed with `--settings`
    make Claude Code ignore the DevRoot's `allowRead` entries under a path they deny. Also
    `sandbox.filesystem.denyWrite: ["<DevRoot>/policy-council.yaml"]`: the Primary Agent never
    edits the DevRoot's settings, and only it loads the grant file, so the Community Jefferson
    still can (ADR-DES-0014).
  - The exceptions: the folder holding the app's private key, which should hold nothing else (not
    the grant file), and `claude` itself, `~/.local/bin/claude` and `~/.local/share/claude/`, for
    `make diagnose`'s `tool` check. `uv` should be installed outside the home folder, e.g. with
    Homebrew, so it needs none.
  - No exceptions for `uv`'s and `pre-commit`'s caches, git's global configuration or `gh`'s
    configuration: when the sandbox is on, `make agent` points them into the DevRoot, and gives
    `gh` the system's certificate authorities (`UV_CACHE_DIR`, `PRE_COMMIT_HOME`,
    `GIT_CONFIG_GLOBAL`, `GH_CONFIG_DIR`, `SSL_CERT_FILE`).
  - No `Read(...)` deny for the key or its folder: Claude Code turns `Read` denies into sandbox
    denies too, which stops the scripts making tokens.
  - Don't combine `permissions.blockReadsOutsideWorkingDirectories` with `allowRead` exceptions:
    it blocks the DevRoot itself for shell commands.
  - Changes to `sandbox.filesystem` apply at once, in the running session; the rest at the next.
  - To cut permission prompts, the person may set `sandbox.autoAllowBashIfSandboxed: true` in the
    grant file: shell commands the sandbox contains run without asking, and deny rules still apply.

Give each change as exact text for the person to paste, and wait until they say it's done.

### 4. Administration read

- **If the person intends to grant it,** guide them: on GitHub, your settings → Developer settings
  → GitHub Apps → the agent's app → Permissions & events → Repository permissions →
  Administration: "Read-only" → Save; then accept the updated permissions on the app's installation.
  Remind them never to grant "Read and write", which would let the agent loosen its own guardrails.
- **Either way, verify the grant matches the intent.** The agent can't see it: its tokens are
  limited to contents and pull requests when they're made, and `gh api` with the person's login
  can't read a private app or its installations. Ask the person to open
  `https://github.com/settings/installations/<installation id>`, which shows the permissions they
  accepted and the repositories the app covers (ADR-DES-0009). Expected: Contents and Pull requests
  read and write, Metadata read, nothing else, and both of the Primary Agent's repositories. If the
  app has Administration access the person didn't intend, or write access of any kind beyond
  contents and pull requests, say so, and offer to help remove it.

### 5. GitHub settings

Check the Primary Agent's public and private repositories against the recommendations in
`.policy-council/GITHUB-SETTINGS.md`, and against the person's preferences:

- **With Administration read,** read the rulesets, the repository settings and the Actions
  permissions yourself.
- **Without it,** give the person one read-only command that covers both repositories, for their
  own terminal: for each, `gh api repos/<owner>/<repository>` (merge settings), `.../actions/
  permissions/workflow`, and each ruleset in full from `.../rulesets/<id>`, which includes the
  bypass list for an admin. Read what they paste back.
- **`CODEOWNERS`** you can check in each clone, on `main`: the private repository needs one too.
- **The `agent/**` ruleset** must be "Active", and must block force pushes without restricting
  deletions, or GitHub can't delete merged branches. The public repository's rulesets can be read
  without signing in, to confirm a change.

Report each difference in plain words: the setting, what it is, what's recommended, and what it lets
the agent do. Where a repository is more permissive than the person intends, offer to help build the
guardrail: the ruleset, `CODEOWNERS`, or the app's access. The person applies GitHub's settings;
agents can't. Recommendations that don't fit a repository, such as a required `test` check in a
repository with no tests, or rulesets that GitHub's plan doesn't offer for a private repository, are
reported as not applicable, with the reason, rather than as failures.

### 6. Tests

If the Primary Agent's public repository has no tests configured, offer to add the framework's
`test` workflow, `.github/workflows/test.yml`, so that GitHub Actions shows what is and isn't
working (ADR-DES-0011). It runs `make test-gha`, so the repository needs that target and something
for it to run:

- **The agent opens a pull request** with a `Makefile` whose `check` and `test-gha` run, as the
  framework's do, the design check, the pre-commit hooks and pytest; the framework's
  `.pre-commit-config.yaml` and the scripts it and the design check need,
  `scripts/design_check.py`, `scripts/md_line_length.py` and `scripts/agent_attribution.py`, copied
  unchanged; `pyproject.toml` with the framework's packages (`python-dotenv`, `pyyaml`, and
  `pre-commit`, `pytest` and `pytest-cov` for development) and its `uv.lock`; and, once the
  repository has active requirements, tests traced to them. Python code must pass ruff, which the
  agent can't run in a sandbox: keep code lines within 88 characters.
- **The person adds the workflow file.** GitHub refuses workflow files from an app without the
  "Workflows" permission. Recommend not granting it: with it, the agent could change the workflow
  behind the `test` check, a guardrail on its own work. Give the file's contents in the pull
  request's description. Merge the agent's pull request first, so the workflow has a target to run.

Once it runs, offer to make the `test` check required, as `GITHUB-SETTINGS.md` recommends. Pull
requests opened before it existed need updating from `main`, and may need fixing to pass it.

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
