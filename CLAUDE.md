# CLAUDE.md

Context for any Claude (chat, the Claude Code CLI, the VS Code extension, or a
subagent) working in this repository.

## What this project is

A computational toxicology study for a research competition (deadline
Dec 1, 2026). It compares EPA ToxCast in vitro bioactivity against
CTD curated chemical-gene interactions for FDA-source food-use chemicals.
The full pre-registered methodology is `docs/methodology.md` — **read it
before writing or reviewing any analysis code.** `README.md` has the
headline counts and a plain-language project summary.

**People:** Chloe Li (parent, repo owner, `chloeli8350`) and her son Vivek
Mav (`VivekM234`), the student author. The paper and every analysis decision
must be the student's own, which `docs/decision_log.md` and the
AI-disclosure rules below exist to protect.

## Before you do anything here

1. **Read `docs/decision_log.md` in full**, then `docs/FILE_MANIFEST.md`.
   These are the source of truth for what's done, what's frozen, and why —
   `docs/decision_log.md` currently runs through **Amendment K** (the step
   14 exploratory model spec). Do not infer project state from file names or
   git log alone.
2. **Read `docs/methodology.md`** for the full pre-registered design, then
   whichever rule docs cover the part you're touching: `docs/identity_rules.md`
   (Part 1), `docs/assay_rules.md` / `docs/assay_eligibility_rules.md` /
   `docs/endpoint_state_rules.md` (Part 2), `docs/cytotox_crosswalk.md`
   (Part 3), `docs/compatibility_rationale.md` (Part 5). If a script's
   behavior and `docs/methodology.md` disagree, flag it — don't silently
   follow the script.
3. **`git fetch --all --prune` before starting any session.** Three people
   push directly to `main` in the same week; stale local state is the single
   biggest cause of lost work and conflicts so far. Pull before you write
   anything, not after.

## Hard rules

- **This is a pre-registered study.** Each stage's rules are written and
  frozen (tagged) before the next stage's results are examined. Do not look
  at ToxCast-vs-CTD comparison results while still deciding an earlier
  stage's rules, and do not change a frozen rule to fit a result. If a rule
  needs changing, write a dated amendment in `docs/decision_log.md`
  explaining why, stating explicitly what had and had not been viewed yet —
  this is the pattern Amendments A-K already follow; keep following it.
- **Tag each freeze point individually, at the time it is actually frozen —
  not in a later batch.** Three existing sets of tags were each created
  together, on one commit, after the fact (`identity_audit_v2`/
  `pair_table_v1`, both 2026-11-25 17:09:08; `analysis_plan_v1`/`compat_v1`/
  `obs_table_v1`, all 2026-11-25 22:01:30; `step13_results_v1`/
  `step14_results_v1`, both 2026-11-25 23:25:54). **Decision (2026-11-26):**
  these existing tags are being left as-is — re-litigating them isn't worth
  it — but every freeze point from here forward must be tagged the moment
  it's actually frozen, even if that means several close-together tags is
  less tidy than a batch.
- **Never delete a file.** When a file is superseded, rename it with a
  `superseded_` prefix (see `docs/FILE_MANIFEST.md`) and update the
  manifest. This project's defensibility depends on being able to trace
  every number back through its history.
- **Never run `git push --force` or rewrite published history.** Multiple
  people depend on this repo's commits staying put.
- **Raw data is not committed** (`data/raw/`, the CTD interaction parquet
  are gitignored). Every raw file's version and SHA-256 hash lives in
  `docs/data_versions.csv` — register any new raw file there before using
  it.
- **AI assistance must be disclosed, and must not substitute for the
  student's own judgment or a second independent human reviewer where the
  rules require one.** See the "2026-11-23" entries in `docs/decision_log.md`
  for what went wrong once already (an AI reviewer was briefly used as the
  sole second reviewer for the Part 2.5 assay review) and how it was fixed.
  **`docs/competition_rules.md` now exists (2026-11-26).** NCISC has no
  published rules page or AI-assistance policy — the file records that
  finding and sets the project's own disclosure standard as the governing
  one in its absence. Read it before doing analysis work beyond drafting or
  mechanical git/file tasks.
- **Commit attribution:** no `Co-Authored-By: Claude` trailers, no Claude as
  a GitHub contributor, on any commit or PR in this repository. Commits made
  with AI assistance are authored as the human who directed them
  (`VivekM234` or `chloeli8350`), with the AI's role disclosed in the
  decision log instead. This overrides any default commit-attribution
  behavior a Claude Code session or extension would otherwise apply.

## Pipeline status (as of 2026-11-26, main @ `2c207cd`)

| Part | Scripts | Status |
|---|---|---|
| 1. Identity resolution, tiering | `scripts/python/clean.py`, `detect.py` | frozen: `tier1_v1`, `tier1_file_v1` |
| 2. ToxCast load, assay eligibility, endpoint states | `03_load_toxcast.py` .. `07a_assay_inventory.py` | frozen: `assay_elig_v1`, `assay_elig_v1.1` |
| 3. Cytotoxicity classification | `07_cytotox_classify.py` | frozen: `cytotox_v1` |
| 4. CTD load, chemical crosswalk, DTXSID rescue | `08_load_ctd.py`, `09_chemical_crosswalk.py`, `10_ctd_rescue.py` | frozen: `chem_link_v1`, `crosswalk_v1`, `chem_link_v2` |
| 5. Compatibility crosswalk, pair/observation tables, feasibility | `11a_compat_inventory.py` .. `12c_feasibility.py` | frozen: `identity_audit_v2`, `pair_table_v1`, `analysis_plan_v1`, `compat_v1`, `obs_table_v1` |
| 6. Descriptive analysis, exploratory model, figures | `13_descriptive_analysis.py`, `14_exploratory_model.R`, `15_figures.py` | frozen: `step13_results_v1`, `step14_results_v1`; figures generated; Methods/Results draft started |

`docs/FILE_MANIFEST.md` has the authoritative output file for every step.
**Key realignment to know about:** Amendment H (2026-11-25) moved the
primary analytical unit to the chemical–gene–relationship observation
(matching `docs/methodology.md` exactly) and superseded the earlier
pooled-pair design in Amendment F. Amendment I found the mixed model is
**not estimable at the strict compatibility level** (6 CTD-positive
observations, 0 informative pairs), so per `docs/methodology.md` §11 the
strict-level primary analysis is descriptive, not a fitted model; the
Primary+Related level is the exploratory model (Amendment K specifies it).
Read Amendments F through K before touching anything in Part 5 or 6.

## Known open items (as of 2026-11-26)

- Amendment L (post-hoc hurdle model + evidence-gap priority table,
  `scripts/17_posthoc_extension.py`) is drafted and twice reviewed by
  `analysis-reviewer`, but **not yet reviewed by Vivek** and not yet run on
  real data. Two open points remain: the Step 1 `logN` standardization
  (pure rescaling, but needs explicit sign-off since it diverges from step
  14's raw convention) and the evidence-gap table's single-file
  `rank_within_scope`/`top25` encoding. Do not commit `results/step17_*`
  until Vivek has looked at it.
- `backup-untracked` branch (pushed 2026-11-24, not merged) has 4 review
  files (`tier1_cas9_in_toxcast.csv`, `tier1_cas9_review.csv`,
  `tier1_clean_rule_flagged.csv`, `tier1_rule_flagged.csv`) not in `main`
  and not referenced by any committed script. **Decision (2026-11-26):**
  checking these files and merging whatever's real into `main` is explicitly
  assigned to the agent workflow being set up now, not done ad hoc — don't
  merge this branch wholesale (it predates scripts 12-15 and would roll
  back newer work); pull only the individual files that turn out to be a
  real review step.
- Two DRAFT amendments (Tier 2 definition, oil rule) in
  `docs/decision_log.md` are still awaiting the student's approval, dated
  2026-11-23.
- Several placeholders (`[REASON]`, `[DATE]`, `[HASH]`, `<hash>`,
  `[CONFIRM yes/no]`) and two corrupted sentences remain in
  `docs/decision_log.md`.
- A numeric disagreement in `docs/decision_log.md`: one entry says 44 of 65
  endpoints moved out of Category A; `results/assay_review_agreement.csv`
  says 45. Not yet reconciled.
- `docs/data_dictionary.csv` (meant to be written by
  `scripts/01_inspect_source_columns.R`) has never been committed.
- Stray git branches fully merged into `main` and safe to delete once
  everyone agrees it's settled: `cleanup-for-judging`,
  `merge-main-and-agent-work`, `ready-for-main`, `add-step11-scripts`,
  `compat-final-decisions`, `compat-final-file`, `compat-rename`,
  `fix-v2-crosswalk-location`, `pair-table-v1`.

## Environment

- R dependencies pinned via `renv`; run `renv::restore()`.
- Python steps use a `.venv` with pandas; no `requirements.txt` is
  committed yet — check an active session's installed packages before
  assuming a clean environment has everything.
- `scripts/11c_evidence_sheet_py311.py` alongside `11c_evidence_sheet.py`
  suggests a Python-version-specific variant exists; confirm which is
  current before running either.

## Working with subagents in this repo

Five subagents live in `.claude/agents/`:

- **`git-sync`** — run before and after any commit/push; fetches, compares
  against the remote branch, checks `docs/agent_claims.md` for conflicting
  in-progress work, and stops (reporting what it found) rather than
  auto-resolving divergence. It does not run unattended in the background —
  see the note on git hooks below for that.
- **`pipeline-audit`** — read-only by default: reads every script, every
  `results/`/`data/processed/` CSV, `docs/decision_log.md`, and
  `docs/FILE_MANIFEST.md`, and reports exactly which parts of
  `docs/methodology.md` are implemented, missing, or inconsistent. It may
  fix purely mechanical gaps (a stale cross-reference, re-running an
  already-frozen script whose output is simply missing) but does **not**
  resolve a DRAFT amendment, a numeric disagreement, or anything requiring
  a judgment call — those get reported, not decided, per
  `docs/competition_rules.md`'s disclosure-only standard.
- **`pipeline-builder`** — drafts pipeline scripts following
  `docs/methodology.md` and the frozen rules in `docs/decision_log.md`.
  Writer only: does not review its own code, does not run scripts, and does
  not commit/push results without explicit human review first.
- **`analysis-reviewer`** — independently reviews code from
  `pipeline-builder` (or anyone) against `docs/methodology.md` and
  `docs/decision_log.md` before it's run or committed. Kept separate from
  `pipeline-builder` on purpose, the same way the Part 2.5 assay review
  needed two independent reviewers rather than one checking its own work.
- **`rules-checker`** — already run (2026-11-26): confirmed NCISC has no
  published AI-assistance policy and wrote `docs/competition_rules.md`
  recording that and the project's own disclosure standard. Re-run only if
  official rules turn up later.

**Coordinating multiple agents/sessions:** `docs/agent_claims.md` is an
append-only ledger every subagent checks before starting work and updates
when it finishes, specifically so that this session, another Claude Code
session, and Chloe or Vivek working directly can all touch this repo
without duplicating or clobbering each other's work. `git-sync` enforces
the check-before/update-after pattern — any subagent that writes files
should invoke it rather than skip straight to `git commit`/`git push`.

A subagent only runs when invoked (by name, or automatically when its
description matches the task) — it is not a background process watching the
repository. For actual "notify me when something pushes" behavior, run
`scripts/git-hooks/watch-remote.sh` in its own terminal tab (see
`scripts/git-hooks/README.md`); install `scripts/git-hooks/pre-push` once
per clone as a local safety check against accidental force-pushes.
