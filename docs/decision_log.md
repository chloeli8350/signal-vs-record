# Decision log

## 1. Chemical tiering (2026-11-22)
Tier 1 = valid CAS, EXACT_CAS_MATCH to exactly one DTXSID, CAS agrees with DSSTox, no material flag, single source name.
Tier 2 = provisional or alias-supported identity (excluded from primary analysis, reported).
Tier 3 = no or multiple DSSTox match, complex or unresolved identity, material flags.
Salts and multicomponent substances are flagged, not excluded.
Result: 3,100 Tier 1, 221 Tier 2, 174 Tier 3.
Made before any ToxCast-CTD association was examined.


## 2026-11-22 — Cytotoxicity handling (Sec. 4.3): gate decision
**Decision:** Option 1 (cytotoxicity-informed).
**Basis:** `cytotox_invitrodb_v4_3_AUG2025.xlsx` (10,487 chemicals; key `dsstox_substance_id`, no duplicates/missing; lower bound `cytotox_lower_bound_um`, µM). See docs/cytotox_crosswalk.md.

**Primary rule (applies to active results only; original activity calls kept unchanged):**
- AC50 < `cytotox_lower_bound_um` → `not_near_burst`
- AC50 ≥ `cytotox_lower_bound_um` → `in_or_above_burst_region`
- Lower bound at the tcpl default (log10 = 3, 1,000 µM; burst hit rate <5%), or active with no usable AC50 → `inconclusive_cytotox`
- Chemical not in burst file, or `ntested` = 0 → `cytotox_unavailable`
- Only `not_near_burst` counts as strict gene-specific activity in the primary analysis.
- The burst lower bound is a screening reference, not a hard biological boundary.

**Pre-specified sensitivity analysis:** active results for chemicals tested in burst assays whose lower bound is at the default (burst hit rate <5%) are reclassified from `inconclusive_cytotox` to `no_burst_detected` and counted as gene-specific. Chemicals never tested (`ntested` = 0) stay `cytotox_unavailable` in both analyses. Rationale: the primary rule can only keep chemicals with a measured burst, which are the more cytotoxic ones; the sensitivity analysis tests whether conclusions depend on that. Primary and sensitivity results will both be reported.

**Timing:** decided and committed before viewing any CTD association results.
**Implementation:** scripts/python/03_cytotox_classify.py → data/processed/toxcast_endpoint_states_cytotox_v1.csv (counts to be added after run).


## 2026-11-22 — ToxCast activity-call rules (Sec. 4.2), from release note §6.3
- **Active threshold:** `hitc` ≥ 0.90, as documented in the invitrodb v4.3 release note §6.3 (citing Nyffeler et al. 2023). Not a project-chosen threshold.
- **Negative `hitc`** (response in unintended direction; release note: may be "not applicable" and may indicate assay interference): never coded `inactive_evaluable`. Final state (`inconclusive` vs `qc_excluded`) to be fixed in Step 2.9 before any CTD results.
- **`modl` = "none" (unable to fit, `hitc` = 0):** coded `unavailable`, not inactive. Deviation from EPA's default labelling, per plan rule that an unusable result is never treated as inactive.
- **`hitcall` column:** identical duplicate of `hitc`; not used.
- **Concentration units:** only `conc_unit` = uM AC50 values are compared with the cytotoxicity burst bound (µM); CF, mg/l and blank units → `cytotox_unavailable`.
- Field definitions: docs/toxcast_fields.md.
- Decided before viewing any CTD association results.


## 2026-11-23 — Assay eligibility: review outcome, amendment, and FREEZE (Steps 2.5–2.7)
- **Review:** random sample of 65 of 103 flagged Category A endpoints (seed 20261123). Reviewer 1: Claude (Anthropic), an AI model used as a disclosed reviewer. Reviewer 2: Chloe. Agreement 43/65 (66.2%), Cohen's kappa 0.49. Disagreements (22) adjudicated by the student. Result: 44/65 (68%) sampled endpoints moved out of Category A.
- **Amendment (made before any CTD data were examined):** because most sampled flagged endpoints failed Category A criteria, the 38 flagged endpoints tested on Tier 1 chemicals that were not in the sample (98 across all endpoints, including 60 not tested on any Tier 1 chemical) were reassigned to Category B ("unverified cell-based reporter"), recorded as review_status = not_sampled_moved_to_B. Category A therefore contains only endpoints that did not require review or that passed review.
- **Families:** assay_source | design_type (docs/assay_families.md).
- **Frozen table:** data/processed/assay_eligibility_v1.csv, tag `assay_elig_v1`. Final counts (tested on Tier 1): Category A 293 endpoints (199 genes, 14 families); B 455; C 441; excluded 132.
- Supersedes the 2026-11-23 "assay review method" entry, which named a student reviewer; the reviewers were as stated here.
- No CTD results were viewed before this freeze.


## 2026-11-23 — Correction to assay eligibility (v1.1) and endpoint states (Steps 2.8–2.10)
- **Correction (before any CTD data were examined):** TOX21_ELG1_LUC_Agonist (aeid 781, ATAD5) changed from Category A to **Category C**. The assay measures luciferase-tagged ATAD5 protein abundance, but ATAD5 levels rise as a general DNA-damage / replication-stress response; under the pre-specified rule that general stress readouts are Category C, it is classified as a stress marker. (Reviewers: C, B; initial adjudication A, revised by the student.) Re-frozen as `assay_elig_v1.1`.
- **Endpoint states:** rules in docs/endpoint_state_rules.md (v1); samples classified by hitc ≥ 0.90 (active), hitc < 0, fitc 36 or ≥ 3 flags on actives, and 0.10–0.90 → inconclusive; collapsed to one row per chemical × endpoint (active if ≥ half of evaluable samples active). EPA-binary reading kept as a sensitivity analysis.
- **Decision 2 (minimum assay opportunity), fixed from the inventory:** a chemical–gene pair enters the primary analysis with ≥ 1 evaluable Category A endpoint; it can be described as "no activity observed under adequate assay opportunity" only with ≥ 2 evaluable endpoints.
- **Decision 3:** no sample-level qc_excluded in v1 (analytical QC file not applied; stated limitation).
- **Pre-specified (gap 1):** a fully unfiltered cytotoxicity sensitivity analysis, in addition to the burst-informed primary and the no_burst_detected variant.
- Counts: see results/endpoint_state_counts.csv, results/funnel_stage2b.csv and results/assay_inventory.csv.
- No CTD results were viewed before these decisions.
