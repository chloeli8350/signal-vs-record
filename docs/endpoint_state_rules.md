# Endpoint-state rules (Steps 2.8–2.10, Sec. 2.3, 4.2, 4.4, 4.5) — DRAFT v0, for review

Written 2026-11-23, after the assay eligibility freeze (`assay_elig_v1`) and BEFORE any CTD results are viewed.
Reviewed by: ______ (student), ______ (mentor)  Date approved: ______

Inputs: `data/interim/toxcast_tier1_raw.parquet` (Tier 1 mc5-6 rows) and the frozen `data/processed/assay_eligibility_v1.csv`.
Scope: Tier 1 chemicals × **Category A** endpoints (primary) and **Category B** endpoints (pre-specified A + B sensitivity analysis). Category C, QC-only and excluded endpoints are not used.

## Step 1. Classify each sample (one mc5-6 row = one chemical sample × endpoint)
Rules applied in order; first match decides.

| Rule | Condition | Sample state | Source / reason |
|---|---|---|---|
| S1 | `hitc` missing, or `modl` = none | unavailable | RN §6.3: "unable to fit" is not evidence of inactivity (plan: missing ≠ inactive) |
| S2 | `hitc` < 0 | inconclusive | RN §6.3: unintended direction; "may indicate assay interference" |
| S3 | `hitc` ≥ 0.90 and (`fitc` = 36 or `flag.length` ≥ 3) | inconclusive | RN §6.3 (Flags and fit categories): fitc 36 = potency below tested range with low efficacy, "least reliable"; RN highlights active results with ≥ 3 flags as needing scrutiny |
| S4 | `hitc` ≥ 0.90 | active | RN §6.3 documented active threshold |
| S5 | 0.10 ≤ `hitc` < 0.90 | inconclusive | **DECISION 1.** RN §6.3: hitc is bimodal (most values 0–0.1 or 0.9–1); the middle is the borderline zone |
| S6 | 0 ≤ `hitc` < 0.10 | inactive_evaluable | Documented inactive call, clear of the borderline zone |

Notes: the AC50 is never used as evidence that a result is reliable (Sec. 4.2). Concentration units affect only the cytotoxicity comparison (Part 3), not the activity state.

## Step 2. Collapse samples to one row per chemical × endpoint (Step 2.8)
Evaluable samples = active + inactive_evaluable.
| Rule | Condition | Endpoint state |
|---|---|---|
| K1 | ≥ 1 evaluable sample and active ≥ half of evaluable samples | active |
| K2 | ≥ 1 evaluable sample and no active samples | inactive_evaluable |
| K3 | ≥ 1 evaluable sample, some but fewer than half active | inconclusive (conflicting samples) |
| K4 | no evaluable samples, ≥ 1 inconclusive | inconclusive |
| K5 | no evaluable or inconclusive samples | unavailable |

`n_samples`, `n_active`, `n_inactive`, `n_inconclusive`, `n_unavailable` are kept. Samples are never counted as separate endpoints (replicates are not independent confirmation).
`qc_excluded` is reserved for documented QC/annotation removals; none are applied at sample level in v1 (**DECISION 3**).
Chemical × endpoint pairs never tested have no row and are treated as `unavailable` in the inventory (never as inactive).

## Step 3. Sensitivity version of the state (Sec. 8.1, alternative treatment of inconclusive results)
`activity_state_epa_binary`: same rules but EPA's binary reading — S3 and S5 not applied (hitc ≥ 0.90 active, 0 ≤ hitc < 0.90 inactive); S1 and S2 unchanged.

## Step 4. Columns carried forward for later parts
- `measurement_type` (for the Part 5 relationship categories): binding reporter → `binding`; enzyme / biochemical reporter → `enzyme_activity`; inducible reporter → `receptor_transactivation`; functional reporter → `functional`; ratiometric → `target_engagement`.
- `mode`: `agonist` / `antagonist` from the endpoint name, otherwise `gain` / `loss` from `signal_direction`.
- `redundancy_group` = `assay_source` | `ncbi_gene_id` | `mode` (**gap 2**: endpoints from the same platform reading the same gene in the same mode are treated as redundant in the representative-endpoint sensitivity analysis, Sec. 4.4).
- Active-sample AC50 (median, µM only) and `conc_unit`, for the cytotoxicity classification (Part 3, `07_cytotox_classify.py`).

## Step 5. Pre-specified items completed here (before CTD)
- **Cytotoxicity sensitivity (gap 1, Sec. 8.2):** in addition to the burst-informed primary and the `no_burst_detected` variant already committed, a **fully unfiltered** analysis (no cytotoxicity exclusion) is pre-specified, as the methodology requires.
- **Minimum assay opportunity (gap 4, Sec. 4.5):** fixed after the Step 2.10 inventory and before CTD (**DECISION 2**); proposed: a chemical–gene pair needs ≥ 1 evaluable Category A endpoint to enter the primary analysis, and ≥ 2 evaluable endpoints to be described as "no activity observed under adequate assay opportunity".

## Checks (Step 2.9)
Counts by state; no chemical × endpoint with two states; row count = unique chemical × endpoint pairs.

## DECISIONS for the team
1. **Borderline hitc 0.10–0.90 → inconclusive** (S5), with EPA's binary reading as the sensitivity analysis. Alternative: follow EPA binary in the primary analysis. Recommended: S5 as written.
2. **Minimum assay opportunity** as proposed in Step 5, or a different threshold after seeing the inventory.
3. **No sample-level `qc_excluded` in v1.** (The analytical QC file could flag failed chemical samples; using it would need its own review and is left as a stated limitation.) Agree?
