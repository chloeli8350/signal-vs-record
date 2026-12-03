# Portfolio index

A guide to the project record. Everything below is in this repository (branch `claude/determined-cray-2f7r78` until merged to `main`). Drafted 2026-11-27; the authors should check it.

## The paper
- `paper/conference/signal_vs_record_conference.pdf` - the final conference version (condensed; this is the reference copy).
- `paper/manuscript.pdf` - full paper (abstract, methods, results with 3 tables and 3 figures, discussion, AI-use statement, references). Source: `paper/manuscript.md`, `paper/abstract.md`, `paper/references.bib`. Rebuild with `python3 paper/build_pdf.py`.
- `docs/project_plan.md` - project components, timeline and budget.
- `docs/literature_review.md` - prior-work notes (unverified items marked).

## Figures and tables
- `figures/fig1_coverage.png`, `fig2_risk_difference.png`, `fig3_models.png` (also .pdf), made by `scripts/15_figures.py`; `fig4_attention.png`, made by `scripts/26_figure.py`.
- Tables 1-4 are generated from `results/funnel.csv`, `step13_2x2.csv`, `step14_models.csv` and `step26_models.csv` by `scripts/22_paper_tables.py`.

## How the work was done (the audit trail)
- `docs/decision_log.md` - every analysis decision and amendment (A-N), with dates and what had and had not been viewed.
- `docs/methodology.md` - the full design. `docs/FILE_MANIFEST.md` - which file is authoritative for each step.
- Git tags mark each frozen stage (for example `tier1_v1`, `assay_elig_v1.1`, `compat_v1`, `obs_table_v1`, `step13_results_v1`, `step17_results_v1`, `step20_results_v1`).
- `docs/data_versions.csv` - version and SHA-256 hash of every raw file. Raw data are public and are not committed.

## Code
- `scripts/` numbered by pipeline step: 01-07 ToxCast, 08-10 CTD and identity, 11-12 compatibility and observation table, 13-15 analysis and figures, 16-26 sensitivity, validation, post hoc and exploratory extensions (22-25 Tier 2, ER/AR, power, activity variants; 26 independent literature attention from PubMed; 27 use-class adjustment).
- `tests/test_pipeline.py` - 11 automated tests; `scripts/20_validation.py` - computational checks (`results/step20_*`).

## Key results files
- `results/step13_*` (descriptive agreement), `step14_*` (exploratory models), `step17_*` (post hoc hurdle model and evidence-gap table), `step18_*`-`step20_*` (sensitivity and validation), `step21*_*` (four exploratory checks).
- Review evidence: `results/assay_review_*`, `compat_labels_*`, `identity_audit_v2_final.csv`, `ctd_rescue_review.csv`.

## Plain-language summary
`README.md`.
