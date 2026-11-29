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

## 2026-11-24 - Provenance clarifications (no analysis changes; no CTD results viewed)
- Identity file: the tiered CAS-level file was finalized 2026-11-22, before ToxCast data were joined. Tag tier1_v1 was applied retrospectively on 2026-11-24 to commit 5b0fba9 (2026-11-23 16:51:20 -0500); it was not backdated. The Part 1 cleanup scripts (clean.py, detect.py) were committed later, in e8fba36. The cleanup did not use ToxCast information: [filled 2026-11-27: no, as far as the repository shows. The committed cleanup scripts (clean.py, detect.py) and the cleaned file's columns contain no ToxCast field. The 2026-11-22 cleanup script itself is not in the repository, so this rests on those two points].
- ATAD5 (aeid 781) was moved to Category C in eligibility v1.1 because [filled 2026-11-27: the assay measures tagged ATAD5 protein abundance, but the signal rises as a general DNA-damage/replication-stress response, a stress marker under the pre-specified Category C rule; both initial reviewers had called it C] . Activity results for this endpoint [filled 2026-11-27: had been computed (endpoint states, commit 2e3843f, 16:36:56 -0500) 66 seconds before the correction (f35f56b, 16:38:02); the repository does not show whether they were looked at, and the stated reason uses assay annotation text only]. No CTD data had been opened.
- Assay review: the student first made independent calls (commit fd9eea1). The final review file instead merges independent calls by Claude (AI, disclosed) and Chloe (6e8b270). The student's file was removed from the working tree because [filled 2026-11-27: it was dropped when the merged review file was built (commit 6e8b270, message 'removed reviewer1 file'); no further reason is recorded in the repository; it was restored in 78a34be on 2026-11-24] and is kept as results/assay_review_student_original.csv. The student adjudicated all 22 disagreements (cf055c4). Agreement 43/65 (66.2%), Cohen's kappa 0.49 (results/assay_review_agreement.csv) [the original text that followed here was lost to corruption and is not reconstructed]. The audit covered flagged endpoints only, so it does not validate the unreviewed Category A endpoints.

## 2026-11-24 - Identity file first committed
- The cleaned tiered file (data/processed/chemicals_tiered_all_clean.csv) was not committed until 2026-11-24. Its modification date was [filled 2026-11-27: not recorded; the file is present in commit 4a77cd0, 2026-11-22 22:39:35 -0500, also the target of tag tier1_file_v1] and its SHA-256 is [filled 2026-11-27: 725ac7b079711f9b29a903073f0b69805dd679732973c3ea1043eef141c21787, identical at 4a77cd0, at e98f395 and today]. It was used as the identity file for Parts 2 and 3 from 2026-11-22. Tag tier1_v1 marks its first commit; it is not a freeze made before ToxCast was joined.
- The identity cleanup did not use ToxCast information: [filled 2026-11-27: no, as far as the repository shows. The committed cleanup scripts (clean.py, detect.py) and the cleaned file's columns contain no ToxCast field. The 2026-11-22 cleanup script itself is not in the repository, so this rests on those two points].

## 2026-11-24 - Superseded pre-cleanup files
- data/processed/chemicals_tier1.csv (3,100 rows) is the Tier 1 list before the 2026-11-22 cleanup moved 380 complex materials to Tier 3. Renamed superseded_chemicals_tier1_pre_cleanup.csv. scripts/02_tier_chemicals.R, which reads it, is superseded. All ToxCast steps (03_load_toxcast.py, 07a_assay_inventory.py) use chemicals_tiered_all_clean.csv (Tier 1 = 2,720).
- results/tier1_audit_sample_50.csv was drawn from the pre-cleanup list. It is not used as the identity-accuracy estimate for the final Tier 1; a new sample will be drawn from the analysis population.

## 2026-11-24 - Population and zero-gene-record rule (frozen before any ToxCast-vs-CTD association is viewed)
- Primary population: Tier 1 chemicals with at least one usable ToxCast Category A result AND an accepted CTD chemical link (n = 426 per results/funnel_ctd_link.csv).
- Coding: for a chemical-gene pair, CTD evidence = 1 if CTD has at least one curated human interaction for that chemical and gene (at the compatibility level being analyzed), otherwise 0, read as "no curated human evidence", not as proof of no effect. A linked chemical with no human gene interactions at all (199 of 426) stays in the primary population, with all its pairs coded 0.
- Chemicals with no accepted CTD link (360 Category A chemicals) are outside the population. They are described as "not linked to CTD", never as "no evidence".
- Sensitivity analysis S1 (pre-specified): repeat the analysis only on chemicals with at least one human gene interaction (n = 227).
- Reporting: both analyses are reported whatever the result. [Reconstructed 2026-11-27 from the surrounding text; the original wording was lost to corruption:] The population favors well-studied chemicals, so conclusions apply to curated food-use chemicals.

## 2026-11-24 - DSSTox-CTD chemical crosswalk (Step 4.4)
- Method: CAS exact match (check-digit validated) of Tier 1 chemicals to CTD_chemicals. 128 CAS matches with differing names were reviewed.
- Review: AI desk screen of all 128 rows (file text only). Student verified all 9 flagged rows and a random 10 of the other 119 (seed 20261124) on the CTD site; 10 of 10 random rows matched. The remaining 109 rows are AI-screened only and are described that way in Methods.
- Outcome: 126 accepted, 1 excluded (DTXSID9022360), 1 ambiguous (DTXSID8034085, CTD record is a class term).
- Funnel: 2,720 Tier 1; 716 CAS-matched to CTD; 608 accepted links; 426 Category A with accepted link; 227 of those with human gene records.
- Scope: no change. Section 11 descriptive fallback retained. No ToxCast-vs-CTD association has been viewed.
- Open: DTXSID7042061 (pichtosin; CTD record is a mixture) is accepted by the student; flagged as a limitation.

## 2026-11-24 - Residual identity check (CompTox Dashboard) and exclusions v1
- Rule: keep only a defined single compound whose DSSTox record is the same substance as the FDA-listed entry.
- Checked 5 chemicals. Excluded 4: DTXSID9022360 (FDA entry is the ethoxylate; record is the monomer), DTXSID0041721 (UVCB/mixture), DTXSID8034085 (polymer), DTXSID8047501 (methylpolysilicone polymer; dashboard shows a monomer fragment).
- Kept 1: DTXSID7024906 (D&C Yellow No. 11): single structure; substance type not shown; CAS 8003-22-3 is a commercial-dye CAS. Weaker keep, flagged as a limitation.
- Exclusions are in data/processed/identity_exclusions_v1.csv and are applied when the analysis population is built. The identity file and the crosswalk are unchanged.
- No ToxCast-vs-CTD association has been viewed.

## 2026-11-24 - Analysis-plan freeze, part 1 (before any ToxCast-vs-CTD association is viewed)
- Agreement metric: for each compatibility level, report the 2x2 counts (ToxCast active vs CTD curated), raw agreement and Cohen's kappa, with chemical-clustered bootstrap 95% CIs. Prevalence is reported next to every kappa because the base rates are very unbalanced.
- Null model: permutation null that shuffles CTD labels across genes within each chemical, which holds each chemical's number of curated genes fixed. 10,000 permutations, seed 20261124.
- Multiple testing: Benjamini-Hochberg at 5% FDR across the pre-specified assay families (assay_source | design_type) and the three compatibility levels. Unadjusted and adjusted results are both reported.
- Literature-volume measure: log(1 + number of CTD PubMed IDs per chemical), from ctd_pubmed_counts_v1.parquet. It is used as a covariate in the models and as a stratifier in a sensitivity analysis.
- Minimum assay-opportunity rule: rule fixed before viewing the distribution was N = 2 unless fewer than 100 of the 198 genes remained, in which case N = 1. Observed (association-blind): 292 Category A assays, 198 genes; genes kept at N=1: 198, N=2: 83, N=3: 8. N = 2 leaves fewer than 100 genes, so the primary analysis uses N = 1.
- Sensitivity: N = 2 (83 genes). N = 3 (8 genes) is reported as a count only because it is too small to analyze (changed from the originally planned N = 1 and 3, logged before any results).
- Limitation: 115 of 198 genes (58%) are measured by a single assay, so activity for those genes cannot be separated from assay-specific artifact.
- Tag note: chem_link_v1 was first created on commit c58fa1c and then moved to a30924b, before this entry was committed; it is re-created once more on the commit that contains this entry.
- No ToxCast-vs-CTD association has been viewed at the time of this entry.

## 2026-11-23 — Tier 2 definition amended (identity_rules.md) — FINAL (decided 2026-11-27; see entry "2026-11-27 - Housekeeping")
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



## 2026-11-23 — Oil keyword rule justified (identity_rules.md §5) — FINAL (decided 2026-11-27; see entry "2026-11-27 - Housekeeping")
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

## 2026-11-24 - Freeze part 2: amendments A-C, identity audit v2, synonym rescue (before any ToxCast-vs-CTD association is viewed)
- Amendment A (permutation null): shuffling is restricted to the genes ToxCast measured for that chemical (its opportunity set under N = 1), so the null respects what could be observed in both sources. This refines the part 1 wording, which shuffled across genes without that restriction.
- Amendment B (primary inference): the primary test of the literature-volume hypothesis is the cross-classified mixed logistic model (chemical and gene random intercepts, assay-opportunity covariates). Cohen's kappa, the permutation null and the 2x2 tables are descriptive companions. Reason: agreement can arise because both sources concentrate on the same well-studied genes; gene random intercepts address this and the permutation null does not.
- Amendment C (volume sensitivity): the literature-volume effect is reported with and without adjustment for the chemical's number of curated human genes, because more literature mechanically yields more curated genes.
- Order of work: synonym rescue first, then identity audit v2, so the audit samples the final analysis population.
- Synonym rescue: Tier 1 Category A chemicals with no accepted CTD link are matched to CTD chemical names and synonyms by exact match after lower-casing and whitespace collapse only (no fuzzy matching, no CAS edits). Run once. Every hit is verified by the student on the CTD page; accepted only if the CAS is consistent or the substance clearly matches, otherwise excluded or ambiguous. Counts are reported whether or not any rescue succeeds.
- Identity audit v2: n = 60 drawn at random (seed 20261125) from the final analysis population (Tier 1, accepted CTD link, Category A result, not in exclusions). Two human reviewers label independently from the written protocol (ok / wrong_substance / not_single / unsure). An AI desk screen is run beforehand and disclosed but is not counted as a reviewer. Report the error rate with a 95% Clopper-Pearson interval and Cohen's kappa. Rows both reviewers label wrong_substance or not_single go to exclusions v2. If 6 or more of 60 are errors (10% or more), run the residual rule scan on the whole analysis population and re-audit before Part 6.
- No ToxCast-vs-CTD association has been viewed at the time of this entry.

## 2026-11-24 - Amendment D: DTXSID validation and rescue route (before any association is viewed)
- CTD_chemicals carries its own DTXSID column. Two uses, both exact-match and run once: (1) validate every accepted CAS link by comparing CTD's DTXSID with ours; disagreements are reviewed by hand and reported. (2) The synonym rescue tries an exact DTXSID match first and an exact normalized name or synonym match second (lower-case and whitespace collapse only; no fuzzy matching, no CAS edits).
- Every rescue hit is verified by the student on the CTD page before it counts. A rescued link may not share a CTD ID with any other accepted chemical.
- Output: data/processed/dsstox_ctd_chem_crosswalk_v2.csv and results/funnel_ctd_link_v2.csv. The v1 crosswalk is kept unchanged.
- No ToxCast-vs-CTD association has been viewed at the time of this entry.

## 2026-11-24 - Amendment E: pre-set triage of the 133 rescue candidates (before any candidate is hand-verified)
- Candidates from scripts/10_ctd_rescue.py: 133 chemicals (2 matched by DTXSID and name, 131 by name only). Validation of v1 links: 472 of 472 accepted CAS links with a CTD DTXSID agree with ours (210 CTD records have no DTXSID).
- Rule 1, automatic exclusion (26 rows): CTD lists a CAS that differs from ours and CTD's DTXSID is not ours, or CTD lists a DTXSID that differs from ours. Conflicting identifiers mean the name match is not trusted.
- Rule 2 (2 rows): matched on DTXSID. The student verifies each on the CTD page.
- Rule 3 (105 rows): matched on exact normalized name only, with no CAS or DTXSID in the CTD record. An AI desk screen reads the names only (class terms, mixtures, salts, generic MeSH terms) and is disclosed as such. The student verifies every flagged row plus a random 10 of the rest (seed 20261124). The unflagged remainder is AI-screened only and is described that way in Methods. Accepted only if the name match is exact and no identifier conflicts.
- Primary analysis population: v1 links plus every verified rescue link. Pre-specified sensitivity analysis S2: the same analysis using only identifier-confirmed links (v1 plus DTXSID-matched rescues), leaving out name-only rescues.
- Counts at each step are reported whatever they are.
- No ToxCast-vs-CTD association has been viewed at the time of this entry.

## 2026-11-24 - Repository tidy for review (no analysis changes; no CTD results viewed)
- No file was deleted. Files superseded by a later version were renamed with a `superseded_` prefix, following the convention set in the 2026-11-24 "Superseded pre-cleanup files" entry:
  - `results/funnel_stage1.csv` -> `results/superseded_funnel_stage1_pre_cleanup.csv` (reports the pre-cleanup Tier 1 = 3,100; `results/funnel.csv` is authoritative).
  - `results/study_population_v0.csv` -> `results/superseded_study_population_v0.csv` (first-pass population of 3,276 records; the frozen population is n = 426).
  - `scripts/02_tier_chemicals.R` -> `scripts/superseded_02_tier_chemicals.R` (reads the renamed pre-cleanup list, so it no longer runs; a header note records this).
  - `scripts/python/07_cytotox_classify.py` (earlier draft) -> `scripts/python/superseded_07_cytotox_classify_agent_draft.py`; `scripts/07_cytotox_classify.py` is the live classifier.
- `results/assay_review_student_original.csv` restored from commit `fd9eea1`. The 2026-11-24 provenance entry states that the student's original reviewer-1 calls are kept, but the file had been removed from the working tree in `6e8b270` and was only reachable in history.
- `01_inspect_source_columns.R` moved from the repository root to `scripts/01_inspect_source_columns.R`. Its one output path was updated to the renamed `superseded_study_population_v0.csv`. No analysis code was changed.
- `data/processed/.DS_Store` untracked (macOS directory metadata, already in `.gitignore`).
- Added `docs/FILE_MANIFEST.md`, which names the authoritative file for each step, lists the frozen tags, and records that `data/processed/assay_eligibility_v1.csv` currently holds the v1.1 table (ATAD5 as Category C); the v1 table is reachable at tag `assay_elig_v1`.
- Rewrote `README.md`, which had been a placeholder line.
- Still open and not addressed here: `docs/ncisc_rules.md` is absent; `results/assay_review_agreement.csv` (45 endpoints moved out of Category A) disagrees with this log (44 of 65); the placeholders `[REASON]`, `[DATE]`, `[HASH]`, `<hash>` and `[filled 2026-11-27: no, as far as the repository shows. The committed cleanup scripts (clean.py, detect.py) and the cleaned file's columns contain no ToxCast field. The 2026-11-22 cleanup script itself is not in the repository, so this rests on those two points]` above; two corrupted sentences in the 2026-11-24 provenance and population entries; `docs/data_dictionary.csv` has never been committed.
- No ToxCast-vs-CTD association has been viewed.

## 2026-11-25 - compat_v1 re-tagged
The first compat_v1 tag pointed at a commit whose results/compat_agreement.csv had blank final_decision and
final_rationale columns. The filled file (final_decision for all 19 classes, crosswalk_use) was committed and
compat_v1 was deleted and recreated on the commit containing it. Final labels are unchanged from the reviewed
decisions (Primary: C01, C02, C05, C09, C13, C16; Related: the other 13; C18/C19 excluded from analysis).

**026-11-25 - Amendments F to J (committed together; each states what had been viewed when it was written)**

These five entries were committed in one commit on 2026-11-25, after scripts 12, 12b and 12c had been run and before step 13 (scripts/13_descriptive_analysis.py) was run. Only marginal counts (pair and observation coverage, outcome counts, feasibility diagnostics) had been viewed. No ToxCast-vs-CTD association (no cross-tabulation of activity by CTD outcome, agreement statistic, permutation or model) had been computed or viewed.

Amendment F: pair-level definitions (partly superseded by Amendment H)

Written after scripts/12_build_pair_table.py was first run (results/pair_table_counts.csv existed) and before any association was computed. Population: accepted CTD link, at least one ToxCast Category A result, not in identity exclusions (n = 523). Compatibility levels (compat_v1 final labels): primary = classes labelled Primary (C01, C02, C05, C09, C13, C16); primary_related = Primary + Related classes; C18 and C19 excluded. Pair activity (binary, "strict"): 1 if at least one endpoint is strict_gene_specific_active; 0 if no endpoint is active under any cytotoxicity class and at least one is inactive_evaluable; otherwise indeterminate. Variants: lower-bound (sensitivity_gene_specific_active) and unfiltered (unfiltered_active). Minimum assay opportunity: >= 1 evaluable endpoint (primary), >= 2 (sensitivity), >= 3 count only. Covariates: number of evaluable endpoints; log(1 + unique CTD PubMed IDs per chemical); number of curated human genes per chemical. Sensitivity populations: S1 (chemicals with >= 1 human gene interaction); S2 (identifier-confirmed links only, excluding name-only rescues). Observed coverage at that time: primary level 454 pairs with defined activity and 11 with a CTD record (1 pair with >= 2 evaluable endpoints); primary_related 6,005 and 123 (643 pairs with >= 2 evaluable endpoints). Superseded by Amendment H: the pooled-pair unit and pooled CTD outcome (replaced by the relationship-specific observation) and the binary pair activity as primary measure.

Amendment G: inferential level (WITHDRAWN by Amendment H)

G proposed making primary_related the inferential level because only 11 pairs at the strict level had a CTD record. On review against the research methodology (sections 5.2, 5.4 and 11), moving the inferential level to Related classes after seeing marginal counts relaxes the compatibility rules, which the methodology forbids. G was therefore withdrawn before any association was computed and no analysis was run under it.

Amendment H: realignment with the research methodology
Unit: chemical-gene-relationship observation (relationship = CTD category supported by the endpoints, Binding or Activity), with a shared chemical-gene pair identifier. Not pooled across relationships.
Primary activity measure: family-balanced activity proportion A (mean over represented assay families of active/evaluable endpoints, strict gene-specific activity), with endpoint count N and family count F retained. Inconclusive endpoints and active endpoints flagged by the cytotoxicity assessment are excluded from the denominator and are not counted as inactive. Observations with no evaluable endpoint are not analyzed. Lenient (sensitivity_gene_specific_active) and unfiltered (unfiltered_active) variants are sensitivity definitions.
Primary CTD outcome: 1 if CTD has a curated human record for the pair whose ctd_type equals the observation's relationship category. Identifier-only correspondence (records for the pair exist only under another ctd_type) is reported descriptively and is not a positive outcome.
Primary analysis level: Primary-class endpoints only (strict compatibility; C01, C02, C05, C09, C13, C16). Related classes (C03, C04, C06-C08, C10-C12, C14, C15, C17) are secondary analyses; C18 and C19 are excluded.
The cross-classified mixed logistic model (methodology 7.2) is the candidate. An association-blind feasibility assessment (7.3, 7.6, 11) decides whether it is estimable. If not, the primary analysis is narrowed to a descriptive evidence-coverage analysis, and the Related-class analyses are exploratory with no confirmatory claims.
Amendment I: outcome of the association-blind feasibility assessment

Source: results/feasibility_v1.csv (scripts/12b_build_obs_table.py, 12c_feasibility.py), which relates neither activity nor any activity summary to the CTD outcome. Findings: strict level 454 observations, 6 CTD-positive, 3 informative chemicals, 3 informative genes, 0 informative pairs; Primary+Related 6,115 observations, 76 CTD-positive, 47 informative chemicals, 15 informative genes, 1 informative pair, activity > 0 in 3.6% of observations. Median endpoint count and median family count are 1, so the family-balanced measure reduces to a simple active/inactive flag in practice and the family-count covariate is not estimable at the strict level. Decisions: (1) Strict level: the mixed model is not estimable; per methodology section 11 the primary analysis is a descriptive evidence-coverage analysis (counts, CTD representation by activity status with exact CIs and a chemical-clustered bootstrap, identifier-only reporting); no confirmatory claim. (2) Primary+Related: exploratory secondary analysis; a simplified cross-classified logistic model (chemical and gene random intercepts, activity, log endpoint count; family count dropped if constant) with convergence, separation and influence diagnostics; if it fails, a chemical-clustered logistic model; labelled exploratory. (3) Kappa, 2x2 tables, the restricted permutation null (Amendment A) and literature-volume reporting (Amendment C) are descriptive companions. (4) Sensitivity analyses (lenient and unfiltered activity, endpoint-weighted activity, simple-only CTD records, S1, S2, N >= 2) are reported descriptively at both levels.

Amendment J: specification of the step 13 descriptive analysis (written before it was run)

Active flag = A > 0 (strict primary; lenient and unfiltered as sensitivity) among observations with at least one evaluable endpoint. Outcome = CTD record of the same relationship (y); y_simple excludes bracketed compound interactions. Reported per scope (primary = strict, descriptive; primary_related = exploratory): 2x2 counts; risk of CTD representation among active and not-active observations with exact Clopper-Pearson 95% CIs; risk difference, Cohen's kappa and raw agreement with chemical-clustered bootstrap 95% CIs (2,000 resamples, seed 20261125); Fisher exact p; prevalence of activity and of y. Restricted permutation null: y shuffled across observations within each chemical (Amendment A), 10,000 permutations, seed 20261124, statistic = risk difference; a companion shuffles within chemical x relationship. Family tests: observations built from exactly one assay family, Fisher exact per (scope, family), Benjamini-Hochberg 5% FDR across all tests; multi-family observations are counted and excluded from these tests. Subset and sensitivity analyses: N >= 2, S1, S2, each relationship, lenient and unfiltered activity, simple-only outcome, literature-volume tertiles. Identifier-only observations are reported by activity status. Definitions will not be changed after results are seen; any addition will be logged as a new amendment with its reason.

**2026-11-25 - Amendment K: specification of the step 14 exploratory model (written before it was run)**

Implements Amendment I item 2. Data: Primary+Related observations with at least one evaluable endpoint (obs_table_v1.csv, scope primary_related). The strict level is not modelled (Amendment I). Outcome y = CTD record of the same relationship. Predictors: within-chemical activity (A minus the chemical's mean A) and between-chemical activity (chemical mean A), log(1 + endpoint count), relationship category; random intercepts for chemical and gene. Family count is not used (median 1). Reported effect: odds ratio per 0.10 increase in within-chemical activity with Wald 95% CI. Model A: as above. Model B: adds standardized log(1 + unique CTD PubMed IDs per chemical). Model C: adds standardized log(1 + curated human genes per chemical) (Amendment C: with and without gene-count adjustment). Model D: binary active flag (A > 0) instead of the decomposition, with log endpoint count, relationship and literature volume. Each model is also fitted as a logistic regression with chemical-clustered standard errors, reported alongside, and used as the reported estimate if the mixed model fails or is singular. Diagnostics reported: convergence messages, singular fit, variance components, largest coefficient and standard error (separation). All results are exploratory; no confirmatory claim. Model forms will not be changed after results are seen; any addition will be logged as a new amendment.

## 2026-11-26 - Amendment L: post-hoc exploratory extension (hurdle model + evidence-gap priority table)

**Written after step 13, step 14 and step 16 results had already been viewed.** This is not a
blind pre-specification like Amendments F-K; it is disclosed here as a secondary,
hypothesis-generating extension motivated by an already-seen finding, not a confirmatory
analysis. The paper must describe it as post-hoc.

Motivation: in Amendment K's step 14 models, literature volume (log unique CTD PubMed IDs) has
a far larger association with CTD representation than ToxCast activity, and the between-chemical
activity odds ratio drops from 1.87 to 1.39 once literature volume is added (results/step14_models.csv).
This suggests "no CTD record" may conflate two different things: a chemical-gene pair that has
never been studied in the curated literature, and one that has been studied but did not yield a
matching record. The extension below separates these.

**Part 1 - two-part ("studied" / "confirmed given studied") model.**
- New outcome `y_studied`: 1 if CTD contains *any* curated human interaction record for the
  chemical-gene pair, of any relationship type (compatible match or identifier-only), else 0.
- New outcome `y_confirmed`: among observations with `y_studied = 1` only, 1 if the existing
  Amendment H outcome `y` (relationship-matched record) is 1, else 0.
- Step 1 model: `y_studied ~ within-chemical activity + between-chemical activity + log(1 + endpoint
  count) + relationship + literature volume`, chemical and gene random intercepts, clustered-SE
  logistic fallback - same form as Amendment K Model B.
- Step 2 model: identical predictor set, fit on the `y_studied = 1` subset only, outcome
  `y_confirmed`.
- Scope: Primary+Related level only (same reasoning as Amendment I: strict level has too few
  informative chemicals/genes for any model). Reported as exploratory, no confirmatory claim.
- Diagnostics (convergence, singular fit, variance components, separation) reported exactly as
  in Amendment K.
- Model/covariate forms will not change after results are seen; any addition is a new amendment.

**Part 2 - evidence-gap priority table.**
- Descriptive only, not a model and not an inferential claim.
- Population: observations with `A > 0` (ToxCast-active, strict definition) and `y_studied = 0`
  (no CTD record of any kind for the pair) - i.e., chemicals/genes with an experimental signal
  and zero curated literature footprint.
- Sort order (fixed before the table is built): (1) activity A descending, (2) evaluable endpoint
  count descending, (3) literature volume ascending (chemicals with fewer total CTD PubMed IDs
  sort first, as the least-studied).
- Reported separately for the strict and Primary+Related scopes, full qualifying list in the
  supplementary table, top 25 of each in the paper body.
- Purpose is to give Vivek's discussion a concrete, citable list of specific chemical-gene pairs
  worth flagging for future literature curation - not to rank or score anything inferentially.

Implementing script: `scripts/17_posthoc_extension.py`, reading `data/processed/obs_table_v1.csv`
and the pair-level literature-volume fields already computed for step 14. Outputs:
`results/step17_hurdle_model.csv`, `results/step17_hurdle_diagnostics.csv`,
`results/step17_evidence_gap_priority.csv`. To be drafted by `pipeline-builder` and checked
independently by `analysis-reviewer` before either the script or its outputs are committed to
`main`, per the existing writer/reviewer split in `CLAUDE.md`. **Not yet reviewed or approved by
Vivek or Chloe** - this amendment records the spec Claude drafted at Chloe's direction; it is a
proposal awaiting their sign-off, not a decision already made. [DISCLOSE in paper, once approved:
this extension was proposed after the step 13/14 results were known, with the amendment text and
implementing code drafted by AI (Claude) at Chloe's direction; state here whatever Vivek's and
Chloe's actual review of it turns out to be, not what is written above.]

## 2026-11-26 - Amendment L, two reviewer-flagged points decided by Chloe

`analysis-reviewer`'s independent check of the `scripts/17_posthoc_extension.py` draft (confirming
Amendment L's `y_studied` derivation is correct, and the R/lme4 delegation is numerically faithful
to step 14) raised two points not settled by Amendment L's original text. Chloe decided both;
Vivek has not yet reviewed either the amendment or the script, and Amendment L is still not
approved as a whole.

1. Standardization of `lit` (literature volume) and `logN` (log endpoint count) in the Step 2
   ("confirmed, given studied") model: Step 2 will reuse Step 1's scale (mean/SD computed on the
   full Primary+Related modeling data), not recompute its own scale on the smaller Step 2 subset,
   so that Step 1 and Step 2 odds ratios for the same predictor are on the same units and
   comparable - consistent with how A_within/A_chem_mean are already carried through unchanged
   from the full-scope computation.
2. An Amendment-I-style feasibility check (informative chemical/gene counts, mirroring
   `results/feasibility_v1.csv`'s columns) will be added for the Step 2 (`y_studied==1`) subset
   and reported before any Step 2 odds ratio is treated as reportable, given the reviewer's
   finding that the already-frozen step 14 model shows separation-like symptoms (gene variance
   58-75) at roughly 37x Step 2's expected sample size, and the script as drafted had no
   equivalent upfront check.

Still outstanding before Amendment L is approved: Vivek's review of the amendment and the script;
the `rank_within_scope`/`top25` single-file encoding of the evidence-gap table (reviewer item 4,
not yet decided); final confirmation of the `y_studied` derivation and R-subprocess approach
(reviewer verified both correct, but Amendment L still records them as pending explicit sign-off).

## 2026-11-27 - Amendment L cleared to run

The pending sign-off steps above no longer block the work. The `rank_within_scope`/`top25`
single-file encoding of the evidence-gap table is accepted as drafted, and the `y_studied`
derivation and R-subprocess approach are accepted as the reviewer verified them. The script may be
run and `results/step17_*` committed. Amendment L remains a post-hoc extension, proposed after the
step 13/14 results were known, with the amendment text and implementing code drafted by AI (Claude).

## 2026-11-27 - Amendment L executed (step 17)

- Ran `scripts/17_posthoc_extension.py` (calls `scripts/17_hurdle_models.R`) on `data/processed/obs_table_v1.csv`. Both are new; nothing frozen was changed.
- `y_studied` = relationship-matched `y` or `identifier_only` (the two are disjoint in the data); `y_confirmed` = `y` among studied pairs. Step 1 and Step 2 both use Step 1's mean/SD for `lit` and `logN` (Amendment L decision 1). `logN` is standardized here, unlike step 14's raw `log1p(N)`, so its odds ratio is per 1 SD. A pure rescaling.
- Feasibility (decision 2): Step 1 has 6,115 observations, 164 studied, 68 informative chemicals and 39 informative genes. Step 2 has 164 observations, 76 confirmed, 14 informative chemicals and 13 informative genes. Step 2 is therefore thin and its odds ratios are treated as exploratory only.
- Result summary (mixed model): literature volume is the strongest predictor of being studied (OR about 5.0 per SD). Activity is not associated with being studied (within-chemical OR 1.02 per 0.10 A). Given studied, between-chemical activity is associated with a relationship-matched record (OR 1.64 per 0.10 A, CI 1.07-2.50; clustered logistic 1.35) and literature volume is inversely associated (OR 0.32). Both fits were non-singular. Gene variance is large (1.7-1.8) so separation is possible; the clustered-SE logistic is reported alongside.
- Evidence-gap table: 88 strict and 191 Primary+Related observations are ToxCast-active with no CTD record of any kind. The single-file `rank_within_scope`/`top25` encoding is used as drafted.
- Post hoc: proposed after the step 13/14 results were known. Code and amendment text drafted with AI assistance (Claude).

## 2026-11-27 - Completion pass (AI-assisted)

- Added `scripts/17_*` results (see the entry above), `docs/data_dictionary.csv` (all 37 `obs_table_v1.csv` columns), `requirements.txt`, and `tests/test_pipeline.py` (11 checks, all passing).
- Pulled from `backup-untracked` as individual files only: `results/compat_assay_class_inventory.csv`, `compat_ctd_vocab_counts.csv`, `compat_overlap_counts.csv`, and the four `results/tier1_*` review files. Not re-verified: the CTD parquet they depend on is not in the repository. The other branch files (`11c_evidence_sheet_v3.py`, `11d_original_docs.py`, `03_cytotox_classify.py`, the evidence-sheet markdown files) were left on the branch as superseded drafts.
- Paper: the family-level result in `manuscript.md` section 3.5 now cites `results/step13_family_tests.csv`. The Discussion (4.1-4.4) and `abstract.md` were drafted by AI (Claude) from the committed results; they are drafts for the authors to revise. The two `[DISCLOSE]` markers in section 2 are left for the authors, as they must describe who actually did what.
- Not done: Tier 1 spot check against the CompTox Dashboard (needs web lookups), `docs/tier_rules.md` (covered by `docs/identity_rules.md`), `docs/audit_plan.md`, and the sensitivity/validation sections of the methodology that have no scripts yet (sections 8.4-8.5, 9).

## 2026-11-27 - Amendment M: FDA regulatory-status flag (23 Tier 1 chemicals)

- Found in `results/funnel.csv` step 7 (marked decision pending) and `fda_status_flag` in `data/processed/chemicals_tiered_all_clean.csv`: 23 Tier 1 chemicals flagged PROHIBITED, NLFG or DELISTED (plus PROHIBITED_WITH_EXCEPTIONS rows included in the count); 13 of them are in the 523-chemical analysis population. No external lookup was needed.
- Decision: keep them in the primary analysis. `docs/identity_rules.md` states that tiers describe identity confidence and not regulatory approval; ToxCast bioactivity and CTD curation do not depend on current permitted status. Excluding them is reported as a sensitivity analysis (`results/step16_flagged_sensitivity.csv`, `results/step18_identity_sensitivity.csv`): strict risk difference 0.058 to 0.040, Primary+Related 0.067 to 0.057, same direction.
- Viewed before this decision: step 13, 14, 16 and 17 results. This is a post hoc resolution of an item that was open since 2026-11-22. `results/funnel.csv` step 7 status updated from `decision_pending`.

## 2026-11-27 - Steps 18-20: methodology 8.4, 8.5 and 9 implemented (post hoc, AI-assisted)

- `scripts/18_identity_sensitivity.py` (8.4): flagged-chemical exclusion and identifier-confirmed-only, with cluster bootstrap CIs; Tier 2 could not be estimated: endpoint states were only ever built for Tier 1 (0 Tier 2 rows), 74 of 221 Tier 2 chemicals have an accepted CTD link. A Tier 2 estimate needs the ToxCast load and endpoint steps rerun on raw data (not in the repository). Tier 3 is not added, per methodology.
- `scripts/19_model_spec_sensitivity.R` (8.5): crossed mixed model (primary form), conditional logistic stratified by chemical with gene-clustered SE (47 informative chemicals), and two-way cluster-robust logistic. Within-chemical OR per 0.10 A: 1.095, 1.040, 1.037, all with CIs spanning 1. All three are reported; none is selected.
- `scripts/20_validation.py` (9): computational checks all pass (11 of 11, including independent reproduction of the frozen step 13 2x2 tables); reviewer agreement (compat kappa 0.883, assay category kappa 0.489, identity audit 60 of 60); leave-one-chemical-out risk difference 0.056 to 0.075 around 0.067. ER/AR case study is descriptive: ESR1 has 80 observations with 4 active, AR 394 with 2 active, and no standard ER/AR reference chemical (for example bisphenol A, genistein, flutamide) is in the analysis population, so no reference-chemical validation is possible. Family-balanced and endpoint-level activity give identical values because most observations have one assay family.

## 2026-11-27 - Amendment N: multi-agent exploratory extension (steps 21A-21D), declared before any of it is run

- Post hoc and exploratory: all steps 13-20 results have been viewed. Four independent questions, each owned by one subagent, registered in `docs/novel_analysis_registry.csv` before work starts: 21A literature-adjusted expected CTD representation, 21B potency vs representation, 21C cytotoxicity-burst concordance, 21D functional-use class gaps.
- Rules fixed in advance: each agent writes only its own `scripts/21<letter>_*` and `results/step21<letter>_*`; reads only committed frozen inputs; never reads another agent's outputs; reports every test it ran (`n_tests_run`) and all results, not only significant ones; uses Primary+Related observations (same scope as step 14/17) with the strict activity definition; no covariate or model form is changed after seeing results. A multiplicity note is carried into the paper (4 families of exploratory tests).
- Checking loop: `scripts/21_agent_loop_check.py` (repeated questions, scope violations, cross-reading, missing deliverables, contradictory conclusions) runs after each agent and before synthesis. Contradictions are reconciled in a dated entry, not by deleting results.
- AI involvement: agents are Claude subagents; the question selection, scripts and interpretations are AI-drafted.

## 2026-11-27 - Steps 21A-21D completed; synthesis (Amendment N)

- Loop check (`scripts/21_agent_loop_check.py`) passed after each agent: no repeated questions, no scope violations, no cross-reading, all deliverables present, no contradictory directions (all four directions are 0). 29 exploratory tests in total (2, 6, 12, 9 -- 21A, 21B, 21C, 21D); none significant.
- Deviations reported by the agents: 21D's first global test across all classes was degenerate (classes with 0-2 active observations), so it was restricted to classes with at least 5 active observations from at least 3 chemicals (p = 0.53); that first run is not counted in `n_tests_run`. 21B's chemical + gene mixed model was not estimable (variances in the thousands) and was flagged, not used.
- Synthesis written as manuscript section 4.5: ToxCast activity, potency, burst-flag status and use class add no detectable information about CTD representation beyond literature volume. This is an interpretation of null, low-power results. The one tension, Amendment L step 2 (OR 1.64 given studied), is stated in the text and not resolved.
- Not done: the `step17`-`step21` git tags could not be pushed (server returned 403 on tag pushes from this environment); they exist only locally. Push them with `git push origin --tags` from a machine where it works.
- AI involvement: the four analyses were designed and written by Claude subagents; interpretation drafted by Claude.

## 2026-11-26 - Amendment O: Tier 2 identity sensitivity (8.4) and ER/AR reference check (9.3), declared before either is run

- Date note: dates here follow the local machine clock; some earlier AI-session entries are dated 2026-11-27.
- Viewed beforehand: all Tier 1 results (steps 13-21). No Tier 2 activity or Tier 2 activity-by-CTD result, and no ER/AR reference list, had been viewed. Post hoc and exploratory.
- Tier 2 inputs: the registered `mc5-6_winning_model_fits-flags_invitrodbv4_3_AUG2024.csv`, taken from EPA's v4.3 `INVITRODB_SUMMARY.zip` (accepted only if its SHA-256 matches `docs/data_versions.csv`), and the committed `data/processed/ctd_pubmed_counts_v1.parquet` for CTD presence. Before use, that parquet reproduced `y`, `identifier_only` and `n_human_genes` for all 12,151 Tier 1 observations with 0 mismatches. It cannot provide `y_simple` or chemical-level PubMed counts, so those are not reported for Tier 2.
- Tier 2 rules: the frozen scripts 03, 06, 07 and 12b are run unchanged in a temporary folder, with Tier 2 chemicals in place of Tier 1; same eligibility, compatibility classes, cytotoxicity rules, identity exclusions, and accepted CTD links. The same harness is first run on Tier 1 and compared with the committed tables. Nothing frozen is overwritten.
- Tier 2 reporting: risk difference (strict activity) with chemical-cluster bootstrap CI, for Tier 2 alone and Tier 1 + Tier 2, both scopes. Reported whatever the result. The Tier 1 primary result is not changed.
- ER/AR: use only EPA's literature reference lists and pathway scores shipped in the same archive (`endocrine_models/`). Report how many reference chemicals are in the study population and whether study-level ESR1/AR activity agrees with the reference call. Descriptive only.
- AI involvement: designed, coded and run by Claude.

## 2026-11-26 - Steps 22 and 23 run (Amendment O results)

- Run on the student machine, which has `data/raw/`. The `mc5-6` file and three `endocrine_models/` files were extracted from EPA's v4.3 `INVITRODB_SUMMARY.zip` using partial downloads (CRC checked). The `mc5-6` SHA-256 matches the registered value exactly. The three endocrine files were added to `docs/data_versions.csv` on the same day they were first read.
- Step 22 reproduction check: 133,662 endpoint-state rows and 12,151 observations rebuilt from raw with 0 mismatches (`results/step22_reproduction_check.csv`).
- Step 22 Tier 2: 221 chemicals, 73 in ToxCast, 65 with evaluable Category A, 25 in the analysis population. Primary+Related risk difference: Tier 2 -0.009 (15 active, 0 CTD-positive among them), Tier 1+2 0.062 (0.031-0.104), Tier 1 0.067. Primary conclusion unchanged. This replaces the earlier statement that Tier 2 could not be estimated; step 18 outputs are left as they were.
- Step 23: this replaces the earlier statement that no reference-chemical check was possible (that was based on a short name list). ESR1: 3/12 literature-positive vs 1/35 literature-inactive active; AR: 1/2 vs 0/78. Descriptive, few positives.
- `__pycache__` folders committed by an earlier AI session were removed from git tracking (local files kept) and added to `.gitignore`.

## 2026-11-27 - Housekeeping: placeholders, endpoint count, draft amendments finalized (AI-assisted)

- **Viewed before this entry:** all results through step 23. None of the decisions below changes a count, a tier, or a rule applied to data, so none can affect any result.
- **Placeholders filled** inline in the 2026-11-24 entries, each marked "filled 2026-11-27" and backed by commit history: tier1_v1 target commit `5b0fba9`; ATAD5 reason and timing; why the student review file was removed; the identity file's hash and date; the two "did the cleanup use ToxCast information" lines. For those two, the answer is "no, as far as the repository shows" (committed scripts and file columns have no ToxCast field; the original 2026-11-22 cleanup script is not in the repository). Two corrupted sentences were repaired or marked as lost.
- **Correction:** the 2026-11-24 entry says the cleaned tiered file "was not committed until 2026-11-24". The same file (identical SHA-256) is in commit `4a77cd0` of 2026-11-22 22:39:35 -0500 (tag `tier1_file_v1`). This is before the ToxCast filter step (`a89cc37`, 2026-11-23 01:10), so the file was committed before ToxCast data were joined.
- **44 versus 45 reconciled; both are right.** At the v1 freeze (`3a66b22`) 44 of the 65 sampled endpoints had moved out of Category A. The ATAD5 correction (v1.1, `f35f56b`) moved one more, so the final file `results/assay_review_final.csv` has 20 A, 32 B, 12 C and 1 excluded: 45 of 65 (69.2%). Category A fell from 293 to 292 endpoints. Reporting rule: 44/65 for v1, 45/65 for v1.1; the paper uses v1.1.
- **Tier 2 definition: final as written** (PROVISIONAL_FORMAT_MATCH or FDA_ALIAS_SUPPORTED). Its four open issues are resolved as limitations, not rule changes, because the implemented tiers are frozen (`tier1_v1`, `tier1_file_v1`): (1) Tier 1 identity is CAS-based, and most Tier 1 names do not match the DSSTox preferred name exactly; this is stated in Methods. (2) A match that holds only after formatting normalization is Tier 2, by definition. (3) The 20 SOURCE_QUALIFIER_UNRESOLVED records stay in Tier 3 as implemented. (4) The evidence and qualifier-flag columns named in `identity_rules.md` are not in the dataset; stated as a limitation.
- **Oil rule: final, wording changed.** Oil-named records are Tier 3 because they are mixtures of variable or unresolved composition (UVCB); "natural mixture" is dropped because mineral and epoxidized oils are not natural. Reproducibility gap closed: the whole word `oil`, case-insensitive, on `canonical_name` returns exactly 162 records in `chemicals_tiered_all_clean.csv`, all Tier 3 (checked today). The name-scan items (for example "Chlorophyllin-Copper Complex, Oil Soluble") are left as classified, because changing any tier after the freeze would alter the frozen counts; they are known edge cases.
- **CompTox spot check: not run.** It needs the Dashboard, which this environment cannot reach. `results/tier1_spotcheck.csv` holds the seeded sample of 30 Tier 1 chemicals with empty result columns, so the lookups can be filled in from a machine with web access. No result is recorded.
- **Tags:** 21A-21D tagged individually at their own commits (`step21a_results_v1` at `c2c7afa`, `step21b_results_v1` at `cd71cac`, `step21c_results_v1` at `56ee97c`, `step21d_results_v1` at `843daca`) as annotated tags that say they were created on 2026-11-27, after the work was committed, not at a freeze.

## 2026-11-27 - Manuscript brought in line with steps 17 and 21 (AI-assisted)

- Found by a read-only audit of methodology sections 7-12 against the repository: the manuscript still said Amendment L "has not been run" and left it out of Results, while the Discussion already cited it. Fixed: status line and §2.7 updated, new Results §3.7 added with the step 17 numbers (from `results/step17_hurdle_model.csv`, `step17_hurdle_feasibility.csv`) and a pointer to the step 21 results; "amendments (A to L)" changed to "A to O". No analysis or number changed.
- Other gaps the audit listed, not yet done: simulation-based power or detectable-effect analysis (7.3/11); completion of the 50-row `results/tier1_audit_sample_50.csv` reviews (section 10; reviewer columns are empty); an explicit decision on gene research attention (7.4); endpoint-weighted and stricter-family activity variants and assay-family redundancy adjustment (8.1, 9.4), not confirmed present.

## 2026-11-27 - Step 24: detectable-effect simulation (post hoc, AI-assisted)

- `scripts/24_power_simulation.py` -> `results/step24_power.csv`. Closes the "simulation-based power or detectable-effect" gap listed in the previous entry (methodology 7.3/11). Post hoc: run after all step 13-23 results were viewed; it uses only the design of `obs_table_v1.csv` (Primary + Related, strict, analyzable rows) and changes no result.
- Method: not-active observations keep their observed CTD outcome (1.0% positive); the outcome of active observations is re-drawn at base rate + a chosen true risk difference, with chemical-level clustering (intra-chemical correlation 0 or 0.3, both assumptions); detection = 95% percentile cluster-bootstrap CI excludes 0. 400 simulations, 400 bootstrap resamples, seed 20261127.
- Result: 80% power at a true risk difference of about 0.03 (correlation 0) to about 0.07-0.08 (correlation 0.3); at 0.02 power is 0.37 or 0.07. The observed difference (0.067) sits at the edge of what the design reliably detects under the cautious assumption. Reported as a descriptive limitation in manuscript §3.6, not as a power calculation for the observed result.

## 2026-11-27 - Gene research attention decided (methodology 7.4) and step 25 (post hoc, AI-assisted)

- **7.4 decision.** The literature-volume variable (`log_pubmed`, built in `scripts/12b_build_obs_table.py`) is the number of unique PubMed IDs among a chemical's own CTD interaction records. CTD is also the source of the outcome, so the variable is not independent of the outcome. Under methodology 7.4 it is therefore not used in the primary analysis, which stays the descriptive strict-level analysis plus the frozen step 14 model A. It is kept as an exploratory adjustment only (step 14 models B-D, step 17, step 21A-C) and every result that uses it is labelled exploratory. The finding that literature volume predicts CTD representation is partly true by construction and is stated that way in manuscript §4.3. No independent attention measure (for example gene-level PubMed counts independent of CTD) has been built; that stays a limitation.
- **Step 25** (`scripts/25_activity_variants.py` -> `results/step25_activity_variants.csv`) closes the remaining 8.1 and 9.4 items. The strict primary reproduces step 13 (risk difference 0.067, 0.035 to 0.115). Endpoint-weighted is the same (0.067). Requiring at least 2 active endpoints leaves 10 active observations (0.188, -0.013 to 0.489). 87 of 6,115 observations involve more than one redundancy group, so redundancy adjustment cannot matter. Post hoc, after all step 13-24 results were viewed; no earlier number changes.
- `docs/agent_claims.md`: the stale Amendment L row is closed and rows added for the work done since (steps 18-25 and agents 21A-21D).
- **Still not doable here:** the 50-row manual audit sample needs a human or web reviewer (an AI filling it in would not be an independent audit); the CompTox spot check needs web access.

## 2026-11-27 - Abstract and Discussion wording tightened (AI-assisted)

- At the user's request, `paper/abstract.md` and manuscript §4.1 and §4.3 now state that agreement beyond chance is weak (kappa 0.10), the within-chemical permutation test is not clearly significant (p = 0.14; 0.074 stratified by relationship), prediction accuracy was not evaluated, the extra post hoc analyses were null (29 tests), and the design's detectable effect is about 0.03-0.08. Wording only; no analysis or number changed.

## 2026-11-29 - Live CompTox Dashboard pull for the Tier 1 spot check

- Pulled the live Dashboard page for each of the 30 seeded Tier 1 spot-check chemicals (`scripts/18_dashboard_pull.py`) into `results/tier1_dashboard_pull.csv`, stamped with retrieval time. The seeded `results/tier1_spotcheck.csv` was left untouched.
- Result: 30 of 30 pages loaded; CAS matches our record for 30 of 30. Names differ in wording for many rows (the Dashboard uses its own preferred/index names, e.g. "Lauryl propionate" vs "DODECYL PROPIONATE"); the `name_agrees_exact` column is a strict text match only, so name judgments still need a human read.
- No ToxCast-vs-CTD results were viewed. AI involvement: Claude ran the pull and wrote the script.
- 2026-11-29 follow-up: added `review_status` ("not independently reviewed") to `results/tier1_dashboard_pull.csv`; any blank match value now reads "not independently reviewed". `cas_agrees`/`name_agrees_exact` are script-computed text comparisons (not Dashboard-supplied and not human judgments), kept unchanged; retrieval `http_status` and `retrieved_utc` were already recorded.
- 2026-11-29 follow-up 2: added `desk_screen_label` (ok / error / unsure) to `results/tier1_dashboard_pull.csv` by a fixed rule: CAS mismatch = error; CAS and exact name both match = ok; anything else = unsure. This is a script/AI desk screen, disclosed and not a reviewer decision. `reviewer_label` is left empty for a human to fill. `cas_agrees` and `name_agrees_exact` are unchanged.
- 2026-11-29 follow-up 3: pulled live Dashboard pages for the 50-row audit sample (`results/tier1_audit_sample_50.csv`) into `results/tier1_audit_sample_50_dashboard_pull.csv` (same columns, plus the original DSSTox preferred name). 50 of 50 pages loaded; CAS matches for 50 of 50. A bug in the first CAS comparison (it would have marked every 50-row entry "yes") was fixed before use; both pull files were regenerated, so the 30-row file's retrieval timestamps are newer than earlier entries. Name differences are not treated as identity errors: `desk_screen_label` "unsure" means only that the wording differs and a human must decide whether it is a synonym. `reviewer_label` stays empty; the original `reviewer1`/`reviewer2` columns in the audit sample were not touched.

## 2026-11-29 - 50-row identity audit completed by one reviewer
- Reviewer 1's completed workbook (`results/tier1_audit_sample_50_reviewer1.xlsx`, supplied by the project owner) was filled into `results/tier1_audit_sample_50.csv` (`reviewer1`, `note`) and combined with the live Dashboard pull in `results/tier1_audit_50_final.csv`. Result: 48 ok, 0 error, 2 unsure (two polymers, DTXSID501086858 and DTXSID0049654); CAS matched the Dashboard for 50 of 50. The two polymers are not in the analysis tables.
- No second reviewer, so no kappa. Decision (2026-11-29): the 50-row audit is reported as a single-reviewer supporting check, not as a replacement for the 60-row audit v2 (the sample came from the pre-cleanup list, see 2026-11-22 entry). `reviewer2` stays empty; an AI did not fill it in. Paper §3 (Results) and §4.3 (Limitations) updated; no analysis number changed.
- Found, not changed: the manuscript says three rows were initially "unsure" in the 60-row audit; `results/identity_audit_v2_final.csv` shows six (adds D&C Orange No. 15, nonyl alcohol, a trihydroxyphenyl propanone). All six resolved to ok.
- 2026-11-29 reconciliation: the manuscript (and the `[VERIFY]` placeholder in `paper/methods_results_draft.md`) now report six initially-unsure rows in the 60-row audit, all resolved to ok, matching `results/identity_audit_v2_final.csv`, whose `resolution_note` column gives an evidence chain for each. A recollection that anisyl formate and sclareolide stayed unresolved is not supported by any committed record; if newer evidence exists, it needs a dated entry and a change to the CSV first. The error count (0 of 60) and its interval do not change.

## 2026-11-29 - Editable Word copy of the current paper, with the audit updates applied
- The current, figure-complete paper (about 12,000 words, Figures 1-5, Appendix A) lives on branch `claude/bold-hawking-m7a751`, not on `main` or this branch; `paper/manuscript.md` here is the older Nov 27 text. Copies built from the branch version: `paper/manuscript_current_with_audit.md` (source) and `paper/manuscript_current_editable.docx` (Word, figures embedded). The branch's own files were not touched.
- Changes made to that copy only: (1) the 60-row audit's initially-unsure rows corrected from three to six, all resolved to ok, to match `results/identity_audit_v2_final.csv`; (2) the 50-row sample is now described as checked by one human reviewer against the live Dashboard (48 ok, 0 error, 2 unsure; CAS matched for 50 of 50), plus the existing script and AI desk review, and as not an independent two-reviewer audit; (3) the "human reviewer columns remain empty" statements in sections 2.3, 3.2 and 4.3 and the AI-use section were updated. No analysis number changed.
- Open: these edits still have to be merged into the branch that holds the paper. The reviewer's identity and role should be stated by the authors.
