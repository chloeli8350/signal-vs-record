# ToxCast Data Dictionary

## Source and provenance
- Primary file: mc5-6_winning_model_fits-flags_invitrodbv4_3_AUG2024.csv
- Supporting documentation: invitrodb v4.3 release note, 21 August 2025.
- Provenance note: The primary filename says AUG2024 while the supporting release documentation identifies v4.3 as released in summer 2025. Exact file-release correspondence remains to be reconciled.

## Chemical and assay identifiers
- dsstox_substance_id: DSSTox chemical identifier.
- aeid: Assay endpoint identifier.
- aenm: Assay endpoint name.
- spid: Sample identifier.

## Activity fields
- hitc: Continuous hit-call score, ranging from -1 to 1.
- hitcall: Identical to hitc in all 3,527,285 records inspected in this file.
- actc: Categorical activity classification derived from hitc; not present in the primary CSV.
- Official v4.3 classification:
  - hitc >= 0.9: active
  - 0 <= hitc < 0.9: inactive
  - hitc < 0: not applicable (NA)
- These classifications describe in-vitro assay activity, not human toxicity.

## Concentration and response fields
- ac50: Concentration associated with 50% of modeled activity.
- bmd: Benchmark dose estimate.
- coff: Cutoff or threshold for a positive response.
- max_med: Maximum median effect for the single concentration screened.
- bmad: Baseline median absolute deviation.

## Model and quality fields
- modl: Winning concentration-response model.
- fitc: Fit-category code describing curve-fit characteristics, including efficacy and potency relative to tested concentrations.
- mc6_flags: Comma-separated cautionary curve-fitting flags.

### Official v4.3 cautionary flag definitions
- 5: Model directionality questionable.
- 6: Active with only highest concentration above baseline (3 x BMAD).
- 7: Active with one non-highest concentration above baseline (3 x BMAD).
- 8: Inactive with multiple concentrations above baseline (3 x BMAD).
- 9: BMD greater than AC50; indication of high baseline variability.
- 10: Noisy data.
- 11: Borderline.
- 13: Average replicates per concentration below 2.
- 14: Fewer than 4 concentrations tested.
- 15: Gain AC50 below lowest concentration and loss AC50 below mean concentration.
- 17: Efficacy below 50%.
- 18: AC50 below lowest concentration tested.
- 19: Cell-viability assay fit with GNLS winning model.
- 20: No median responses above baseline (3 x BMAD).

Flags are cautionary indicators, not automatic exclusion criteria. The release note states that 1-3 flags do not necessarily indicate poor fits.

## Missing-data audit
Counts from the inspected 3,527,285-row primary file:
- hitc and hitcall: 0 missing.
- ac50: 12,304 missing.
- bmd: 1,585,631 missing.
- coff: 0 missing.
- max_med: 0 missing.
- bmad: 0 missing.
- mc6_flags: 235,544 missing.

## Interpretation limitations
- Missing measurements are not evidence of inactivity.
- AC50 and BMD estimates do not independently establish human health risk.
- Cautionary flags must be interpreted in context; they are not automatic exclusion rules.
- ToxCast measures in-vitro bioactivity, not human clinical outcomes.
- Assay eligibility and human gene-target compatibility are determined separately using the assay classification rules.
