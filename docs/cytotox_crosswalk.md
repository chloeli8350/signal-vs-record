# Cytotoxicity crosswalk (Step 3.1)

Release: ToxCast invitrodb v4.3 (EPA release August 2025)
Completed: 2026-11-22

## 1. Source file
| Item | Value (verified) |
|---|---|
| File name | `cytotox_invitrodb_v4_3_AUG2025.xlsx` (single sheet, "Sheet 1") |
| Where obtained | EPA ToxCast invitrodb v4.3 release downloads; stored in ~/Documents/NCISC |
| SHA-256 | recorded in docs/data_log_raw.txt (2026-11-22) |
| Rows (chemicals) | 10,487 |
| File creation date (`created_date`) | 2025-06-02 |

## 2. Fields
| Concept | Field name in file | Unit | Notes |
|---|---|---|---|
| Chemical key | `dsstox_substance_id` | — | DTXSID; 0 duplicates, 0 missing. Also `chid`, `casn`, `chnm` |
| Cytotoxicity point (median burst AC50) | `cytotox_median_um` / `cytotox_median_log` | µM / log10 µM | Equivalent to tcpl `cyto_pt_um` / `cyto_pt` |
| Lower bound of burst region | `cytotox_lower_bound_um` / `cytotox_lower_bound_log` | µM / log10 µM | tcpl: 10^(cyto_pt − 3·global_mad) |
| Chemical-specific MAD | `cytotox_mad` | log10 µM | |
| Global MAD | `global_mad` | log10 µM | |
| Burst assays tested | `ntested` | count | |
| Burst assays active | `nhit` | count | |
| Raw median | `cytotox_median_raw` | — | not used |

## 3. Default behaviour (verified in this file)
- Lower bound is estimated only when the chemical is active in ≥5% of the burst assays tested
  (all 2,894 chemicals with a measured bound have hit rate ≥ 0.053).
- Otherwise the lower bound is set to the default log10 = 3 (1,000 µM): 7,593 chemicals.
  - 6,223 tested in burst assays with hit rate <5% (median 0%; max 8.3% — a few above 5% remain at default, presumably an additional EPA criterion; noted, not resolved).
  - 1,370 never tested in burst assays (`ntested` = 0).

## 4. Linkage
- Burst file → chemical list: join on `dsstox_substance_id` = DTXSID in chemicals_tiered_all_clean.csv.
- Burst file → assay results: join on DTXSID column of endpoint file: `__________` (TO VERIFY).
- Tier 1 ToxCast-tested chemicals found in burst file: __ of __ (TO FILL after Step 9).
- AC50 field in endpoint file: `__________`; unit verified as ______ by value range ____ to ____ (TO FILL).

## 5. EPA's documented interpretation
- tcpl `tcplCytoPt` computes a chemical-specific cytotoxicity point from activity in designated "burst" assay endpoints; the lower bound is the point minus 3 global MADs (tcpl documentation, CRAN).
- The burst approach pools many cytotoxicity assays to define, per chemical, a concentration above which a "burst" of potentially nonselective bioactivity may occur (Judson et al. 2016). It is a screening reference, not a hard biological boundary.
- invitrodb v4 update: lower-bound estimation requires a 5% positive rate in the curated cytotoxicity assays (EPA presentation, "Update on the ToxCast Pipeline and Invitrodb").

## 6. Decision (Step 3.2 gate)
- [x] Option 1: cytotoxicity-informed, with two pre-specified sensitivity analyses (lower-bound reclassification; unfiltered) — see docs/decision_log.md (2026-11-22)
- Decided before viewing any CTD association results: yes.
