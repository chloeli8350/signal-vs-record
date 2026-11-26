# Git hooks and the push-monitor script

Git does not track `.git/hooks/` — it's local to each clone and never
syncs through a push or pull. These files are kept here, tracked, so
everyone installs the same ones. Install once per clone:

```
cp scripts/git-hooks/pre-push .git/hooks/pre-push
chmod +x .git/hooks/pre-push
```

(macOS/Linux; on Windows PowerShell, `copy` instead of `cp`.)

## `pre-push` — local safety check

Runs automatically, locally, every time *you* run `git push`. It blocks a
force-push and reminds you to fetch first if your branch looks behind the
remote. It cannot see or react to anyone else's push — no local git hook
can, because hooks only fire for events in your own working copy.

## `watch-remote.sh` — the actual "monitor pushes and notify" tool

This is what the earlier `/create-agent` attempt was reaching for. A Claude
Code subagent is invoked on demand and can't run unattended in the
background watching the repo, so "monitor all pushes and notify
immediately" isn't something a subagent can do by itself — it needs a
process that's actually running continuously. `watch-remote.sh` is that
process: it polls `git fetch` every 60 seconds and prints (and, on macOS,
pops a system notification for) any new commit on any branch.

Run it in its own terminal tab in VS Code, left open:

```
bash scripts/git-hooks/watch-remote.sh
```

Stop it with Ctrl+C. It never pushes, merges, or changes anything — it only
reads.
