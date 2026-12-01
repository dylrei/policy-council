# Adopting this template into an existing project

*For people merging this template into an existing repository. Not agent instructions; agents
should follow `AGENTS.md`.*

These steps follow the bootstrapping section of the `dev-methodology` Skill. The examples assume
the target repository is at `~/projects/TARGET` and the template's default branch is `main`.

## 1. Start from a clean branch

```
cd ~/projects/TARGET
git status
git switch -c adopt-agentic-template
```

## 2. Add the template as a temporary remote

```
git remote add template git@github.com:dylrei/agentic-template.git
git fetch template
git rev-parse template/main
```

Note the commit SHA so the merge commit can record which template version you took.

## 3. Preview before merging

Files that exist in both repositories will conflict or need a hand merge:

```
comm -12 <(git ls-tree -r --name-only template/main | sort) <(git ls-files | sort)
```

Files that only the template has will be added silently, so review these too:

```
comm -23 <(git ls-tree -r --name-only template/main | sort) <(git ls-files | sort)
```

Look for an existing `CLAUDE.md`, `AGENTS.md`, `.claude/settings.json`, `Makefile`,
`pyproject.toml`, `.gitignore` and `.pre-commit-config.yaml`.

## 4. Merge without committing

```
git merge --no-ff --no-commit --allow-unrelated-histories template/main
```

## 5. Resolve the files both repositories have

```
git checkout --ours README.md
```

Resolve manually:
- **`pyproject.toml`:**
  - Keep the target's name, dependencies and build settings, and take the template's pytest
    options.
  - Check `requires-python = ">=3.14"` against what the target actually supports.
  - Check `pythonpath = ["src"]` against the target's layout.
  - Add the dev dependencies with `uv add --dev pre-commit pytest pytest-cov` rather than editing
    by hand, so `uv.lock` updates.
- **`.gitignore`, `Makefile`, `.pre-commit-config.yaml`:** combine them. Keep the target's existing
  targets and hooks, and add the template's.
- **`CLAUDE.md`:** the first line must be `@AGENTS.md` (`make doctor` checks this). Move
  project-wide content from an existing `CLAUDE.md` into `AGENTS.md`, and leave only
  Claude-specific content below the import.
- **`.claude/settings.json`:** combine the rules. Any deny or allow rule you add also needs an
  equivalent in `.vibe/config.toml`.

## 6. Review what the template added

- Remove files that apply to the template, not the target:
  ```
  git rm README-TEMPLATE.md README-ADOPT.md
  ```
- **`design/dev-template.md`, `requirements/dev-template.md` and
  `tests/requirements/test_dev_template.py`:** keep them. They record why the template's
  configuration is the way it is, and test it. Change them only while working "For Methodology",
  and send those changes back to the template (step 10); otherwise later template updates will
  conflict with them. Don't reuse the `DEV` prefix for the project's own design files.


- **`src/template/`:** the template's placeholder package. If the target has its own package,
  remove it with `git rm -r src/template`. Otherwise, rename it to the target's package name, and
  make sure `pyproject.toml` keeps the target's `name`.
- **`tests/test_working.py`:** drop it if the target already has tests (pytest won't exit with
  code 5), or keep it as a smoke test.
- **`AGENTS.md`:** fill in the Project, Commands and Conventions sections.
- **`.claude/skills`:** `ls -l .claude/skills` should still show a symlink to
  `../.agents/skills`.

## 7. Verify

```
make install
make check
make doctor
make agent-config-check
```

Open Vibe once in the target and trust the folder, otherwise it ignores `.vibe/config.toml`.

## 8. Commit, push and open a pull request

```
git commit
```

Use a message like "Merge agentic-template \<SHA\> into TARGET" and list the hand-resolved
files.

When you merge the pull request on GitHub, use **Create a merge commit**, not squash or rebase. A
squash drops the template parent. The next template update then looks like unrelated history
again, and every file conflicts a second time.

## 9. The remote, now and for later updates

Keep the `template` remote for later, or remove it with `git remote remove template`.

To pull in later template changes, first make sure they're on the template's `main`: a change on
another branch, or in an unmerged pull request, isn't included. Merge template pull requests with
a merge commit too.

Then, in the target:

```
cd ~/projects/TARGET
git status
git remote -v
```

If `template` isn't listed, add it back:

```
git remote add template git@github.com:dylrei/agentic-template.git
```

Shortcut: on your update branch, `make pull-and-merge-template` checks the remote and working
tree, then fetches, previews and merges without committing. Then continue from step 5. The manual
steps follow.

Fetch, which updates the target's copy of the template's branches (`template/main`) but doesn't
change any files:

```
git fetch template
git log --oneline -3 template/main
```

Preview only what the template changed since your last merge:

```
git diff HEAD...template/main --stat
```

If the preview is empty, the fetch found nothing new; check that the change reached the template's
`main`. Otherwise, merge on a branch:

```
git switch -c template-update
git merge --no-ff --no-commit template/main
```

`--allow-unrelated-histories` isn't needed after the first merge. Then resolve, review, verify and
commit as in steps 5–8.

## 10. Send changes to template files back to the template

When the target improves a template file (one listed under "Included" in `TEMPLATE-MANIFEST.md`),
commit the change, make sure the `template` remote exists (step 9), and preview the export:

```
make export-template-changes-preview
```

It lists the included files whose committed versions differ from the template version you last
merged, with a diff summary, title choices and the message body, and never commits or pushes.
Excluded files and files you deleted are never exported. Agents may run the preview too: ask one
to draft a commit title that says what the change is for. Then push:

```
make export-and-push-template-changes
```

It asks for the commit title: a short statement of the change's purpose or outcome, such as
"Let projects keep their own design directives", not "Change SHORTHAND.md". It lists the subjects
of your commits behind the export, latest first; type a number to pick one (Enter picks the
first), or type or paste your own. The body names the target and its commit. It then pushes a
new template branch, `export/TARGET-YYYYMMDD` (set `BRANCH=<name>` to choose
another), based on the template version you last merged, and prints its name. Open a pull request
for it in the template's repository, and remove any project-specific content from extended files
such as the `Makefile` there.
