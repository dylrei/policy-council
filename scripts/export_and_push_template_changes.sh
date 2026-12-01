#!/bin/sh
# Export this project's changes to template files to a new branch of the template, and push it.
# HUMAN ONLY: run it via `make export-and-push-template-changes`.
#
# Template files are the "Included" entries in TEMPLATE-MANIFEST.md. A file is exported when its
# committed version (HEAD) differs from the template version this project last merged (the
# merge-base). The new branch starts from that version, so the template's pull request shows only
# this project's changes. An "Excluded" file is exported only when the template version doesn't
# have it, as its first version (e.g. a new example file); once the template has it, it stays
# local. Files deleted here are never exported. The commit is built in a temporary index: this
# project's working tree, index and branches are left alone.
#
# Before committing, it asks for the commit title, a short description of what the change is for.
# It offers the subjects of the local commits behind the export as numbered choices (Enter picks
# the latest); a typed title replaces them. `make export-template-changes-preview`, which agents
# may run, shows everything without committing or pushing, so an agent can draft a title.
#
# Settings (environment): TEMPLATE_REMOTE (default template), TEMPLATE_BRANCH (default main),
# BRANCH (default export/<repo>-<YYYYMMDD>), DRY_RUN=1 to preview without committing or pushing.
set -eu

main() {
    remote="${TEMPLATE_REMOTE:-template}"
    ref="$remote/${TEMPLATE_BRANCH:-main}"
    manifest="TEMPLATE-MANIFEST.md"
    repo="$(basename "$(git rev-parse --show-toplevel)")"
    branch="${BRANCH:-export/$repo-$(date +%Y%m%d)}"

    if ! git remote get-url "$remote" >/dev/null 2>&1; then
        echo "No '$remote' remote. Add it first, e.g.:"
        echo "  git remote add $remote git@github.com:dylrei/agentic-template.git"
        exit 1
    fi
    if [ -e "$(git rev-parse --git-path MERGE_HEAD)" ]; then
        echo "A merge is in progress. Finish it, or run 'git merge --abort'."
        exit 1
    fi
    if [ -n "$(git status --porcelain)" ]; then
        echo "The working tree has uncommitted changes. Commit or stash them first."
        exit 1
    fi
    if ! git check-ref-format "refs/heads/$branch"; then
        echo "'$branch' isn't a valid branch name. Set BRANCH to another name."
        exit 1
    fi
    if ! git cat-file -e "HEAD:$manifest" 2>/dev/null; then
        echo "No committed $manifest, so template files can't be told from local ones."
        exit 1
    fi

    git fetch "$remote"
    if ! base="$(git merge-base HEAD "$ref" 2>/dev/null)"; then
        echo "No shared history with $ref. Adopt the template first (README-ADOPT.md)."
        exit 1
    fi
    status=0
    git ls-remote --exit-code --heads "$remote" "refs/heads/$branch" >/dev/null || status=$?
    if [ "$status" -eq 0 ]; then
        echo "Branch '$branch' already exists on '$remote'. Set BRANCH to another name."
        exit 1
    elif [ "$status" -ne 2 ]; then
        echo "Couldn't list branches on '$remote'; see the error above."
        exit 1
    fi

    tmp="$(mktemp -d)"
    trap 'rm -rf "$tmp"' EXIT
    # Listed entries: "- `<path>`: <purpose>" items, as "i <path>" under "## Included" and
    # "e <path>" under "## Excluded".
    git show "HEAD:$manifest" | awk '
        /^## / { group = ($0 == "## Included") ? "i" : ($0 == "## Excluded") ? "e" : "" }
        group != "" && /^- `[^`]+`/ { sub(/^- `/, ""); sub(/`.*/, ""); print group " " $0 }
    ' >"$tmp/listed"
    : >"$tmp/changed"
    : >"$tmp/deleted"
    : >"$tmp/cacheinfo"
    while IFS=' ' read -r kind path; do
        here="$(git ls-tree HEAD -- "$path" | cut -f1)"
        there="$(git ls-tree "$base" -- "$path" | cut -f1)"
        if [ -z "$here" ]; then
            if [ "$kind" = i ] && [ -n "$there" ]; then echo "$path" >>"$tmp/deleted"; fi
        elif [ "$kind" = e ] && [ -n "$there" ]; then
            : # An excluded file the template already has is this project's own.
        elif [ "$here" != "$there" ]; then
            echo "$path" >>"$tmp/changed"
            # "<mode> blob <object>" -> "<mode>,<object>,<path>"
            echo "$here" | awk -v p="$path" '{ print $1 "," $3 "," p }' >>"$tmp/cacheinfo"
        fi
    done <"$tmp/listed"

    if [ -s "$tmp/deleted" ]; then
        echo "Deleted here, so not exported (template files are never deleted upstream):"
        sed 's/^/  /' "$tmp/deleted"
    fi
    if [ ! -s "$tmp/changed" ]; then
        echo "No template files changed since template version $(git rev-parse --short "$base")."
        exit 0
    fi

    set --
    while IFS= read -r path; do
        set -- "$@" "$path"
    done <"$tmp/changed"
    # The local commits behind the export, latest first: those that touched the exported files
    # since this project first merged the template (they descend from the template's first
    # commit), so commits from before the adoption are left out.
    root="$(git rev-list --max-parents=0 "$ref" | head -n 1)"
    : >"$tmp/commits"
    for commit in $(git rev-list --no-merges "$base..HEAD" -- "$@"); do
        if git merge-base --is-ancestor "$root" "$commit"; then
            echo "$commit" >>"$tmp/commits"
        fi
    done
    # Title choices: those commits' subjects, latest first, without repeats.
    while IFS= read -r commit; do
        git log -1 --format=%s "$commit"
    done <"$tmp/commits" | awk 'NF && !seen[$0]++' >"$tmp/choices"
    if [ ! -s "$tmp/choices" ]; then
        echo "Update template files" >"$tmp/choices"
    fi
    choices="$(wc -l <"$tmp/choices" | tr -d ' ')"

    {
        echo "Export template changes from $repo."
        echo
        echo "Source: $repo at $(git rev-parse HEAD)"
        echo "Template base: $base"
        echo
        echo "Files:"
        sed 's/^/- /' "$tmp/changed"
        echo
        echo "Changes in $repo since it adopted the template:"
        while IFS= read -r commit; do
            git log -1 --format='- %s (%h)' "$commit"
        done <"$tmp/commits"
    } >"$tmp/body"

    echo "Template files changed since template version $(git rev-parse --short "$base"):"
    git diff --stat "$base" HEAD -- "$@"
    echo
    echo "Title choices (subjects of the local commits behind this export, latest first):"
    awk '{ print "  " NR ". " $0 }' "$tmp/choices"
    echo
    echo "Commit message body:"
    sed 's/^/  /' "$tmp/body"
    echo
    if [ -n "${DRY_RUN:-}" ]; then
        echo "Dry run: nothing committed or pushed. Branch would be '$branch'."
        exit 0
    fi

    # The title says what the change is for. A number picks a choice; Enter picks the first.
    printf 'Commit title (a number from the list, Enter for 1, or your own title): '
    title=""
    if ! IFS= read -r title && [ -z "$title" ]; then
        echo
        echo "No title given; nothing committed or pushed."
        exit 1
    fi
    case "$title" in
        "") title="$(sed -n 1p "$tmp/choices")" ;;
        *[!0-9]*) ;;
        *)
            if [ "$title" -lt 1 ] || [ "$title" -gt "$choices" ]; then
                echo "There's no choice $title; nothing committed or pushed."
                exit 1
            fi
            title="$(sed -n "$((title))p" "$tmp/choices")"
            ;;
    esac
    { echo "$title"; echo; cat "$tmp/body"; } >"$tmp/message"

    GIT_INDEX_FILE="$tmp/index" git read-tree "$base"
    while IFS= read -r info; do
        GIT_INDEX_FILE="$tmp/index" git update-index --add --cacheinfo "$info"
    done <"$tmp/cacheinfo"
    tree="$(GIT_INDEX_FILE="$tmp/index" git write-tree)"
    commit="$(git commit-tree "$tree" -p "$base" -F "$tmp/message")"
    git push "$remote" "$commit:refs/heads/$branch"
    echo
    echo "Pushed branch: $branch"
}

main "$@"
exit
