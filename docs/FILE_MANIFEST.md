# File manifest

Which file is authoritative for each step, and which older files are kept only
as a record. Nothing in this repository has been deleted: superseded files carry
a `superseded_` prefix and stay in place so that earlier numbers can be traced.

Last updated: 2026-11-24.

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
- `results/assay_review_reviewer2_AI.csv` - the AI reviewer's independent calls (disclosed)
- `results/assay_review_final.csv` - merged, with the student's adjudication of the 22 disagreements
- `results/assay_review_agreement.csv` - agreement statistics

## Known open items

- `docs/ncisc_rules.md` is not in the repository. The competition's AI-assistance rules have not been recorded or checked against the disclosed AI review.
- `results/assay_review_agreement.csv` reports 45 endpoints moved out of Category A; `docs/decision_log.md` reports 44 of 65. One is wrong.
- `docs/decision_log.md` has unfilled placeholders (`[REASON]`, `[DATE]`, `[HASH]`, `<hash>`, `[CONFIRM yes/no]`) and two corrupted sentences.
- `docs/data_dictionary.csv`, written by `scripts/01_inspect_source_columns.R`, has never been committed.
- Part 5 (assay-to-CTD compatibility crosswalk) and the analysis scripts after `09_` have not been written.
