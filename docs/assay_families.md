# Assay families (Step 2.6, Sec. 4.4)

Written 2026-11-23, before any CTD results were viewed.

## Rule
**family = `assay_source` | `design_type`**, both taken from the EPA invitrodb v4.3 assay annotation file (`assay_annotations_invitrodb_v4_3_AUG2025.xlsx`, sheet `annotations_combined`).

Examples:
- `NVS | binding reporter` — Novascreen biochemical radioligand-binding panel
- `ATG | inducible reporter` — Attagene multiplexed TRANS-FACTORIAL reporter platform (one well, many receptor reporters)
- `TOX21 | inducible reporter` — Tox21 cell-based single-receptor reporter panel

## Why this rule
- Assays from the same source and design share technology, protocol, cell system and laboratory, so their results are not independent. Grouping them lets later steps avoid counting one platform many times as if it were independent evidence (Sec. 4.4).
- Both columns are documented EPA annotations, so the assignment is reproducible and never uses activity outcomes.

## Scope
- Every **Category A** endpoint gets exactly one family (primary analysis).
- Category B endpoints also get a family, for the pre-specified A + B sensitivity analysis.
- Category C, QC-only and excluded endpoints get no family.

## Output
- Column `family` in `data/processed/assay_eligibility_v1.csv`.
- Counts per family: `results/assay_family_counts.csv`.

## Known limitation
Source + design type is coarse: one source can run more than one technology under the same design type. Finer splits (e.g. by `detection_technology_type`) were considered and not used, to keep the rule simple and pre-specified.
