# File manifest

Which file is authoritative for each step, and which older files are kept only
as a record. Nothing in this repository has been deleted: superseded files carry
a `superseded_` prefix and stay in place so that earlier numbers can be traced.

Last updated: 2026-11-26.

## Live files, by analysis part

| Part | Step | Authoritative file | Produced by |
|---|---|---|---|
| 1 | Chemical identity, tiers | `data/processed/chemicals_tiered_all_clean.csv` (Tier 1 = 2,720; Tier 2 = 221; Tier 3 = 554) | `scripts/python/clean.py`, `scripts/python/detect.py` |
| 1 | Identity exclusions | `data/processed/identity_exclusions_v1.csv` | manual, CompTox Dashboard check |
| 1 | Identity funnel | `results/funnel.csv` | steps 0a-9 |
| 2 | ToxCast load, Tier 1 join | `data/processed/assay_endpoints_all.csv`, `results/funnel_stage2a.csv` | `scripts/03_load_toxcast.py` |
| 2 | Assay annotation | `data/processed/assay_annotation.csv` | `scripts/04_assay_annotation.py` |
| 2 | Assay eligibility, frozen | `data/processed/assay_eligibility_v1.csv` | `scripts/05_assay_eligibility.py`, `scripts/05b_finalize_eligibility.py` |
| 2 | Endpoint states | `data/processed/toxcast_endpoint_states_v1.csv`, `results/endpoint_state_counts.csv`, `results/funnel_stage2b.csv` | `scripts/06_toxcast_endpoint_states.py` |
| 2 | Assay inventory | `results/assay_inventory*.csv` | `scripts/07a_assay_inventory.py` |
| 3 | Cytotoxicity classification | `data/processed/toxcast_endpoint_states_cytotox_v1.csv` | `scripts/07_cytotox_classify.py` |
| 4 | CTD load | `results/funnel_ctd.csv`, `data/processed/ctd_pubmed_counts_v1.parquet` | `scripts/08_load_ctd.py` |
| 4 | DSSTox-CTD chemical crosswalk | `data/processed/dsstox_ctd_chem_crosswalk.csv`, `results/ctd_crosswalk_review.csv`, `results/funnel_ctd_link.csv` | `scripts/09_chemical_crosswalk.py` |
| 5 | Compatibility decisions | `results/compat_agreement.csv` | finalized compatibility review |
| 5 | Pair-level dataset | `data/processed/pair_table_v1.csv` | `scripts/12_build_pair_table.py` |
| 5 | Pair-table counts | `results/pair_table_counts.csv` | `scripts/12_build_pair_table.py` |

## Frozen points (git tags)

| Tag | What it freezes |
|---|---|
| `tier1_v1`, `tier1_file_v1` | the identity file and Tier 1 population |
| `assay_elig_v1` | assay eligibility v1 (Tier 1 Category A = 293 endpoints, 199 genes) |
| `assay_elig_v1.1` | eligibility after the ATAD5 correction (Tier 1 Category A = 292 endpoints, 198 genes) |
| `cytotox_v1` | cytotoxicity handling |
| `chem_link_v1` | DSSTox-CTD chemical crosswalk and the analysis-plan freeze, part 1 |

Note: the file `data/processed/assay_eligibility_v1.csv` currently holds the
**v1.1** table (ATAD5, aeid 781, is Category C). The v1 table is reachable at
tag `assay_elig_v1`.

## Superseded files, kept for provenance

| File | Why it is kept | What replaces it |
|---|---|---|
| `data/processed/superseded_chemicals_tier1_pre_cleanup.csv` | the 3,100-row Tier 1 list before the 2026-11-22 cleanup moved 380 complex materials to Tier 3 | `chemicals_tiered_all_clean.csv` |
| `results/superseded_funnel_stage1_pre_cleanup.csv` | first-pass tier funnel; reports Tier 1 = 3,100 | `results/funnel.csv` |
| `results/superseded_study_population_v0.csv` | first-pass population (3,276 rows) with `in_toxcast` / `in_ctd_catalog` flags | the frozen population, n = 426 (`results/funnel_ctd_link.csv`) |
| `scripts/superseded_02_tier_chemicals.R` | reads the renamed pre-cleanup list, so it no longer runs | `scripts/python/clean.py`, `detect.py` |
| `scripts/python/superseded_07_cytotox_classify_agent_draft.py` | earlier draft of the cytotoxicity classifier | `scripts/07_cytotox_classify.py` |
| `data/processed/chemicals_tiered_all.csv` | tiered file before cleanup | `chemicals_tiered_all_clean.csv` |
| `data/processed/assay_eligibility_draft.csv` | rule-based draft; still read by `05b_finalize_eligibility.py` | `assay_eligibility_v1.csv` |
| `data/processed/dsstox_ctd_chem_crosswalk_draft.csv` | pre-review crosswalk | `dsstox_ctd_chem_crosswalk.csv` |

## Assay review trail (Part 2.5)

All four files are evidence for the review and none is superseded:

- `results/assay_review_sheet.csv` - the 65-endpoint sample (seed 20261123)
- `results/assay_review_student_original.csv` - the student's first independent calls, as committed in `fd9eea1`
- `results/assay_review_chloe.csv` - Chloe's independent calls
- `results/assay_review_reviewer2.csv` - Vivek's calls to check Chloe's
- `results/assay_review_final.csv` - merged, with the student's adjudication of the 22 disagreements
- `results/assay_review_agreement.csv` - agreement statistics

## Known open items

- `docs/ncisc_rules.md` is not in the repository. The competition's AI-assistance rules have not been recorded or checked against the disclosed AI review.
- `results/assay_review_agreement.csv` reports 45 endpoints moved out of Category A; `docs/decision_log.md` reports 44 of 65. One is wrong.
- `docs/decision_log.md` has unfilled placeholders (`[REASON]`, `[DATE]`, `[HASH]`, `<hash>`, `[CONFIRM yes/no]`) and two corrupted sentences.
- `docs/data_dictionary.csv`, written by `scripts/01_inspect_source_columns.R`, has never been committed.
- Part 5 (assay-to-CTD compatibility crosswalk) and the analysis scripts after `09_` have not been written.

## Part 5-6 live files (added 2026-11-26)

| Part | Step | Authoritative file | Produced by |
|---|---|---|---|
| 5 | CTD rescue, DTXSID validation | `data/processed/dsstox_ctd_chem_crosswalk_v2.csv`, `results/crosswalk_dtxsid_validation.csv`, `results/ctd_rescue_review.csv`, `results/funnel_ctd_link_v2.csv` | `scripts/10_ctd_rescue.py` |
| 5 | Identity audit v2 | `results/identity_audit_v2_final.csv` | manual, CTD page checks |
| 5 | Compatibility inventory and counts | `results/compat_assay_class_inventory.csv`, `results/compat_ctd_vocab_counts.csv`, `results/compat_overlap_counts.csv` | `scripts/11a_compat_inventory.py`, `11b_compat_counts.py` |
| 5 | Compatibility review | `results/compat_labels_reviewer1_filled.csv`, `results/compat_labels_reviewer2.csv`, `results/compat_agreement.csv` | manual two-reviewer labeling |
| 5 | Pair-level dataset | `data/processed/pair_table_v1.csv`, `results/pair_table_counts.csv`, `results/pair_opportunity_distribution.csv` | `scripts/12_build_pair_table.py` |
| 5 | Observation table | `data/processed/obs_table_v1.csv`, `results/obs_table_counts.csv` | `scripts/12b_build_obs_table.py` |
| 5 | Feasibility check | `results/feasibility_v1.csv` | `scripts/12c_feasibility.py` |
| 6 | Descriptive analysis | `results/step13_2x2.csv`, `step13_family_tests.csv`, `step13_identifier_only.csv`, `step13_permutation.csv`, `step13_pubmed_strata.csv` | `scripts/13_descriptive_analysis.py` |
| 6 | Exploratory model | `results/step14_models.csv`, `step14_diagnostics.csv` | `scripts/14_exploratory_model.R` |
| 6 | Figures | (PDF figures; see `scripts/15_figures.py`) | `scripts/15_figures.py` |

## Tagging integrity note (added 2026-11-26)

Three sets of tags were each created together, on one commit, at the same
second, rather than at the time each stage was actually frozen:

- `identity_audit_v2` and `pair_table_v1` — both 2026-11-25 17:09:08
- `analysis_plan_v1`, `compat_v1`, and `obs_table_v1` — all 2026-11-25 22:01:30
- `step13_results_v1` and `step14_results_v1` — both 2026-11-25 23:25:54

This means these tags, as they stand, do not independently demonstrate that
each stage's rules were frozen before the next stage's results were examined,
which is the pre-registration claim the Methods section depends on. This
needs the student's and mentor's attention before the paper asserts it. See
`CLAUDE.md`.

## Unresolved branch (added 2026-11-26)

`backup-untracked` (pushed 2026-11-24, not merged into `main`) holds
`results/tier1_cas9_in_toxcast.csv`, `tier1_cas9_review.csv`,
`tier1_clean_rule_flagged.csv`, and `tier1_rule_flagged.csv`, none of which
are in `main` or referenced by any committed script. Confirm with Chloe
whether this is a real review step to merge or scratch output to leave
behind, then either merge the relevant files or delete the branch.
