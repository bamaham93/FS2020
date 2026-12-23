#!/usr/bin/env bash
# Work out which Python versions still need to test the checked-out code.
#
# Usage: untested-versions.sh SUITE VERSION...
#
# Every passing test job uploads an artifact named
# tested-tree-SUITE-VERSION-TREE. TREE is the git tree hash, which identifies
# the exact contents of every file, so a merge commit has the same tree as the
# up-to-date pull request it came from. Versions with such an artifact have
# already passed on identical code and are left out.
#
# Writes to GITHUB_OUTPUT:
#   tree      the tree hash
#   versions  JSON list of the versions left to test ("[]" when none are)
#
# Manual runs always test everything. So does a failed lookup: the worst case
# is a repeated test, never a skipped one.
set -euo pipefail

suite="$1"
shift

tree="$(git rev-parse 'HEAD^{tree}')"
todo=()

for version in "$@"; do
  run=""
  if [[ "$GITHUB_EVENT_NAME" == push || "$GITHUB_EVENT_NAME" == pull_request ]]; then
    # Only trust artifacts from this repository's own branches. A fork's pull
    # request can edit the workflow and upload whatever it likes.
    if ! run="$(gh api "repos/$GITHUB_REPOSITORY/actions/artifacts?name=tested-tree-$suite-$version-$tree&per_page=100" \
      --jq '[.artifacts[]
             | select(.expired == false)
             | select(.workflow_run.head_repository_id == .workflow_run.repository_id)
            ] | first | .workflow_run.id // empty')"; then
      echo "::warning::Could not look up earlier results for Python $version; testing it again."
      run=""
    fi
  fi

  if [[ -n "$run" ]]; then
    line="Python $version: skipped, [this exact code already passed]($GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$run)"
  else
    line="Python $version: testing"
    todo+=("$version")
  fi
  echo "$line"
  echo "- $line" >> "$GITHUB_STEP_SUMMARY"
done

{
  echo "tree=$tree"
  echo "versions=$(jq -cn '$ARGS.positional' --args -- ${todo[@]+"${todo[@]}"})"
} >> "$GITHUB_OUTPUT"
