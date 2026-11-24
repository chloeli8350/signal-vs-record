# ToxCast fields (Step 2.2)

Release: ToxCast invitrodb v4.3 (release note dated 21 AUG 2025). All files from the v4.3 package; summary files carry generation dates AUG2024 (mc5-6) and AUG2025 (annotations, target mappings, cytotox).
Completed: 2026-11-22. Column names verified by loading each file in pandas.

Files (all in data/raw/toxcast/, checksums in docs/data_versions.csv):
- **MC5** = `mc5-6_winning_model_fits-flags_invitrodbv4_3_AUG2024.csv` (3,527,285 rows; 9,800 chemicals; one row per sample × endpoint)
- **ANN** = `assay_annotations_invitrodb_v4_3_AUG2025.xlsx`, sheet `annotations_combined` (1,647 rows; one per endpoint). Other sheets: `assay`, `assay_component`, `assay_component_endpoint`.
- **MAP** = `assay_target_mappings_invitrodb_v4_3_AUG2025.xlsx`, sheet `Sheet 1` (2,187 rows; one per endpoint × target)
- **CYTO** = `cytotox_invitrodb_v4_3_AUG2025.xlsx` (see docs/cytotox_crosswalk.md)
- **RN** = `invitrodb_v4_3_release_note_21AUG2025.html`

"Definition" is EPA's wording where cited; otherwise marked *(description: verify in RN/README)*.

| What we need | File | Column(s) | Definition / notes |
|---|---|---|---|
| Chemical ID | MC5, CYTO | `dsstox_substance_id` | DTXSID. 9,383 MC5 rows have no DTXSID (dropped at Tier 1 join). Also `chid`, `casn`, `chnm`. |
| Assay endpoint ID | MC5, ANN, MAP | `aeid` | Join key across MC5, ANN and MAP. |
| Endpoint name | MC5 / ANN / MAP | `aenm` / `assay_component_endpoint_name` / `assay_component_endpoint_name.x` (`.y` duplicate) | |
| Sample ID | MC5 | `spid` | One chemical can have several samples per endpoint; collapse in Step 2.8. |
| Active call | MC5 | `hitc` | RN §6.3: continuous hit call = product of three proportional weights (median response outside cutoff band; `top` outside cutoff band; winning-model AIC < constant model). `hitcall` is an identical duplicate column (same values) — not used. |
| **Active threshold** | RN §6.3 | — | "a `hitc` greater than or equal to 0.90 is labeled active, whereas anything less was considered inactive" (RN §6.3, citing Nyffeler et al. 2023). Project uses **hitc ≥ 0.90**. |
| Negative hitc | RN §6.3 | `hitc` < 0 | RN §6.3: response in unintended direction; "may be interpreted as … 'not applicable' (NA) and may indicate assay interference". **Project: never coded inactive** (see decision log). |
| Unable to fit | RN §6.3 | `modl` = "none", `hitc` = 0 | RN labels these inactive. **Project: coded `unavailable`, not inactive** (plan: unusable result ≠ inactive). |
| Potency | MC5 | `ac50`, with `conc_unit` | `conc_unit`: uM 3,485,260 rows; CF 18,757; mg/l 3,342; blank 19,926. Only `uM` rows are comparable with the cytotox burst bound. Other potency fields: `ac5`, `ac10`, `ac20`, `acc`, `ac1sd`, `bmd`, `bmdl`, `bmdu`. |
| Model | MC5 | `modl` (winning model), `model_type`, `fitc` (fit category) | *(fitc codes: verify in RN/README)* |
| QC flags | MC5 | `mc6_flags` (flag text), `flag.length` (number of flags) | *(flag meanings: verify list in RN/README; record which flags are disqualifying in Step 2.9)* |
| Assay source | ANN | `assay_source_name` (e.g. ATG, NVS, TOX21, ACEA, APR), `assay_source_long_name` | |
| Design / technology | ANN | `assay_design_type`, `assay_design_type_sub`, `assay_format_type`, `detection_technology_type`, `detection_technology`, `content_readout_type` | Used for Category A/B/C and families (Steps 2.5–2.6). |
| Intended target (type/family) | ANN | `intended_target_type`, `intended_target_type_sub`, `intended_target_family`, `intended_target_family_sub`, `biological_process_target` | |
| Intended target name | MAP | `official_symbol`, `official_full_name` | No single target-name column in ANN; name comes from MAP gene rows. |
| Gene ID (NCBI Entrez) | MAP | `target_id` where `target_type` = `entrez_gene_id` | Other `target_type` values (`aop`, `key_event`, …) are not genes — excluded from gene mapping. |
| Target species | MAP | `ncbi_taxon_id` (per gene row) | 9606 = human. Primary analysis: human genes only; others → excluded list, reason `non_human_target` (no ortholog guessing). |
| Test-system species | ANN | `ncbi_taxon_id`, `organism` | Species of the cells/system — NOT the target species. |
| Measurement description | ANN | `assay_component_endpoint_desc`, `assay_component_target_desc`, `assay_component_desc` | |
| Signal direction | ANN | `signal_direction` | Relevant to negative hitc interpretation. |
| Viability / cytotoxicity assay | ANN | `cell_viability_assay`, `burst_assay` | Viability assays → QC-only list (Step 2.5). `burst_assay` marks endpoints used in the cytotox burst calculation. |
| Usability | ANN | `data_usability`, `export_ready` | *(values: verify meaning in RN/README)* |
| Cytotoxicity burst | CYTO | see docs/cytotox_crosswalk.md | Lower bound `cytotox_lower_bound_um` (µM); default log10 = 3 when burst hit rate <5%. |

## Fields not present / caveats
- No single "intended target name" column in ANN (taken from MAP).
- MC5 `hitc` and `hitcall` are duplicates.
- ~42,000 MC5 rows have AC50 in non-µM or blank units.
- Concentration units in CYTO are µM only.

## Rules carried into later steps (also in decision log)
1. Active = `hitc` ≥ 0.90 (RN §6.3).
2. `hitc` < 0 → not inactive (`inconclusive` or `qc_excluded`; final rule in Step 2.9).
3. `modl` = "none" → `unavailable`.
4. Cytotox comparison only for rows with `conc_unit` = uM; others → `cytotox_unavailable`.

## Cross-check against the EPA release README (added 2026-11-23)
Source: `DB_release_README_SUMMARY.pdf` ("US EPA ToxCast Data Release August 2025 Summary Files", 14 pp.; sha256 in docs/data_versions.csv). Page numbers are the PDF's printed numbers.
- Active threshold agrees with RN §6.3: "hitc or hitcall - Continuous activity hit call value. For research applications, hitc >= 0.9 is considered active whereas hitc < 0.9 is inactive." (README p. 9).
- Negative hitc: the README's endpoint-performance section defines `hitc_na` as "Count of continuous hit calls less than 0. Indicative of responses in unintended direction." (p. 11).
- AUG2024 vs AUG2025 filenames: the README for the August 2025 release lists every summary file with `AUG2024` in its name, including the mc5-6 CSV (pp. 1, 9). The date in a filename is EPA's file naming and does not indicate a different release.
- Units: `ac50`, `bmd`, `acc` in uM (p. 10); `conc_max` / `conc_min` "tested log concentration, uM" (p. 9).
- `mc6_flags` = "Concatenated list of flag names"; `flag.length` = flag count (p. 10). The README does not list flag meanings or `fitc` codes; those still need the RN or tcpl vignette.
- `chid` = invitrodb chemical index, "DSSTox GSID 1:1 with CASRN" (p. 9).
- MAP `target_type`: the README lists `entrez_gene_id`, `aop` or `ke` (pp. 3-4); the v4.3 file itself uses `key_event` instead of `ke`. For gene rows `target_id` is the NCBI Gene ID and `ncbi_taxon_id` is the gene's taxon (p. 4).
- `burst_assay`, `cell_viability_assay`, `data_usability` ("Ignore; indicator if processed endpoint data is usable (1) or unusable (0)"), `export_ready` ("Ignore") defined on p. 3.
- CYTO defaults: `cytotox_median_um` set to 1000 uM "if the burst percent was less than 5% or 2 hits" (p. 13).

## Source and provenance (from main)
- Primary file: mc5-6_winning_model_fits-flags_invitrodbv4_3_AUG2024.csv
- Supporting documentation: invitrodb v4.3 release note, 21 August 2025.
- Provenance note: The primary filename says AUG2024 while the supporting release documentation identifies v4.3 as released in summer 2025. Exact file-release correspondence remains to be reconciled.

## Concentration and response fields
- ac50: Concentration associated with 50% of modeled activity.
- bmd: Benchmark dose estimate.
- coff: Cutoff or threshold for a positive response.
- max_med: Maximum median effect for the single concentration screened.
- bmad: Baseline median absolute deviation.

## Official v4.3 cautionary flag definitions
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
