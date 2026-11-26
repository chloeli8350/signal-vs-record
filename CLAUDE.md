# CLAUDE.md

Context for any Claude (chat, Claude Code, or a subagent) working in this repository.

## What this project is

A computational toxicology study for the NCISC research competition (deadline
Dec 1, 2026). It compares EPA ToxCast in vitro bioactivity against CTD
curated chemical-gene interactions for FDA-source food-use chemicals. Full
description, headline counts, and data sources: `README.md`.

**People:** Chloe Li (parent, repo owner, `chloeli8350`) and her son Vivek Mav
(`VivekM234`), who is the student author. The paper and every analysis
decision must be the student's own, which the decision log and AI-disclosure
rules below exist to protect.

## Before you do anything here

1. **Read `docs/decision_log.md` in full**, then `docs/FILE_MANIFEST.md`.
   These are the source of truth for what's done, what's frozen, and why. Do
   not infer project state from file names or git log alone.
2. **Read the rule docs for whichever part you're touching:**
   `docs/identity_rules.md` (Part 1), `docs/assay_rules.md` and
   `docs/assay_eligibility_rules.md` (Part 2), `docs/cytotox_crosswalk.md`
   (Part 3), `docs/compatibility_rationale.md` (Part 5).
3. **`git fetch --all --prune` before starting any session.** Three people
   have pushed directly to `main` in the same week; stale local state is the
   single biggest cause of lost work and conflicts so far. Pull before you
   write anything, not after.

## Hard rules

- **This is a pre-registered study.** Each stage's rules are written and
  frozen (tagged) before the next stage's results are examined. Do not look
  at ToxCast-vs-CTD comparison results while still deciding an earlier
  stage's rules, and do not change a frozen rule to fit a result. If a rule
  turns out to need changing, write a dated amendment in
  `docs/decision_log.md` explaining why, before continuing.
- **Never delete a file.** When a file is superseded, rename it with a
  `superseded_` prefix (see `docs/FILE_MANIFEST.md` for the existing
  convention) and update the manifest. This project's defensibility depends
  on being able to trace every number back through its history.
- **Never run `git push --force` or rewrite published history.** Multiple
  people depend on this repo's commits staying put.
- **Tag a stage the moment it is actually frozen**, not in a later batch.
  Several existing tags (`identity_audit_v2`/`pair_table_v1`,
  `analysis_plan_v1`/`compat_v1`/`obs_table_v1`,
  `step13_results_v1`/`step14_results_v1`) were each created together, on one
  commit, after the fact — which means they don't independently show that
  each stage was frozen before the next was started. Don't repeat this: tag
  each freeze point individually, at the time, even if that means several
  tags close together is less tidy.
- **Raw data is not committed** (`data/raw/`, the CTD interaction parquet are
  gitignored). Every raw file's version and SHA-256 hash lives in
  `docs/data_versions.csv` — register any new raw file there before using it.
- **AI assistance must be disclosed, and must not substitute for the
  student's own judgment or a second independent human reviewer where the
  rules require one.** See the "2026-11-23" entries in `docs/decision_log.md`
  for what went wrong once already (an AI reviewer was briefly used as the
  sole second reviewer for the Part 2.5 assay review, which the competition's
  likely two-human-reviewer rule does not allow) and how it was fixed. Before
  any AI (including this one) does analysis work beyond drafting or
  mechanical git/file tasks, check `docs/ncisc_rules.md` — **this file does
  not exist yet and is a known gap.** Do not assume AI-assisted analysis is
  permitted until it's confirmed.
- **Commit attribution:** no `Co-Authored-By: Claude` trailers, no Claude as
  a GitHub contributor. Commits made with AI assistance are authored as the
  human who directed them (`VivekM234` or `chloeli8350`), with the AI's role
  disclosed in the decision log instead, per the pattern above.

## Pipeline order

Scripts run from the repo root, numbered in run order. `scripts/superseded_*`
and `scripts/python/superseded_*` are kept for provenance only and are not
part of the pipeline — see `docs/FILE_MANIFEST.md` for what replaced each one.

| Part | Scripts | Status |
|---|---|---|
| 1. Identity resolution, tiering | `scripts/python/clean.py`, `detect.py` | frozen: `tier1_v1`, `tier1_file_v1` |
| 2. ToxCast load, assay eligibility, endpoint states | `03_load_toxcast.py` .. `07a_assay_inventory.py` | frozen: `assay_elig_v1`, `assay_elig_v1.1` |
| 3. Cytotoxicity classification | `07_cytotox_classify.py` | frozen: `cytotox_v1` |
| 4. CTD load, chemical crosswalk | `08_load_ctd.py`, `09_chemical_crosswalk.py`, `10_ctd_rescue.py` | frozen: `chem_link_v1`, `crosswalk_v1`, `chem_link_v2` |
| 5. Assay-to-CTD compatibility, pair/observation tables, feasibility | `11a_compat_inventory.py` .. `12c_feasibility.py` | frozen: `identity_audit_v2`, `pair_table_v1`, `compat_v1`, `obs_table_v1`, `analysis_plan_v1` (see tagging caveat above) |
| 6. Descriptive analysis, models, figures | `13_descriptive_analysis.py`, `14_exploratory_model.R`, `15_figures.py` | in progress: `step13_results_v1`, `step14_results_v1` exist; figures and Methods/Results draft started |

`docs/FILE_MANIFEST.md` has the authoritative output file for every step.

## Environment

- R dependencies pinned via `renv`; run `renv::restore()`.
- Python steps use a `.venv` with pandas; no `requirements.txt` is committed
  yet — check an active session's installed packages before assuming a clean
  environment has everything.
- `scripts/11c_evidence_sheet_py311.py` alongside `11c_evidence_sheet.py`
  suggests a Python-version-specific variant exists; confirm which is current
  before running either.

## Known open items (as of 2026-11-26)

- `docs/ncisc_rules.md` (competition AI-assistance and submission rules) does
  not exist. Needed before trusting any AI-disclosure language in the paper.
- The batch-tagging issue above (three sets of same-second tags).
- Branch `backup-untracked` (pushed 2026-11-24) has 4 review files
  (`tier1_cas9_review.csv`, `tier1_rule_flagged.csv`, and two related files)
  not in `main` and not referenced by any committed script. Confirm with
  Chloe whether these are a real review step to merge or scratch output to
  leave aside.
- Two DRAFT amendments (Tier 2 definition, oil rule) in `docs/decision_log.md`
  are still awaiting the student's approval, dated 2026-11-23.
- Several placeholders (`[REASON]`, `[DATE]`, `[HASH]`, `<hash>`,
  `[CONFIRM yes/no]`) remain in `docs/decision_log.md`.
- A numeric disagreement in `docs/decision_log.md`: one entry says 44 of 65
  endpoints moved out of Category A, `results/assay_review_agreement.csv`
  says 45. Not yet reconciled.
- Stray git branches from the week's merge work
  (`cleanup-for-judging`, `merge-main-and-agent-work`, `ready-for-main`,
  `add-step11-scripts`, `compat-final-decisions`, `compat-final-file`,
  `compat-rename`, `fix-v2-crosswalk-location`, `pair-table-v1`) are fully
  merged into `main` and safe to delete once everyone agrees it's settled.
