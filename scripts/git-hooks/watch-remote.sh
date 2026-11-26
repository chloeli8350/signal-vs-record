#!/usr/bin/env bash
# Polls the remote every 60s and notifies on any new commit on any branch.
# This is the real "monitor git pushes and notify immediately" tool -
# see scripts/git-hooks/README.md for why a Claude Code subagent can't do
# this by itself. Run it in its own terminal tab and leave it open:
#   bash scripts/git-hooks/watch-remote.sh
# Stop with Ctrl+C. Read-only: never pushes, merges, or changes anything.
set -uo pipefail

INTERVAL="${WATCH_REMOTE_INTERVAL:-60}"

notify() {
  local msg="$1"
  echo ""
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $msg"
  # Best-effort desktop notification; silently skipped if unavailable.
  if command -v osascript >/dev/null 2>&1; then
    osascript -e "display notification \"$msg\" with title \"signal-vs-record: remote update\"" >/dev/null 2>&1 || true
  elif command -v notify-send >/dev/null 2>&1; then
    notify-send "signal-vs-record: remote update" "$msg" >/dev/null 2>&1 || true
  fi
}

echo "Watching origin for new commits on any branch (every ${INTERVAL}s). Ctrl+C to stop."

# Baseline: current remote-tracking refs before we start polling.
declare -A last_seen
while read -r sha ref; do
  last_seen["$ref"]="$sha"
done < <(git for-each-ref --format='%(objectname) %(refname)' refs/remotes/origin)

while true; do
  if ! git fetch --all --prune --quiet 2>/tmp/watch-remote-fetch-err; then
    notify "fetch failed: $(cat /tmp/watch-remote-fetch-err)"
    sleep "$INTERVAL"
    continue
  fi

  while read -r sha ref; do
    branch="${ref#refs/remotes/origin/}"
    prev="${last_seen[$ref]:-}"
    if [ -z "$prev" ]; then
      notify "new remote branch: $branch ($sha)"
    elif [ "$prev" != "$sha" ]; then
      # Report what actually moved: new commits, or a rewrite (force-push).
      if git merge-base --is-ancestor "$prev" "$sha" 2>/dev/null; then
        n=$(git rev-list --count "$prev..$sha" 2>/dev/null || echo "?")
        notify "$branch advanced by $n commit(s): $prev -> $sha"
      else
        notify "$branch was rewritten (not a fast-forward): $prev -> $sha. Possible force-push or history rewrite - check before building on it."
      fi
    fi
    last_seen["$ref"]="$sha"
  done < <(git for-each-ref --format='%(objectname) %(refname)' refs/remotes/origin)

  sleep "$INTERVAL"
done
