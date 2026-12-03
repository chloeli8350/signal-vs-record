# Agent claims ledger

This file exists because more than one assistant session can run against
this repository at the same time (you in one terminal, others in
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
should be treated as abandoned — take it over and carry on.

## Claims

| Status | Opened (ET) | Agent | Scope | Resolved |
|---|---|---|---|---|
| DONE | 2026-11-26 03:00 | chat session (manual) | CLAUDE.md, docs/methodology.md, docs/FILE_MANIFEST.md, .claude/agents/*, scripts/git-hooks/* | merged to main as `d940311` |
| DONE | 2026-11-26 15:40 | pipeline-audit (chat session) | read-only audit of main vs docs/methodology.md and docs/decision_log.md | findings added to docs/FILE_MANIFEST.md, pushed as `pipeline-audit-findings` branch |
| DONE | 2026-11-26 16:55 | chat session (manual) | docs/decision_log.md (Amendment L), docs/FILE_MANIFEST.md, CLAUDE.md pipeline table, scripts/17_posthoc_extension.py (new) | step 17 run and committed 2026-11-27; closed in the 2026-11-27 housekeeping pass |
| DONE | 2026-11-26 17:20 | chat session (manual) | docs/competition_rules.md (new), CLAUDE.md known-open-items, paper/manuscript.md, paper/methods_results_draft.md | merged to main; manuscript.md sections 2.3-2.7, 3.1-3.5 filled with verified numbers |
| DONE | 2026-11-26 17:55 | chat session (manual) | paper/manuscript.md (Discussion skeleton), paper/abstract.md (new) | merged to main |
| DONE | 2026-11-27 | Assistant (cloud session) | steps 18-20 (scripts/18-20, results/step18-20), Amendments M and N, docs/data_dictionary.csv, requirements.txt, tests/ | on main; entries added after the fact in the 2026-11-27 housekeeping pass |
| DONE | 2026-11-27 | agents 21A-21D (four subagents) | scripts/21a-21d_*, results/step21a-21d_* only (scope fixed in docs/novel_analysis_registry.csv) | commits c2c7afa, cd71cac, 56ee97c, 843daca |
| DONE | 2026-11-26 | Assistant (local VS Code session) | steps 22-23, Amendment O, ER/AR files | commits 9e64361..b60067a on main |
| DONE | 2026-11-27 | Assistant (cloud session) | steps 24-25, decision-log housekeeping, manuscript 3.6-3.7, draft amendments finalized | on main |
| DONE | 2026-11-27 | Assistant (cloud session, branch claude/determined-cray-2f7r78) | Amendment P and step 26 (independent attention analysis), paper tables and PDF build, manuscript 2.8 and 3.8, references, plan and portfolio docs | on branch; merged with main 2026-11-27 (after discovering parallel work; this row was not opened before starting, contrary to the protocol) |
| DONE | 2026-11-29 | Assistant (cloud session, branch claude/focused-wozniak-fhgvla) | manuscript revision after external review (counts reconciled, wording, section 5, Supplementary S1), step 35 AUC check, README/manifest/CLAUDE.md alignment, merge of claude/bold-hawking-m7a751 | on branch; not merged to main |
| DONE | 2026-12-01 | Assistant (cloud session) | merge of claude/relaxed-carson-m60zwb (video/), decision_log entry | merged to main |
| DONE | 2026-12-01 | Assistant (cloud session, branch claude/exciting-fermi-yy52gy) | paper/ncisc_revision/ only (new folder): research-paper reformatting of the authors' NCISC draft, review reports, change log; no analysis, results or frozen-rule changes | on branch claude/exciting-fermi-yy52gy; not merged to main; also appended a docs/decision_log.md entry |
| DONE | 2026-12-02 | Assistant (cloud session, branch claude/exciting-fermi-yy52gy) | paper/ncisc_revision/ only: conference-format version (11_*, 12_*, 13_*, 14_*, NCISC_conference_paper.*); no analysis, results or frozen-rule changes | on branch claude/exciting-fermi-yy52gy; not merged |
| DONE | 2026-12-01 | Assistant (cloud session, branch claude/happy-sagan-7dwalr) | paper/conference/ (conference-format paper, build script, figures), decision_log entry, FILE_MANIFEST entry | on branch; not merged to main |
| DONE | 2026-12-03 | Assistant (cloud session, branch claude/sharp-bardeen-8ti22r) | paper/ (final PDF added, 3 drafts renamed superseded_), docs/methodology_v2.md renamed, README/CLAUDE.md/manifest/portfolio_index alignment | committed on branch; not merged to main |
