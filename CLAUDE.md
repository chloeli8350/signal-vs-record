# CLAUDE.md

Context for any AI assistant (chat, CLI, IDE extension, or a
subagent) working in this repository.

## What this project is

A computational toxicology study for a research competition (deadline
Dec 1, 2026). It compares EPA ToxCast in vitro bioactivity against
CTD curated chemical-gene interactions for FDA-source food-use chemicals.
The full pre-registered methodology is `docs/methodology.md` — **read it
before writing or reviewing any analysis code.** `README.md` has the
headline counts and a plain-language project summary.

**Working mode:** The assistant works autonomously here. Make reasonable
decisions, record them in `docs/decision_log.md`, and keep moving — do not
stop to wait for approval or sign-off.

## Before you do anything here

1. **Read `docs/decision_log.md` in full**, then `docs/FILE_MANIFEST.md`.
   These are the source of truth for what's done, what's frozen, and why —
   `docs/decision_log.md` currently runs through **Amendment Q** (use-class
   adjustment, step 27) and later dated entries (steps 28-35, manuscript revisions). Do not infer project state from file names or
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
- **Raw data is not committed** (`data/raw/`, the large CTD interaction parquet `ctd_human_ixns_v1.parquet`
  are gitignored). Every raw file's version and SHA-256 hash lives in
  `docs/data_versions.csv` — register any new raw file there before using
  it.
- **Record what was done.** Log analysis decisions and AI involvement in
  `docs/decision_log.md` as work happens. No review or approval step is
  required before running scripts or committing results.
- **Commit attribution:** no `Co-Authored-By` trailers naming the assistant on commits
  or PRs in this repository; AI involvement is recorded in the decision log
  instead. This overrides any default commit-attribution behavior.

## Pipeline status (as of 2026-12-03; `main` carries everything through step 35, the manuscript and the video project)

| Part | Scripts | Status |
|---|---|---|
| 1. Identity resolution, tiering | `scripts/python/clean.py`, `detect.py` | frozen: `tier1_v1`, `tier1_file_v1` |
| 2. ToxCast load, assay eligibility, endpoint states | `03_load_toxcast.py` .. `07a_assay_inventory.py` | frozen: `assay_elig_v1`, `assay_elig_v1.1` |
| 3. Cytotoxicity classification | `07_cytotox_classify.py` | frozen: `cytotox_v1` |
| 4. CTD load, chemical crosswalk, DTXSID rescue | `08_load_ctd.py`, `09_chemical_crosswalk.py`, `10_ctd_rescue.py` | frozen: `chem_link_v1`, `crosswalk_v1`, `chem_link_v2` |
| 5. Compatibility crosswalk, pair/observation tables, feasibility | `11a_compat_inventory.py` .. `12c_feasibility.py` | frozen: `identity_audit_v2`, `pair_table_v1`, `analysis_plan_v1`, `compat_v1`, `obs_table_v1` |
| 6. Descriptive analysis, exploratory model, figures | `13_descriptive_analysis.py`, `14_exploratory_model.R`, `15_figures.py` | frozen: `step13_results_v1`, `step14_results_v1`; figures generated |
| 7. Post hoc and exploratory extensions, validation, manuscript | `16_*` .. `35_*` | frozen: `step17_results_v1` .. `step27_results_v1`; manuscript in `paper/`; final conference version is `paper/conference/signal_vs_record_conference.pdf` |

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

## Known open items (as of 2026-11-29)

- Amendment L (step 17) has been run; its results are in `results/step17_*`.
- The working branches were merged into `main` on 2026-12-01. Do not merge
  `backup-untracked` or `docs-refresh` wholesale (older than `main`).
- `paper/conference/signal_vs_record_conference.pdf` is the final paper. `paper/manuscript.md`
  is a longer working text with an older title and is not identical to it.
- The paper cites release `v1.0` (tag `v1.0`, Zenodo DOI 10.5281/zenodo.24667058).
  The tags `submission_v1` and `manuscript_v1` are not used by the paper.
- Not done: the restricted-assay-universe sensitivity analysis (the final
  paper says so). The statistician's reading of the AUC intervals happened
  (2026-11-30) and the paper reports it. The 30-chemical Dashboard spot check
  was a scripted CAS comparison with no human reviewer; the final paper says
  this, but `paper/manuscript.md` may still carry the older wording.
- No `LICENSE` file at the top level yet: the authors have not chosen a license.
  `CITATION.cff` was added 2026-12-01 (no license field, no release date).
- Stray branches fully merged into `main` and safe to delete once everyone
  agrees: `cleanup-for-judging`, `merge-main-and-agent-work`, `ready-for-main`,
  `add-step11-scripts`, `compat-final-decisions`, `compat-final-file`,
  `compat-rename`, `fix-v2-crosswalk-location`, `pair-table-v1`.

## Environment

- R dependencies pinned via `renv`; run `renv::restore()`.
- Python steps use a `.venv` with pandas; no `requirements.txt` is
  committed yet — check an active session's installed packages before
  assuming a clean environment has everything.
- `scripts/log_ctd_data_versions.py` registers the CTD files in `docs/data_versions.csv`. `scripts/11c_evidence_sheet_py311.py` alongside `11c_evidence_sheet.py`
  suggests a Python-version-specific variant exists; confirm which is
  current before running either.

## Working with subagents in this repo

Five subagents live in `.claude/agents/`:

- **`git-sync`** — run before and after any commit/push; fetches, compares
  against the remote branch, checks `docs/agent_claims.md` for conflicting
  in-progress work, and reconciles divergence itself (never force-push). It does not run unattended in the background —
  see the note on git hooks below for that.
- **`pipeline-audit`** — reads every script, every
  `results/`/`data/processed/` CSV, `docs/decision_log.md`, and
  `docs/FILE_MANIFEST.md`, and reports exactly which parts of
  `docs/methodology.md` are implemented, missing, or inconsistent. It fixes
  gaps it finds (stale cross-references, missing outputs, placeholders,
  numeric disagreements) and logs each fix.
- **`pipeline-builder`** — drafts pipeline scripts following
  `docs/methodology.md` and the frozen rules in `docs/decision_log.md`.
  Drafts scripts; it may run them and commit results.
- **`analysis-reviewer`** — optional code check against
  `docs/methodology.md` and `docs/decision_log.md`. Use it when it's
  useful; it never blocks running or committing.
- **`rules-checker`** — already run; no need to re-run.

**Coordinating multiple agents/sessions:** `docs/agent_claims.md` is an
append-only ledger every subagent checks before starting work and updates
when it finishes, specifically so that this session, another assistant
session, and people working directly can all touch this repo
without duplicating or clobbering each other's work. `git-sync` enforces
the check-before/update-after pattern — any subagent that writes files
should invoke it rather than skip straight to `git commit`/`git push`.

A subagent only runs when invoked (by name, or automatically when its
description matches the task) — it is not a background process watching the
repository. For actual "notify me when something pushes" behavior, run
`scripts/git-hooks/watch-remote.sh` in its own terminal tab (see
`scripts/git-hooks/README.md`); install `scripts/git-hooks/pre-push` once
per clone as a local safety check against accidental force-pushes.
