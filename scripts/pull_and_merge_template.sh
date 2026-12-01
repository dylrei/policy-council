#!/bin/sh
# Fetch the project template and merge it without committing. HUMAN ONLY: run it via
# `make pull-and-merge-template`. Branching, resolving, committing and pushing are left to you.
# The body is one function, so the shell reads the whole file before the merge can change it.
set -eu

main() {
    remote="${TEMPLATE_REMOTE:-template}"
    branch="${TEMPLATE_BRANCH:-main}"
    ref="$remote/$branch"

    if ! git remote get-url "$remote" >/dev/null 2>&1; then
        echo "No '$remote' remote. Add it first, e.g.:"
        echo "  git remote add $remote git@github.com:dylrei/agentic-template.git"
        exit 1
    fi
    if [ -e "$(git rev-parse --git-path MERGE_HEAD)" ]; then
        echo "A merge is already in progress. Finish it, or run 'git merge --abort'."
        exit 1
    fi
    if [ -n "$(git status --porcelain)" ]; then
        echo "The working tree has uncommitted changes. Commit or stash them first."
        exit 1
    fi
    current="$(git branch --show-current)"
    case "$current" in
        main|master|"")
            echo "On '${current:-detached HEAD}'. Switch to an update branch first."
            exit 1
            ;;
    esac

    git fetch "$remote"
    echo "Template $ref is at:"
    git log --oneline -1 "$ref"

    if ! base="$(git merge-base HEAD "$ref" 2>/dev/null)"; then
        echo "No shared history with $ref. For a first merge, follow README-ADOPT.md steps 1-8."
        exit 1
    fi
    if [ "$base" = "$(git rev-parse "$ref")" ]; then
        echo "Already up to date with $ref."
        exit 0
    fi

    echo "Template changes since your last template merge:"
    git diff --stat "HEAD...$ref"

    status=0
    git merge --no-ff --no-commit "$ref" || status=$?
    if [ ! -e "$(git rev-parse --git-path MERGE_HEAD)" ]; then
        echo "The merge didn't start; see the error above."
        exit 1
    fi
    echo
    git status --short
    echo
    if [ "$status" -eq 0 ]; then
        echo "Merged without committing."
    else
        echo "Merge stopped with conflicts."
    fi
    echo "Next: resolve, review the changes, run 'make check', then 'git commit'."
    echo "To back out: git merge --abort"
    exit "$status"
}

main "$@"
exit
