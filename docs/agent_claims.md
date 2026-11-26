# Agent claims ledger

This file exists because more than one Claude Code session can run against
this repository at the same time (you in one terminal, Chloe or Vivek in
another, a background agent run elsewhere), and subagents have no other way
to know what another one is already doing. It is a simple, append-only
coordination log, not a lock — it only works if every agent actually checks
it before starting and updates it when it stops. `git-sync` enforces this
as part of its normal pre/post-work protocol.

**Protocol (any subagent, before touching a file):**
1. `git fetch --all --prune`, then re-read this file fresh off
   `origin/main` — not a copy from earlier in the conversation.
2. Check the table below for any `OPEN` row whose scope overlaps the files
   or pipeline stage you're about to work on. If one exists, stop and report
   it rather than proceeding — do not silently work around another agent's
   in-progress claim.
3. Append a new row for your own scope with status `OPEN`, commit it by
   itself (no other changes in that commit), and push it immediately — this
   makes your claim visible to any other session before you start real work.
4. Do the work.
5. Update your row to `DONE` (with the commit/PR it landed as) or
   `ABANDONED` (with why), commit, and push.

A claim that's gone stale (no update in several hours while marked `OPEN`)
should be treated as abandoned — check with a human before resuming work
under it rather than assuming the original agent is still active.

## Claims

| Status | Opened (ET) | Agent | Scope | Resolved |
|---|---|---|---|---|
| DONE | 2026-11-26 03:00 | chat session (manual) | CLAUDE.md, docs/methodology.md, docs/FILE_MANIFEST.md, .claude/agents/*, scripts/git-hooks/* | merged to main as `d940311` |
| DONE | 2026-11-26 15:40 | pipeline-audit (chat session) | read-only audit of main vs docs/methodology.md and docs/decision_log.md | findings added to docs/FILE_MANIFEST.md, pushed as `pipeline-audit-findings` branch |
| OPEN | 2026-11-26 16:55 | chat session (manual) | docs/decision_log.md (Amendment L), docs/FILE_MANIFEST.md, CLAUDE.md pipeline table, scripts/17_posthoc_extension.py (new) | in progress |
| DONE | 2026-11-26 17:20 | chat session (manual) | docs/competition_rules.md (new), CLAUDE.md known-open-items, paper/manuscript.md, paper/methods_results_draft.md | merged to main; manuscript.md sections 2.3-2.7, 3.1-3.5 filled with verified numbers |
| DONE | 2026-11-26 17:55 | chat session (manual) | paper/manuscript.md (Discussion skeleton), paper/abstract.md (new) | merged to main |
