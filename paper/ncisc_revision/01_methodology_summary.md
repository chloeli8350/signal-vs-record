# Methodology summary taken from the repository (not from paper text)

Prepared 2026-12-01 from `/home/user/signal-vs-record` (branch `claude/exciting-fermi-yy52gy`, equal to `origin/main`). Sources: code, results CSVs, `docs/`, git history. "Repo-backed" means a committed file contains the number. "Author-reported" means only the decision log, `docs/AI_USAGE.md` or a similar document says so. No scripts were re-run, except that `scripts/22_paper_tables.py` was executed once by accident while testing `--help`. It rewrote `paper/manuscript.md`'s table block identically (`git diff` is empty).

## 1. Data sources and versions

| Source | Version / date | Registered with SHA-256? | Size |
|---|---|---|---|
| FDA `FoodSubstances.csv`, `SCOGS.csv`, `ColorAdditives.csv`, `GRASNotices.csv` | added to local log 2026-11-21 | Hashes are in `docs/data_log_raw.txt` only. They are NOT in `docs/data_versions.csv`, although CLAUDE.md says every raw file is registered there. | FoodSubstances 3,970 rows; CAS-bearing 3,277 / SCOGS 347 / ColorAdditives 261 (`results/funnel.csv` steps 0a, 0b, 1). GRASNotices appears in no funnel count and no script (only a path in `scripts/01_inspect_source_columns.R`). |
| EPA DSSTox list "Chemical List FDAFOODSUBS-2026-11-21.csv" | 2026-11-21 | `docs/data_log_raw.txt` only | 3,038 FDA CAS strictly matched (`funnel.csv` step 0b note) |
| EPA invitrodb v4.3 (release 2025-08-21): mc5-6 hit calls (file named `...AUG2024.csv`), assay annotations, target mappings, cytotox, analytical QC, release note, README | download_date 2026-11-22 (= file mtime), by CL | Yes, 7 rows plus `DB_release_README_SUMMARY.pdf` (VivekM234, 2026-11-23) in `docs/data_versions.csv` | mc5-6 is 2,550,615,005 bytes (`data_log_raw.txt`) |
| ER/AR reference files (`ar.er.lit.xlsx`, ER and AR pathway scores) | v4.3, 2026-11-26, VivekM234 | Yes (3 rows) | |
| CTD `CTD_chem_gene_ixns`, `CTD_chemicals`, `CTD_genes` | "report created" 2026-10-29; downloaded 2026-11-21 (genes 2026-11-24) | Yes | `results/funnel_ctd.csv`: 3,190,383 rows; 1,335,204 human (OrganismID 9606); 2,055,735 after action explode; 11,129 human chemicals; 28,613 genes; 832,709 chemical-gene pairs |
| NCBI PubMed and Gene E-utilities | run 2026-11-27 15:50 UTC; PubMed last update 2026/11/26 23:46 (41,508,175 records) | Yes, 3 derived files | `pubmed_fetch_meta_v1.json`: 523 chemicals, 183 genes, 6,069 pairs |

- `docs/data_sources.csv` has a header only.
- The derived CTD interaction table `ctd_human_ixns_v1.parquet` is read by `12b_build_obs_table.py` but is neither committed nor registered. `data/processed/ctd_pubmed_counts_v1.parquet` is committed.
- "FDA files downloaded November 5, 2026" appears only as a planned-timeline row in `docs/project_plan.md`. The repo's raw-file log says 2026-11-21.
- The CompTox Dashboard was used live on 2026-11-29 (§3).

## 2. Population funnel

| Stage | n | File and row |
|---|---|---|
| FoodSubstances records | 3,970 | `results/funnel.csv` 0a |
| ...with a CAS-format number | 3,277 (691 placeholder "977" CAS, 2 blank excluded) | 0b. Per the decision log, 3,276 pass check-digit validation and 1 fails. |
| CAS-bearing records, three FDA lists | 3,885 (3,277 + 347 + 261) | step 1 |
| Unique CAS | 3,495 (327 CAS appear in 2 or more lists) | step 2 |
| Single DSSTox match | 3,441 (47 none, 7 multiple) | step 3 |
| Unresolved identity or source qualifier excluded | 3,373 (68) | step 4 |
| Complex materials (UVCB) excluded | 2,941 (432 = 52 + 380 moved in the 2026-11-22 cleanup) | step 5 |
| Tier 1 / Tier 2 / Tier 3 | 2,720 / 221 / 554 | step 6; `data/processed/chemicals_tiered_all_clean.csv` |
| FDA status flag (PROHIBITED, NLFG, DELISTED) | 23 Tier 1 (12 PROHIBITED, 7 NLFG, 3 PROHIBITED_WITH_EXCEPTIONS, 1 DELISTED) | Kept (Amendment M); 13 are in the 523 |
| Tier 1 with any mc5-6 row | 831; 1,889 absent | `funnel_stage2a.csv` |
| Chemicals with endpoint-state rows (Category A or B) | 818 | `step22_tier2_funnel.csv`. This is a different denominator from the 831. |
| Tier 1 with an evaluable Category A result | 786 | `funnel_stage2b.csv`; `funnel.csv` step 9 |
| Category A chemical-gene pairs tested / with ≥1 evaluable endpoint / ≥2 | 17,004 / 11,129 / 935 (187 genes) | `funnel_stage2b.csv` |
| CAS-matched to CTD (v1) / accepted (v1) | 716 / 608 | `funnel_ctd_link.csv` |
| Rescue candidates accepted | 97 of 133 | `ctd_rescue_review.csv` |
| Accepted CTD links, Tier 1 (v2) | 705 | `funnel_ctd_link_v2.csv` |
| **Analysis population: Category A and accepted link (v2)** | **523 chemicals** | `funnel_ctd_link_v2.csv`. v1 was 426 (`funnel_ctd_link.csv`). |
| ...with ≥1 curated human gene interaction | 250 (v1: 227 of 426) | same files |

- `funnel.csv` steps 10 and 11 are blank ("to_fill"), so the funnel from 786 to 523 is only in `funnel_ctd_link_v2.csv`. `scripts/22_paper_tables.py` hard-codes "786 to 523, 263 excluded".
- Identity exclusions: 4 DTXSIDs in `data/processed/identity_exclusions_v1.csv`. None is among the 523. In the v2 crosswalk, 1 Category A chemical is "excluded" and 1 is "ambiguous".
- Among the 525 Category A chemicals with a CAS match or rescue, 523 are accepted.
- Observation table (`data/processed/obs_table_v1.csv`): 12,151 rows (942 strict and 11,209 Primary+Related, each including non-analyzable rows). See §6.

## 3. Identity validation

- **Tiering.** Tier 1 means a valid CAS, an exact match to one DTXSID, the CAS agreeing with DSSTox, no material flag and a single source name. Tier 1 is CAS-based and no name check was run. About 1,570 of 2,720 Tier 1 names do not match the DSSTox preferred name after normalization (decision log 2026-11-23 and 2026-11-27). The oil rule is the pattern `\bOILS?\b` in `detect.py`. It gives 162 oil-named records, all Tier 3.
- **CAS crosswalk review (128 differing-name matches).**
  - An AI desk screen covered all 128 (file text only).
  - Student/V.M. verified the 9 flagged rows plus a random 10 of the 119 others (seed 20261124). All 10 matched.
  - Result: 126 accepted, 1 excluded, 1 ambiguous (`results/ctd_crosswalk_review.csv`).
  - 109 rows are AI-screened only (`docs/AI_USAGE.md`).
- **DTXSID validation.** 472 of 472 accepted CAS links with a CTD DTXSID agree (210 CTD records have no DTXSID). This is in the decision log (Amendment E) only. `results/crosswalk_dtxsid_validation.csv` has a header and 0 rows.
- **Rescue triage (Amendment E).**
  - 133 candidates = 26 (rule 1, automatic exclusion) + 2 (matched by DTXSID and name) + 105 (name only).
  - Decisions: accepted 97 (2 + 95), excluded 33 (26 + 7), ambiguous 3.
  - The AI desk screen read the 105 names. Per `AI_USAGE.md` the student verified flagged rows plus a random 10. The number of verified rows is not in any file (decision log 2026-11-27).
  - Sensitivity analysis S2 drops the 95 name-only links.
- **Dashboard residual check.** 5 chemicals were checked and 4 excluded (`identity_exclusions_v1.csv`, "student", 2026-11-24).
- **Identity audit v2** (`results/identity_audit_v2_final.csv`):
  - n = 60, seed 20261125, drawn from the analysis population.
  - Match basis: 49 CAS exact, 10 rescue_name, 1 rescue_dtxsid+name.
  - First-pass labels: reviewer 1 and reviewer 2 each gave 54 ok and 6 unsure, identical row by row. All 60 final labels are ok.
  - Errors are 0/60. The Clopper-Pearson upper bound is 0.0596 (my arithmetic, not stored). `step20_annotation_agreement.csv` stores kappa = 1.0 and raw agreement 1.0.
  - The reviewers are not named in the CSV. Resolution notes say "Chloe lookup", "Vivek lookup" and "reviewers' lookup". `AI_USAGE.md` says two human reviewers.
  - An earlier manuscript said "three unsure"; the file has six (corrected in the log 2026-11-29).
- **50-chemical audit sample** (`results/tier1_audit_sample_50.csv`, `tier1_audit_50_final.csv`):
  - Drawn from the pre-cleanup Tier 1 list, so it is not the identity-accuracy estimate.
  - C.L. was the single reviewer, using the live Dashboard: 48 ok, 2 unsure (both polymers: DTXSID501086858 and DTXSID0049654). The Dashboard CAS matched for 50/50 (pulled 2026-11-29 06:50:43Z, HTTP 200).
  - The completed form is committed (`results/audit_forms/identity_audit_reviewer1_completed.xlsx`). The review date is not recorded and there is no second reviewer. This was author-reported until the form was committed on 2026-11-29.
  - Step 30 (AI desk review): 28 of 50 names differ from DSSTox (22 exact matches); 6 of 50 were moved to Tier 3; 10 of 50 are in the 523. The AI judged 21 of the 28 equivalent, 4 now Tier 3, 2 polymers still Tier 1 and 1 unsure.
- **30-chemical spot check** (`results/tier1_dashboard_pull.csv`): 30/30 HTTP 200 and CAS agrees for 30/30. The exact name matches for only 10 of the 30. `review_status` is "not independently reviewed" and `reviewer_label` is empty. It was a script pull with no human judgment.
- **PubChem lookup (step 34)** (`results/step34_pubchem_lookup.csv`):
  - It covers 80 chemicals (the 50 plus the 30; 74 Tier 1, 6 Tier 3).
  - 70 are confirmed, 8 have no compound record and 2 were found but the name did not match. All 15 in-population chemicals are confirmed.
  - The second rule (match on DTXSID) was added after seeing the first run, which gave 67/80.

## 4. ToxCast processing

- **Activity call.** Active means `hitc` ≥ 0.90 (release note §6.3). The 0.10–0.90 range is inconclusive. Rules S1–S6 and K1–K5 are in `docs/endpoint_state_rules.md`:
  - `hitc` < 0 is inconclusive.
  - `hitc` ≥ 0.90 with `fitc` = 36 or ≥ 3 flags is inconclusive.
  - `modl` = none is unavailable.
  - A chemical × endpoint is active if at least half of its evaluable samples are active.
  - The EPA-binary reading is kept as a sensitivity variant.
  - No sample-level QC exclusion was applied.
- **Eligibility** (`docs/assay_eligibility_rules.md`; `data/processed/assay_eligibility_v1.csv`, which currently holds v1.1).
  - Of 1,647 endpoints, 1,321 were tested on Tier 1: Category A 292 (198 genes, 14 families), B 455, C 442, excluded 132. Across all 1,647: A 422, B 541, C 506, excluded 178.
  - The v1 freeze had A = 293 and 199 genes. ATAD5 (aeid 781) moved from A to C in v1.1 (`assay_elig_v1.1`).
  - Review: 65 of the 103 flagged Category A endpoints on Tier 1 were sampled (seed 20261123). The 38 unsampled flagged endpoints were moved to B (98 across all endpoints, 60 untested on Tier 1).
  - Reviewers per the committed `assay_review_final.csv`: reviewer 1 = Vivek (35 A, 17 B, 13 C), reviewer 2 = Chloe (20 A, 35 B, 10 C). They agreed on 43/65 (66.2%), with kappa 0.489 (`assay_review_agreement.csv`).
  - The 22 disagreements were adjudicated by the "student" (Vivek, per the log).
  - Final: 20 A, 32 B, 12 C, 1 excluded. 45 of 65 (69.2%) moved out of A (44 at v1, 45 at v1.1).
- **Cytotoxicity** (`docs/decision_log.md` 2026-11-22; `scripts/07_cytotox_classify.py`). Burst-informed rule: AC50 < `cytotox_lower_bound_um` is `not_near_burst`, and only that class is "strict gene-specific active".
  - Lower bound at the default 1,000 µM is `inconclusive_cytotox`. No burst data is `cytotox_unavailable`.
  - Lenient variant: `inconclusive_cytotox` is also counted active. Unfiltered variant: all active results count.
  - Counts, Category A, 19,727 chemical × endpoint rows (786 chemicals × 292 endpoints): 2,126 active, 11,292 inactive_evaluable, 6,309 inconclusive, 0 unavailable.
  - Of the 2,126 active: not_near_burst 342, in_or_above_burst 681, inconclusive_cytotox 1,102, unavailable 1. Strict is 342, lenient 1,444, unfiltered 2,126.
- **Activity measure (Amendment H).** A is the family-balanced mean over represented assay families of active/evaluable endpoints. N is the number of evaluable endpoints and F the number of families. The median of N and of F is 1, so A is effectively an active flag. "Active" means A > 0.

## 5. Compatibility crosswalk

- **Classes.** 19 classes are defined by assay source × design × measurement type × mode × signal direction (`compat_assay_class_inventory.csv`). `compat_agreement.csv` holds the decisions and `docs/compatibility_rationale.md` the rationale.
- **Reviewers.** Reviewer 1 is Chloe Li. Reviewer 2 is Vivek Mav (labeled blind). Vivek also adjudicated.
- **Agreement.** 18/19 agree (94.7%), kappa 0.883 (I recomputed 0.883 from the file). The candidate CTD category agreed 19/19.
- **The one disagreement, C10.** Reviewer 1 gave Primary and reviewer 2 gave Related. The final label is Related because the fourth endpoint's description is missing.
- **Final labels.**
  - Primary (6): C01, C02, C05, C09, C13, C16.
  - Related (13): C03, C04, C06, C07, C08, C10, C11, C12, C14, C15, C17, C18, C19.
  - C18 and C19 are excluded from analysis (no CTD category).
- **Levels.** Strict = Primary classes. Primary+Related = Primary plus Related minus C18/C19, which is 17 classes.
- **Relationship categories.** Only Binding and Activity.
- Per `AI_USAGE.md`, AI did no assay review and no compatibility labelling.

## 6. Unit, outcome and counts

- **Unit.** One chemical × gene × relationship observation. The CTD outcome `y` = 1 if a curated human CTD record exists for that chemical and gene whose `ctd_type` equals the observation's relationship. `y_simple` ignores bracketed compound interactions. `identifier_only` means the pair has CTD records but none of the same relationship. `y_studied` = y or identifier_only.
- **Counts** (`results/obs_table_counts.csv`, `feasibility_v1.csv`):

| | Strict | Primary+Related |
|---|---|---|
| Observations / analyzable (N_strict > 0) | 942 / 454 | 11,209 / 6,115 |
| Chemicals / genes (analyzable) | 123 / 130 | 523 / 183 |
| Distinct pairs | 454 | 6,069 (46 pairs have multiple relationships) |
| y = 1 / 0 | 6 / 448 | 76 / 6,039 |
| identifier_only | 17 | 88 |
| Informative chemicals / genes / pairs | 3 / 3 / 0 | 47 / 15 / 1 |
| Relationship split | 418 activity, 36 binding | 5,773 activity, 342 binding |

- **2×2 tables** (`step13_2x2.csv`, strict activity):

| Level | Active, y1 | Active, y0 | Not active, y1 | Not active, y0 |
|---|---|---|---|---|
| Strict | 6 | 98 | 0 | 350 |
| Primary+Related | 17 | 205 | 59 | 5,834 |

  Active observations are 104 (22.9%) at the strict level and 222 (3.63%) at Primary+Related.
- **Active observations, Primary+Related** (`step13_identifier_only.csv`): 222 = 17 with a same-relationship record + 14 identifier-only + 191 with no CTD record for the pair. There are 220 distinct active chemical-gene pairs. Among the 104 strict-level active, 6 / 10 / 88.
- The primary population rule is that a pair needs ≥ 1 evaluable endpoint. The N ≥ 2 sensitivity leaves 545 Primary+Related observations (519 chemicals) and 1 strict observation (`step13_2x2.csv` subset N>=2).

## 7. Statistical methods

- **Step 13 (Python, `13_descriptive_analysis.py`).**
  - Exact Clopper-Pearson CIs; Fisher exact.
  - Chemical-clustered bootstrap, 2,000 resamples, seed 20261125, percentile CIs for risk difference, kappa and raw agreement.
  - Restricted permutation: y shuffled across observations within chemical, 10,000 permutations, seed 20261124. p = (1 + #null ≥ obs)/10,001. A companion shuffles within chemical × relationship.
  - Family tests: Fisher per (scope, family) with BH across all 18 tests.
- **Step 14 (R, `14_exploratory_model.R`).**
  - `lme4::glmer`, binomial, formula `y ~ A_within + A_chem_mean + logN + rel + (1|chem) + (1|gene)`. logN = log1p(N_strict). Optimizer bobyqa, maxfun 2e5.
  - Wald CIs. OR per +0.10 in A.
  - Models: A (activity only); B adds `lit` (standardized log(1 + CTD PubMed IDs per chemical)); C adds `ngen` (standardized log(1 + curated genes)); D uses binary `active`.
  - A companion `glm` uses hand-coded chemical-clustered (CR1-type) SEs, not a package.
  - The family-count term in methodology §7.2 was dropped because F is constant.
- **Step 26 (Amendment P).**
  - `set.seed(20261127)`. Attention measures are z-scored log1p counts of `chem_n`, `gene_n` and `pair_n`.
  - Models M0–M3 are fitted as above.
  - CV: 10 folds assigned by chemical; ordinary `glm` (not mixed) logistic; pooled out-of-fold predictions; rank-based AUC; 1,000 chemical-cluster bootstrap resamples of the pooled predictions, with no refit.
  - Step 27 repeats this with `use3` added (B = 1,000).
- **Other seeds and sizes.**
  - Steps 16, 18, 21a–d, 22 and 25 use 2,000 bootstrap resamples (seeds 20261125 or 20261127).
  - Step 24: 400 simulations, 400 bootstrap resamples, seed 20261127.
  - Step 35 (Python re-implementation): 100 fold assignments, a 1,000-resample bootstrap without refit, and a 300-resample bootstrap with refit.
- **Software.**
  - Python 3 with numpy, pandas, scipy, statsmodels and scikit-learn (`requirements.txt` pins pandas 3.0.5, numpy 2.5.3, scikit-learn 1.9.1, statsmodels 0.15.0, scipy 1.18.1).
  - R 4.4 for step 14 and R 4.3.3 for steps 26 and 27 (decision log). Independent reproduction used R 4.3.3, lme4 1.1.35, survival 3.5.8 and sandwich 3.1.0 (the log says R 4.3.3 was also used for steps 26/27 here).
  - **`renv.lock` pins only renv 1.3.1 and declares R 4.6.1. It does not pin lme4, survival or sandwich.** The README, CLAUDE.md and the review packet all say `renv::restore()` installs them.
- **Re-runs.** Rerunning step 12b needs `ctd_human_ixns_v1.parquet`, which is not in the repo. Steps 13 onward start from the committed `obs_table_v1.csv`.

## 8. Headline results

(Each is repo-backed unless marked.)

- **Strict level** (`step13_2x2.csv`).
  - Risk of a compatible CTD record: 6/104 (0.0577; exact CI 0.021–0.121) among active vs 0/350 (0; 0.000–0.010) among not active.
  - Risk difference 0.0577, bootstrap CI 0.000 to 0.127. Kappa 0.0863 (0.000–0.203); raw agreement 0.784; Fisher p = 0.00013.
  - Permutation p (within chemical) = 0.259; chemical × relationship = 0.210 (`step13_permutation.csv`).
  - Mixed model not estimable (Amendment I): 3 informative chemicals, 0 informative pairs.
  - Sensitivity: lenient RD 0.0383 (0.007–0.068; 7/176 vs 0/350); unfiltered 0.0353 (0.004–0.071); S1 0.0619 (0.000–0.154); S2 0.0417 (0.000–0.074).
- **Primary+Related level.**
  - Risk among active 17/222 = 0.0766 (0.045–0.120); among not active 59/5,893 = 0.0100 (0.008–0.013).
  - Risk difference 0.0666 (0.033–0.115); kappa 0.0974 (0.049–0.154); raw agreement 0.9568; Fisher p printed as 0.0.
  - Permutation p = 0.1399 (within chemical) and 0.0745 (chemical × relationship).
  - Lenient RD 0.0229 (0.010–0.036); unfiltered 0.0269 (0.013–0.042); N≥2 0.1137 (−0.015 to 0.282); S1 0.0663 (0.032–0.132); S2 0.0548 (0.024–0.094).
  - By relationship: activity RD 0.085 (0.030–0.132); binding −0.0089 (−0.057 to 0.084).
  - By CTD-derived literature tertile (`step13_pubmed_strata.csv`): low 0/22 active vs 0/1,885; mid 0/13 vs 15/2,036; high 17/187 vs 44/1,972, RD 0.0686 (0.033–0.141).
- **Family tests** (`step13_family_tests.csv`, BH over 18 tests). Only ATG inducible reporter at Primary+Related is significant: 4/23 active with a record vs 32/3,253 not active; Fisher p = 9e-5; BH p = 0.00162. TOX21 inducible reporter has p = 0.00926 and BH p = 0.083.
- **Mixed and clustered ORs, Table 3** (`step14_models.csv`, per +0.10 A; mixed vs chemical-clustered logistic).

| Model | Within-chemical | Between-chemical |
|---|---|---|
| A | 1.095 (0.974–1.231) vs 1.037 (0.913–1.179) | 1.873 (1.478–2.374) vs 1.319 (1.203–1.447) |
| B (+ lit) | 1.101 (0.980–1.238) vs 1.055 (0.912–1.220) | 1.394 (1.117–1.739) vs 0.956 (0.823–1.112) |
| C (+ lit, ngen) | 1.102 (0.980–1.240) vs 1.056 (0.911–1.223) | 1.386 (1.111–1.731) vs 0.946 (0.788–1.135) |
| D (binary active) | 3.640 (1.279–10.363) vs 1.081 (0.304–3.849) | (not applicable) |

  - `lit` OR is 3.19 (2.21–4.60) in model B (mixed) and 2.15 (1.75–2.64) clustered.
  - Diagnostics: var_chemical 1.6–2.6 and var_gene 58–75; none singular (`step14_diagnostics.csv`).
- **Attention models, Table 4** (`step26_models.csv`; mixed vs clustered).
  - M0: between 1.873 vs 1.319; within 1.095 vs 1.037.
  - M1: chem_z 1.620 (1.094–2.397) vs 1.080; between 1.905 vs 1.300.
  - M3: between 1.836 (1.419–2.375) vs 1.319 (1.174–1.482); within 1.079 (0.959–1.214) vs 1.035; chem_z 1.311 (0.867–1.982) vs 0.918; gene_z 1.190 (0.351–4.031) vs 1.873 (1.325–2.646); pair_z 1.340 (1.113–1.614) vs 1.248 (1.134–1.373).
  - AIC for M0–M3: 630.6, 626.0, 627.3, 619.6.
  - Reproduces step 14 to ≤ 1.1e-5 (`step26_repro_check.csv`).
  - Descriptive (`step26_descriptive.csv`): CTD rate 57/5,885 (0.97%) at pair_n = 0, 14/195 (7.2%) at 1–4, 5/35 (14.3%) at 5 or more.
- **AUC** (`step26_auc.csv`). Activity 0.710 (0.623–0.781), attention 0.687 (0.595–0.771), both 0.730 (0.643–0.808). Gain 0.0426 (0.0085–0.0770).
- **Use-class adjustment, Amendment Q** (`step27_*.csv`).
  - Class counts: flavoring 438 chemicals (5,039 obs, 49 positive), other_known 55 (709, 16), unknown 30 (367, 11).
  - M3+class between-chemical OR 1.791 (1.362–2.355) mixed; 1.395 (1.177–1.654) clustered; within 1.076 (0.957–1.210).
  - AUC: class only 0.602, attention + class 0.703, both + class 0.740. Gain 0.037 (−0.003 to 0.078), vs 0.043 (0.009 to 0.077) without class.
  - By the pre-stated rule, "not robust". A statistics student's comment (author-reported) called this wording an overstatement.
- **Evidence gap.**
  - 222 active Primary+Related observations = 17 / 14 / 191. The 205 observations with no same-relationship record are the 14 + 191 (`step26_descriptive.csv` and `step13_identifier_only.csv`). The strict level has 104 active = 6 / 10 / 88.
  - `step17_evidence_gap_priority.csv` has 279 rows: 88 strict and 191 Primary+Related "no record of any kind" rows. The strict rows are a subset of the 191 (all 88 are in the 191), so the list does not add to 279 distinct pairs. The 191 involve 46 chemicals and the 88 involve 21.
  - Of the 205, `pair_n` = 0 for 180 and > 0 for 25 (8 of those 25 are identifier-only). Direct PubMed title/abstract co-mention (`step28_text_comention.csv`; 203 distinct pairs covering the 205 observations): 0 for 154 (75%), ≥ 1 for 51, ≥ 5 for 18, so 1–4 for 33.
  - Table 5 (strict, top 10): curcumin–CYP2C19 (8 co-mentions) is rank 1, then D&C Orange No. 4–TTR, nonanoyl 4-hydroxy-3-methoxybenzylamide with CYP2C19, CYP2C9 and CYP2D6, and others.
  - Table 6 is computed by `22_paper_tables.py` with `y == 0` (so it includes the 14 identifier-only observations): curcumin 64 genes (31 with no co-mention), octyl gallate 18 (18), sodium lauryl sulfate 11 (11), nordihydroguaiaretic acid 7 (5), heptylparaben 6 (6), ethoxyquin 6 (6), farnesol 6 (4), butyl p-hydroxybenzoate 5 (5), 4-methyl-7-diethylaminocoumarin 5 (5), Ext. D&C Blue No. 1 4 (4).
  - Table 5 and the lists use `y_studied == 0` ("no record of any kind"), whereas Table 6 uses `y == 0`.
- **Step 17 hurdle** (`step17_hurdle_model.csv`, `_feasibility.csv`).
  - Studied (6,115 obs, 164 positive, 68 informative chemicals, 39 genes): `lit` OR 5.03 (3.63–6.96) per SD; between-chemical activity 1.12 (0.90–1.40) mixed, 0.85 (0.77–0.94) clustered; within-chemical 1.02.
  - Confirmed given studied (164 obs, 76 positive, 68 chemicals, 42 genes, 14 informative chemicals, 13 informative genes): between-chemical OR 1.636 (1.071–2.498) mixed vs 1.347 (1.149–1.579) clustered; `lit` 0.316 (0.134–0.745).
  - The decision log (2026-11-27 spot check) says the "14 informative chemicals and 13 informative genes" figure was not found in saved files. It is in `step17_hurdle_feasibility.csv`.
- **Other sensitivity analyses.**
  - Excluding flagged chemicals (`step16`): strict RD 0.040 (n = 437), Primary+Related 0.0569 (0.0284–0.1017; n = 5,955).
  - Identifier-confirmed only (step 18): 0.0417 strict, 0.0548 Primary+Related.
  - Tier 2 (step 22): 221 Tier 2 chemicals, 73 in ToxCast, 65 with evaluable A, 25 in the population (710 observations). RD −0.0086 (Tier 2 alone) and 0.0618 (0.0312–0.1042, Tier 1+2).
  - Model specs (step 19): within-chemical OR 1.095 (mixed), 1.040 (conditional logistic, 47 informative chemicals), 1.037 (two-way cluster).
  - Activity variants (step 25): endpoint-weighted 0.0666; requiring ≥ 2 active endpoints gives 10 active observations and RD 0.1879 (−0.0125 to 0.4889).
  - Power simulation (step 24): at ρ = 0, power is 0.7325 at a true RD of 0.03 and 0.86 at 0.04. At ρ = 0.3 it is 0.17 at 0.03, 0.34 at 0.04, and 0.75 at 0.067 (the observed RD).
  - ER/AR (step 23): ESR1 3/12 literature-positive vs 1/35 literature-inactive active; AR 1/2 vs 0/78.
  - 21A–D: 29 exploratory tests. 21A residual difference −0.014 (−0.102 to 0.122). 21B potency OR 1.09 (0.54–2.18). 21C burst-flagged RD +0.002 (−0.029 to 0.062). 21D global use-class p = 0.532; 86.0% of the 222 actives have no CTD record of any kind (191/222).
  - Step 29 (not in the paper per the manifest): paraben pair p = 0.13, gallate pair p = 0.40.
- **Validation** (`step20_computational_checks.csv`): 11 of 11 checks pass, including independent reproduction of the frozen step 13 2×2 tables. `step22_reproduction_check.csv`: 133,662 endpoint-state rows and 12,151 observations rebuilt from raw with 0 mismatches. Leave-one-chemical-out RD range 0.056–0.075 is in the log; `step20_influence.csv` lists only individual rows.
- **Step 35 and the independent reproduction** (the step 35 output is printed, not stored in a CSV):
  - Gain mean 0.041 (range 0.024–0.061) over 100 fold assignments.
  - Bootstrap with CV refit: 0.007 to 0.135.
  - The log says an unnamed graduate student in statistics reproduced the model and AUC results (author-reported); three result files changed by at most ~0.1% on re-run.

## 9. Pre-registered vs post hoc

- **Pre-specified**: Amendments A–K and the endpoint-state, cytotoxicity, eligibility and compatibility rules.
  - Amendments F–J are in one commit, `daddbac`, at 2026-11-25 21:06:49 (before the step 13 results commit `4fe6ebc`, 21:16:49). Amendment K is `d2cb50d`, 21:19:25.
  - Scripts 13 and 14 were already in the repo at merge `cfc8f3e` (20:58:54), before the J and K text was committed.
  - Step 14 results appear in the surviving history only in `c575742` (23:25:54).
  - The decision log says only marginal counts had been seen when F–J were written.
  - Strict-level model not estimable, so the primary test became descriptive (Amendment I; methodology §11). The pre-registered primary coefficient β_W (within-chemical) is reported at Primary+Related only, as exploratory: OR 1.10 (0.97–1.23).
- **Post hoc/exploratory**: step 16 (no log entry until Amendment M, 2026-11-27); L (step 17); M; N (21A–D); O (steps 22–23); P (step 26; plan said to be written before the PubMed fetch); Q (step 27); step 28; steps 29–35; the activity-variant, power and Tier 2 analyses.
- **Tags**
  - Freeze tags `tier1_v1`, `tier1_file_v1`, `assay_elig_v1`, `assay_elig_v1.1`, `cytotox_v1`, `chem_link_v1`, `crosswalk_v1`, `chem_link_v2`, `identity_audit_v2`, `pair_table_v1`, `analysis_plan_v1`, `compat_v1`, `obs_table_v1` and others exist.
  - Tag dates: `step14_results_v1` 2026-11-25 23:25:54, `step13_results_v1` 23:45:47 (CLAUDE.md says both 23:25:54), `step17_results_v1`–`step27_results_v1` 2026-11-27, `amendmentQ_prereg_v1` 16:27:35, `submission_v1` 2026-11-29 19:27:54, `v1.0` 19:58:44.
  - `tier1_v1` was applied retrospectively. The cleanup was committed in `4a77cd0` before the ToxCast filter step (`a89cc37`).
  - There are no tags for steps 28–35 and none for Amendment P.
- **Commit/tag availability**
  - The tagged commits for `tier1_v1`, `assay_elig_v1`, `cytotox_v1`, `chem_link_v2` and `identity_audit_v2` are in the object store but not ancestors of HEAD (side branches only). `analysis_plan_v1`/`compat_v1`/`obs_table_v1` point to `08cdc8a`, which no branch contains.
  - History on this branch has two roots: `c575742` (a 2026-11-25 23:25:54 snapshot) and `4a5fc0f` (2026-11-27 15:58:54).
  - The Amendment P plan commit `3acf8d4` and tag `amendmentP_prereg_v1` cited in the log and README do not exist in this clone. In the surviving history the plan text, the PubMed data and the step 26 results arrive together in `4a5fc0f`.
  - So Amendment P's "plan before fetch" is supported by the log text, not git order. Amendment Q is verifiable: `e2b7018` is a docs-only commit (2026-11-27 16:27:35) that predates the script and results commit `1ce78a1` (16:38:55).
- **What had been viewed**
  - L, M and N: steps 13, 14, 16 (and 17 for M) were viewed.
  - P: steps 13, 14 and 17–21 were viewed.
  - Q: steps 13, 14, 17, 21 and 26 were viewed.

## 10. Inconsistencies, open items, author-reported items

- **Counting error to watch.**
  - The evidence-gap split is 222 = 17 / 14 / 191, or 17 / 205 if "no same-relationship record" is used. A figure of "236 pairs = 222 + 14", with "17 / 14 / 205", does not occur in the repo and double-counts the 14.
  - The "88 + 191" lists overlap, and Table 5/lists and Table 6 define "no CTD record" differently (see §8).
- **Reviewer attribution.**
  - The committed assay review files say reviewer 1 = Vivek and reviewer 2 = Chloe.
  - The author states Chloe reviewed first (2026-11-27); the order is unreconciled.
  - `assay_review_final.csv` was relabelled "Vivek" in commit `2c207cd`, reverted, then re-reverted. Older log entries wrongly named an AI model as a reviewer.
  - Tool names were replaced with "Reviewer 1/2" in four data files on 2026-11-29.
  - ATAD5 (aeid 781): the author's recollection ("Claude C, Chloe B") conflicts with the file (Vivek C, Chloe B). It is marked open. The log notes endpoint states had been computed 66 seconds before the ATAD5 correction, and the author states the activity results had not been seen.
- **Kappa label.** `step20_annotation_agreement.csv` labels 0.489 "Category A vs not". It is the 3-category kappa (A, B, C). The A-vs-not kappa is 0.552 (my computation).
- **Rescue verification.** The count of student-verified rescue rows is in no file. 109 of 128 CAS-differing-name rows and the unflagged remainder of the 105 name-only rescue rows were AI-screened only.
- **Dashboard spot check.** The 30-chemical check was run as a live script pull (CAS 30/30, exact name 10/30, no human judgment). The README says the manuscript's limitations paragraph may still say it was replaced by the PubChem lookup.
- **Not done** (README, CLAUDE.md): restricted-assay-universe sensitivity analysis; statistician review of the AUC intervals; step 33 (audit agreement) not run; `scripts/34_dashboard_lookup.py` never run.
- **Author-reported only** (no repo evidence):
  - The 2026-11-22 cleanup script is not in the repo; "no ToxCast results used" rests on the author statement and on `clean.py` and `detect.py`.
  - The 22 hand-moved CAS numbers.
  - The independent statistics reproduction and comments.
  - Ordering of reviewers.
  - The date of C.L.'s Dashboard review.
- **Placeholders and edits.**
  - Decision-log placeholders were filled on 2026-11-27. One sentence is marked "reconstructed; original lost".
  - Authors' statement that they rewrote the Discussion was "not verifiable" (log 2026-11-27).
  - The log is append-only, so older wrong entries remain beside the corrections.
- **Different CIs for the same quantity.** The Primary+Related RD CI is 0.033–0.115 in step 13, 0.0338–0.1149 in step 16, 0.0349–0.1139 in step 18 and 0.0350–0.1150 in steps 22 and 25. These are different bootstrap seeds and implementations.
- **Power wording.** The log's 2026-11-27 spot check records 73% power at 0.03 and 86% at 0.04, so it changed the manuscript to "about 0.035".
- **Test count.** `tests/test_pipeline.py` has 7 `def test` functions; the log calls it "11 checks". `step20_computational_checks.csv` has 11 rows. I did not run pytest.
- **AI involvement** (`docs/AI_USAGE.md`): AI drafted the code for all post hoc steps, Amendments L, N, P and Q, the draft Tier 2 and oil entries, the first drafts of the abstract, Discussion and AI statement, and the identity desk screens. The authors set the question, chose analyses, made reviews and adjudications, and state they rewrote the Discussion.
- **Release.** `v1.0` tag at `c1c12ac`, Zenodo DOI 10.5281/zenodo.24667058 (author-supplied; not verified to resolve).

## 11. Figures (`figures/`; manuscript numbering from `paper/manuscript.md`)

| File | Paper number | Script | Content |
|---|---|---|---|
| `fig0_workflow.png/pdf` | Figure 1 | `scripts/31_workflow_figure.py` | Population funnel from 3,885 to 523 plus the analysis workflow. Numbers are typed into the script. |
| `fig1_coverage.png/pdf` | Figure 2 | `scripts/15_figures.py`, reading `step13_identifier_only.csv` | Share of observations with a same-relationship CTD record, an identifier-only record, or none, by activity, at both levels |
| `fig2_risk_difference.png/pdf` | Figure 3 | `scripts/15_figures.py`, `step13_2x2.csv` | Risk difference with chemical-clustered bootstrap CI for the primary and sensitivity definitions |
| `fig3_models.png/pdf` | Figure 4 | `scripts/15_figures.py`, `step14_models.csv` | ORs from models A–D, mixed vs clustered |
| `fig4_attention.png/pdf` | Figure 5 | `scripts/26_figure.py`, `step26_descriptive.csv` and `step26_auc.csv` | (A) CTD rate by `pair_n` band; (B) cross-validated AUC for activity, attention and both |

The draft in `paper/ncisc_revision/input/draft_original.md` numbers the attention figure as Figure 6.
