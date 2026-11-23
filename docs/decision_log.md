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

**First pre-specified sensitivity analysis: lower-bound reclassification:** active results for chemicals tested in burst assays whose lower bound is at the default (burst hit rate <5%) are reclassified from `inconclusive_cytotox` to `no_burst_detected` and counted as gene-specific. Chemicals never tested (`ntested` = 0) stay `cytotox_unavailable` in the primary and lower-bound analyses (they count as active in the unfiltered analysis below). Rationale: the primary rule can only keep chemicals with a measured burst, which are the more cytotoxic ones; the sensitivity analysis tests whether conclusions depend on that. Primary and both sensitivity results will be reported.

**Second pre-specified sensitivity analysis: unfiltered (added 2026-11-23, before any CTD association results were viewed):** every active result (`hitc` ≥ 0.90, after the activity-state rules) counts as activity whatever its cytotoxicity class, so `in_or_above_burst_region`, `inconclusive_cytotox` and `cytotox_unavailable` are not removed. This is the broader activity definition without the cytotoxicity exclusion that methodology §4.3 and §8.2 describe. It is a robustness comparison, not an equally specific measure of gene-level activity. The two sensitivity analyses (lower-bound reclassification above, and unfiltered) are both pre-specified, and both will be reported alongside the primary result.

**Timing:** decided and committed before viewing any CTD association results.
**Implementation:** scripts/python/07_cytotox_classify.py (renamed from 03_ in commit 072f736) → data/processed/toxcast_endpoint_states_cytotox_v1.csv (counts to be added after run).


## 2026-11-22 — ToxCast activity-call rules (Sec. 4.2), from release note §6.3
- **Active threshold:** `hitc` ≥ 0.90, as documented in the invitrodb v4.3 release note §6.3 (citing Nyffeler et al. 2023). Not a project-chosen threshold.
- **Negative `hitc`** (response in unintended direction; release note: may be "not applicable" and may indicate assay interference): never coded `inactive_evaluable`. Final state (`inconclusive` vs `qc_excluded`) to be fixed in Step 2.9 before any CTD results.
- **`modl` = "none" (unable to fit, `hitc` = 0):** coded `unavailable`, not inactive. Deviation from EPA's default labelling, per plan rule that an unusable result is never treated as inactive.
- **`hitcall` column:** identical duplicate of `hitc`; not used.
- **Concentration units:** only `conc_unit` = uM AC50 values are compared with the cytotoxicity burst bound (µM); CF, mg/l and blank units → `cytotox_unavailable`.
- Field definitions: docs/toxcast_fields.md.
- Decided before viewing any CTD association results.


## 2026-11-23 — Tier 2 definition amended (identity_rules.md) — DRAFT, awaiting student approval
**Decision:** Tier 2 = provisionally supported identity: `identity_status` `PROVISIONAL_FORMAT_MATCH` (176 records, 175 currently Tier 2) or `FDA_ALIAS_SUPPORTED` (46, all Tier 2). Salt, hydrate and isomer distinctions are qualifier flags, not a tier.
**Why:** the implemented tiering (221 Tier 2 rows in chemicals_tiered_all_clean.csv) already uses this definition, and it is close to methodology §2.2 ("documented aliases, synonyms, or other cross-references"; §2.2 does not explicitly mention format-only matches). The earlier wording in identity_rules.md (Tier 2 = salt/hydrate/isomer qualification) was never implemented and conflicted with decision-log entry 1 ("salts and multicomponent substances are flagged, not excluded").
**Precedence added:** records with either Tier 2 status are Tier 2 even if Tier 1 criterion 3 ("documented FDA alias") would otherwise admit them. This follows from the decision and removes a contradiction found in QC.
**Effect on counts:** none. Tier 1 = 2,720, Tier 2 = 221, Tier 3 = 554 are unchanged. The amendment is dated after the 2026-11-22 tiering; it was written before any association result was seen.
**Open issues, not resolved by this entry (each needs a student decision before tier1_v1):**
1. Name agreement. Tier 1 criterion 3 and Tier 3 rule 6 require the FDA name to match the DSSTox preferred name or a documented FDA alias. Using the cleaned `canonical_name`, 1,707 of 2,720 Tier 1 records do not match `dsstox_PREFERRED NAME` exactly (case-insensitive), and 1,570 still do not after removing punctuation and spaces or comparing with `dsstox_IUPAC NAME` (the `synonyms` and `name_variants` fields are empty for all Tier 1 rows, so they added nothing). With the master's unstripped names the counts are 1,722 and 1,585. The implemented Tier 1 is CAS-based (identity_notes: "No independent chemical identity verification performed").
2. Whether a match that holds only after formatting normalization counts as a name match for Tier 3 rule 6 (affects the 175 PROVISIONAL_FORMAT_MATCH rows).
3. What counts as an "unresolved qualification" in Tier 1 criterion 5, now that salt/hydrate/isomer flags do not change the tier; and which rule places the 20 SOURCE_QUALIFIER_UNRESOLVED records in Tier 3.
4. The classified dataset has no `evidence`, `ambiguity_note` or salt/hydrate/isomer flag columns, which identity_rules.md §5–6 require.
**Who:** student (drafted by Claude for review).
**Steps affected:** Part 1 tiering documentation; Tier 2 sensitivity analysis (methodology §8.4).
**Timing:** made before any ToxCast–CTD association was examined.


## 2026-11-23 — Oil keyword rule justified (identity_rules.md §5) — DRAFT, awaiting student approval
**Decision:** records whose FDA-listed name contains the word "oil" stay in Tier 3 (Tier 3 rule 5), because a named oil is a natural mixture (UVCB), not a single defined chemical. This supplies the justified rule that identity_rules.md §5 requires before "oil" can trigger Tier 3.
**Records affected:** 45 records moved to Tier 3 by the oil keyword alone in the 2026-11-22 cleanup (44 with cleanup_note "moved to Tier 3: complex material (oil)", plus CALAMUS OIL, 8015-79-0, whose note also records an FDA status suffix); 104 more matched "oil" together with another complex-material flag (149 oil-flagged in total, all originally Tier 1). 13 further oil-named records were already Tier 3. All 162 oil-named records are Tier 3; none is Tier 1 or 2. Tier counts unchanged (2,720 / 221 / 554).
**Evidence:** of the 44 with the oil-only note, 43 have no SMILES in DSSTox (DSSTox itself records no single structure); their DSSTox names are oils ("Oils, star anise", "Lavender oil", ...).
**Name scan, flagged for student review (not changed):**
- `Chlorophyllin-Copper Complex, Oil Soluble` (11006-34-1): "oil" describes solubility, not an oil. DSSTox maps it to a defined (multicomponent salt) structure, so the oil reasoning does not apply even though the written rule catches it. Changing its tier would have to be a general rule change (for example, excluding the phrase "oil soluble"), not a single-record exception.
- `MINERAL OIL, WHITE` (8012-95-1): a UVCB, but petroleum-derived, not natural.
- `SOYBEAN OIL, EPOXIDIZED` (8013-07-8): a chemically modified oil, not a natural one.
- Borderline but consistent with the reasoning: `FUSEL OIL, REFINED` (fermentation alcohol mixture), `Tall oil (packaging)` (pulping by-product), `CEDARWOOD OIL ALCOHOLS` / `CEDARWOOD OIL TERPENES`, `GRAPEFRUIT, OIL, TERPENELESS` / `LIME, OIL, TERPENELESS` (processed fractions of an oil).
- Wording note: several oil-named Tier 3 records are not natural (mineral oil; epoxidized and hydrogenated soybean oil; methyl glucoside-coconut oil ester). "A mixture of variable or unresolved composition (UVCB)" would cover them; "natural mixture" does not. Student to decide the final wording.
**Retrospective justification:** the oil keyword was applied in the 2026-11-22 cleanup; this rule was written on 2026-11-23, after classification (identity_rules.md §5 asks for keyword effects to be defined before classification). No association result had been seen at either date.
**Reproducibility note:** the script that applied the keyword patterns in the 2026-11-22 cleanup is not in the repository. The applied match was the whole word "oil", case-insensitive, on the FDA name. The exact regular expression and field should be added before tier1_v1.
**Who:** student (drafted by Claude for review).
**Timing:** made before any ToxCast–CTD association was examined.
