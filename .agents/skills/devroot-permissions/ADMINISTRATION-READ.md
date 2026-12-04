# Administration read: the trade-offs

Whether to grant a Primary Agent's GitHub App the repository permission "Administration:
Read-only". The `devroot-permissions` skill asks the person whether they intend to grant it, and
then checks that the app matches their intent. This page is for the person deciding.

## What it is

A GitHub App has repository permissions, each set to no access, read-only, or read and write. A
Primary Agent's app needs only "Contents" and "Pull requests", both read and write, to commit, push
and open pull requests. "Administration: Read-only" adds reading a repository's settings: its
rulesets and branch protection, its merge and branch options, and its Actions permissions. Depending
on GitHub's current definition, it may also cover collaborators and invitations, deploy keys (their
public halves) and security settings. It can't change any of them.

## Granting it

**What you gain:**

- **The agent can check its own guardrails.** It can compare each repository with
  `.policy-council/GITHUB-SETTINGS.md` and your preferences, and tell you when a setting is more
  permissive than you intend, without you running commands.
- **Drift gets caught.** It can check again later, e.g. when a session starts, so a setting changed
  by accident doesn't go unnoticed.
- **Fewer steps for you.** You don't need the `gh` CLI or to copy output into the conversation.

**What it costs:**

- **It covers every repository the app is installed on.** Permissions belong to the app, not to a
  repository. If the app is also installed on the framework, or on any other repository, the agent
  can read those settings too. The framework's scripts can ask for tokens limited to the agent's own
  repositories, but that limit is the scripts', not GitHub's: anything that can read the app's
  private key can ask for more. Agents are denied reading the key; a sandbox enforces it.
- **It shows where protection is weak.** Knowing the rulesets, and which rules have exceptions,
  tells an agent where the gaps are. A well-behaved agent doesn't use that. One misled by a prompt
  injection would know where to look.
- **A leaked key exposes more.** Anyone with the app's private key could read the settings of every
  repository the app is installed on. They can't change them with this permission alone.
- **It's one step from write.** "Administration: Read and write" would let an agent remove
  rulesets, add itself to a bypass list or change merge rules: loosen its own boundary. Never grant
  it to an agent's app. Every change to an app's permissions needs you to accept it on the
  installation, so it can't be added silently.

## Not granting it

**What you gain:**

- **The least privilege.** The agent's app can do only what its work needs.
- **Settings stay out of an agent's view,** in every repository the app is installed on.

**What it costs:**

- **You check the settings.** The skill gives you read-only `gh api` commands to run with your own
  login, or steps in the web interface, and reads what you report. That's a few minutes each time.
- **Drift may go unnoticed** until you check again.

## Either way

- **The bypass list** of a ruleset is visible only to repository admins, so you check it in the web
  interface whether or not the app has this permission.
- **Changing GitHub's settings** is always yours. Agents' tool settings deny the requests that
  change them, and with read-only access GitHub refuses them too.
- **Limit the app** to the repositories it needs: on GitHub, your settings → Applications →
  Installed GitHub Apps → the app → Configure → "Only select repositories".
- **You can change your mind.** Granting or removing the permission takes effect on the app's next
  token, within an hour.
