# GitHub settings

The GitHub settings the council recommends for this repository, and how to configure them. They
back up the agents' own guardrails (each tool's permission settings) with rules that
GitHub enforces. The agents' settings are guardrails; GitHub's rules are the real boundary.

The recommendations come in two stages, because GitHub can only tell an agent from the owner once
the agent has its own GitHub identity (see `jefferson/GITHUB-IDENTITY.md`):

- **Now:** Jefferson has its own identity when it's started with a launch target on the owner's
  computer, confirmed with a real push and pull request on 2026-12-01. Other agents and cloud
  sessions still act on GitHub as `@dylrei`, so GitHub can't stop them from doing what
  `@dylrei` can do, including bypassing the rules, and their guardrails carry the weight
  (PC-DES-0011, PC-DES-0033).
- **With agent identities:** once the owner empties the bypass list, GitHub requires `@dylrei`'s
  approval for every merge into `main`.

Agents can't change these settings: their tool settings deny the `PUT` requests involved. The
owner applies them.

## Recommended settings

| Setting | Now | With agent identities |
|---|---|---|
| Require a pull request before merging into `main` | On | On |
| Required approvals | 1 | 1 |
| Require review from code owners | On | On |
| `CODEOWNERS`, at the repository root | `* @dylrei` | `* @dylrei` |
| Dismiss stale approvals when new commits are pushed | On | On |
| Require approval of the most recent push | On | On |
| Require the `test` status check to pass | On | On |
| Require the branch to be up to date before merging | On | On |
| Block force pushes to `main` | On | On |
| Restrict deletion of `main` | On | On |
| Block force pushes to `agent/**` | On | On |
| Bypass list | Repository admins | Empty |
| Allowed merge methods | Merge commits only | Merge commits only |
| Allow auto-merge | Off | Off |
| Automatically delete head branches after merge | On | On |
| Default `GITHUB_TOKEN` permissions for Actions | Read | Read |
| Each tool's GitHub App access | Only selected repositories | Only selected repositories |

**Merge commits only.** A squash or rebase merge rewrites the merged branch's commits, so a pull
request stacked on it may conflict. Merge commits keep stacked pull requests clean (PC-DES-0030).

Why the "Now" column holds back:

- **Approvals and code owners.** GitHub records pull requests opened as `@dylrei` as theirs, and
  authors can't approve their own pull requests. With one required approval, `@dylrei` merges them
  by bypassing the rule as a repository admin. Agents acting as `@dylrei` inherit that bypass, for
  every rule on `main`, so only their guardrails stop them from using it. This stays until
  the owner empties the bypass list (PC-DES-0033).
- **The `test` check** is the GitHub Actions job in
  `.github/workflows/test.yml` (`make test-gha`), and it blocks merging until CI passes, except for
  someone who bypasses the rules.

**Unattributed Copilot pull requests.** GitHub has a setting, on by default, that requires one more
approval than configured for a pull request Copilot opens without a person it's attributed to. It
has no effect when zero approvals are required. Copilot isn't an approved tool (`AGENTS.md`), so the
council leaves the default.

As of 2026-12-02, the `protect-main` ruleset matches the "Now" column: the pull request, force-push
and deletion rules, one required approval, code-owner review on, stale approvals dismissed and the
most recent push needing approval, the `test` check with branches up to date, and merge commits
only. The bypass for repository admins was always on as of 2026-12-01; it's visible only to admins,
so it wasn't rechecked. The two approval settings stop the Primary Agent merging commits pushed
after an approval (PC-DES-0042).
The `protect-agent-branches` ruleset blocks force pushes to `agent/**`, with no bypass.

## Configuring them

### In the GitHub web interface

1. **Ruleset.** Settings → Rules → Rulesets → `protect-main` (target: the default branch).
   - Under "Require a pull request before merging", set the required approvals and the
     code-owner, stale-approval and most-recent-push options as in the table.
   - Turn on "Require status checks to pass", add the `test` check, and turn on "Require branches
     to be up to date before merging".
   - In the same section, allow only the "Merge" method.
   - Keep "Restrict deletions" and "Block force pushes" on, and set the bypass list as in the
     table.
2. **Agent branches.** In the same place, add a branch ruleset `protect-agent-branches` for
   `agent/**`, with only "Block force pushes" on and an empty bypass list. Don't restrict deletions:
   GitHub deletes these branches after they merge.
3. **General.** Settings → General → Pull Requests: turn on "Allow merge commits", and turn off
   "Allow squash merging" and "Allow rebase merging". Turn off "Allow auto-merge" and turn on
   "Automatically delete head branches".
4. **Actions.** Settings → Actions → General → Workflow permissions: "Read repository contents and
   packages permissions".
5. **Each tool's GitHub App,** if it has one. On GitHub, your settings → Applications → Installed
   GitHub Apps → the app → Configure: "Only select repositories", including this one.
6. **Code owners.** `CODEOWNERS`, at the repository root, contains `* @dylrei`. Change it only
   through a pull request.

### With the `gh` CLI

Run these yourself; agents' settings deny them. Find the ruleset's identifier:

```bash
gh api repos/dylrei/policy-council/rulesets --jq '.[] | [.id, .name] | @tsv'
```

Replace the ruleset's rules with the "Now" column (put the identifier in place of `RULESET_ID`).
This doesn't set the bypass list: change that in the web interface, since GitHub's documentation
doesn't make clear how the API clears it.

```bash
gh api -X PUT repos/dylrei/policy-council/rulesets/RULESET_ID --input - <<'EOF'
{
  "rules": [
    {"type": "deletion"},
    {"type": "non_fast_forward"},
    {"type": "pull_request", "parameters": {
      "required_approving_review_count": 1,
      "require_code_owner_review": true,
      "dismiss_stale_reviews_on_push": true,
      "require_last_push_approval": true,
      "required_review_thread_resolution": false,
      "allowed_merge_methods": ["merge"]
    }},
    {"type": "required_status_checks", "parameters": {
      "strict_required_status_checks_policy": true,
      "required_status_checks": [{"context": "test"}]
    }}
  ]
}
EOF
```

For the "With agent identities" column, also empty the bypass list.

Add the ruleset for agent branches:

```bash
gh api -X POST repos/dylrei/policy-council/rulesets --input - <<'EOF'
{
  "name": "protect-agent-branches",
  "target": "branch",
  "enforcement": "active",
  "conditions": {"ref_name": {"include": ["refs/heads/agent/**"], "exclude": []}},
  "rules": [{"type": "non_fast_forward"}]
}
EOF
```

Repository-wide settings:

```bash
gh api -X PATCH repos/dylrei/policy-council \
  -F allow_merge_commit=true -F allow_squash_merge=false -F allow_rebase_merge=false \
  -F allow_auto_merge=false -F delete_branch_on_merge=true
```

```bash
gh api -X PUT repos/dylrei/policy-council/actions/permissions/workflow \
  -f default_workflow_permissions=read
```

Check the result. The first command shows the rules on `main`, which don't include the bypass list;
the second shows the bypass list:

```bash
gh api repos/dylrei/policy-council/rules/branches/main
```

```bash
gh api repos/dylrei/policy-council/rulesets/RULESET_ID --jq .bypass_actors
```

## Verifying

- Open a pull request whose `test` job fails: GitHub should refuse to merge it without a bypass.
- With agent identities: a pull request an agent opens should show "Review required" until
  `@dylrei` approves it, and the agent should be unable to merge it until then. After that, only
  the Primary Agent may merge it, with `scripts/agent-gh`.
- Field names follow GitHub's REST API for rulesets; check them against GitHub's current
  documentation before relying on them, and confirm the result with the last two commands above.
