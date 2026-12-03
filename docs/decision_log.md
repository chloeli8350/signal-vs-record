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
- Identity file: the tiered CAS-level file was finalized 2026-11-22, before ToxCast data were joined. Tag tier1_v1 was applied retrospectively on 2026-11-24 to commit 5b0fba9 (tag created 2026-11-24 00:42:16 -0500; the commit itself is dated 2026-11-23 16:51); it was not backdated. The Part 1 cleanup scripts (clean.py, detect.py) were committed later, in e8fba36. The cleanup used identity information only (FDA names, CAS numbers, DSSTox records); the author states no ToxCast assay results were used or viewed (2026-11-27). The committed scripts (clean.py, detect.py) contain no ToxCast reference, but the 2026-11-22 cleanup script itself is not in the repository, so this rests on the author's statement and on those two files.
- ATAD5 (aeid 781) was moved to Category C in eligibility v1.1 because the assay measures luciferase-tagged ATAD5 protein abundance, but ATAD5 rises as a general DNA-damage/replication-stress response, so under the pre-specified rule that general stress readouts are Category C it is a stress marker (reason as written at the time, entry 2026-11-23, commit c020f4b). Activity results for this endpoint had not been seen, per the author (2026-11-27). Repository note: endpoint states had been computed (commit 2e3843f, 16:36:56 -0500) 66 seconds before the correction (f35f56b, 16:38:02); the repository does not show whether this endpoint's results were looked at, and the stated reason uses assay annotation text only at that point. No CTD data had been opened.
- Assay review: the student (Vivek) made the reviewer-1 calls (commit fd9eea1) and Chloe made the reviewer-2 calls; no AI model was a reviewer (see the 2026-11-27 correction below; the 2026-11-23 review entry and merge commit 6e8b270 labelled reviewer 1 as Claude in error). The student's file was deleted in merge 6e8b270 (reason not recorded), restored in 78a34be and kept as results/assay_review_student_original.csv. The student adjudicated all 22 disagreements (cf055c4). Agreement 43/65 (66.2%), Cohen's kappa 0.49 (results/assay_review_agreement.csv). The audit covered flagged endpoints only, so it does not validate the unreviewed Category A endpoints.

## 2026-11-24 - Identity file first committed
- The cleaned tiered file (data/processed/chemicals_tiered_all_clean.csv) was not committed until 2026-11-24. It was first committed in 4a77cd0 (2026-11-22 22:39:35 -0500, also the target of tag tier1_file_v1); the copy at 5b0fba9 contains the file and is byte-identical to the working copy. SHA-256 725ac7b079711f9b29a903073f0b69805dd679732973c3ea1043eef141c21787. It was used as the identity file for Parts 2 and 3 from 2026-11-22. Tag tier1_v1 marks its first commit; it is not a freeze made before ToxCast was joined.
- The identity cleanup used identity information only; no ToxCast assay results were used or viewed (author statement, 2026-11-27; see the Identity file entry above for what this rests on).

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

## 2026-11-23 — Tier 2 definition amended (identity_rules.md) — FINAL (decided 2026-11-27; see entries "2026-11-27 - Housekeeping" and "2026-11-27 - Acceptance of the two 2026-11-23 DRAFT amendments")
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



## 2026-11-23 — Oil keyword rule justified (identity_rules.md §5) — FINAL (decided 2026-11-27 with corrections; see entries "2026-11-27 - Housekeeping" and "2026-11-27 - Acceptance of the two 2026-11-23 DRAFT amendments")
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
- Still open and not addressed here: `docs/ncisc_rules.md` is absent; `results/assay_review_agreement.csv` (45 endpoints moved out of Category A) disagreed with this log (44 of 65); reconciled 2026-11-27: the correct figure is 45 (32 B, 12 C, 1 excluded), which is what the script computes; the placeholders `[REASON]`, `[DATE]`, `[HASH]`, `<hash>` and `[CONFIRM yes/no]` above; two corrupted sentences in the 2026-11-24 provenance and population entries; `docs/data_dictionary.csv` has never been committed.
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

## 2026-11-27 - Reviewer attribution restored; paper header and AI-use statement (no analysis changes)
- Reverted commit 2c207cd (a 2026-11-26 edit that relabelled all 65 `reviewer1_name` entries in `results/assay_review_final.csv` from "Claude (Anthropic)" to "Vivek" with no log entry). The revert restores the attribution this log records (calls by Claude, disclosed). The call text itself was unchanged. A human should confirm who made the reviewer-1 calls; if the relabel was correct, log why.
- `paper/manuscript.md`: replaced the outdated status line; added section 6 "Use of AI assistance" (marked for the authors to confirm in their own words). Drafted by Claude from this log.
- Competition rules: a web search found no NCISC rules page. `docs/competition_rules.md` is unchanged. The authors should ask the organizers directly.
- Not done (needs the authors): school name, `[CONFIRM]`/`[REASON]` log placeholders, 44-vs-45 count, the two DRAFT amendments.

## 2026-11-27 - School confirmed; competition rules
- Institution: Green Level High School (per the author). Added to the manuscript.
- The author confirmed the competition publishes no rules, AI or otherwise, beyond "research paper and abstract". `docs/competition_rules.md` already records this; the paper's own AI-use statement (section 5) is the governing disclosure. Section order fixed (AI-use statement now precedes References).

## 2026-11-27 - Correction: reviewer 1 was Vivek, not Claude (no analysis changes)
- Per the author: the reviewer-1 calls (commit fd9eea1, `results/assay_review_student_original.csv`) were made by Vivek; they match `reviewer1_call` in `results/assay_review_final.csv` for all 65 endpoints. The "Claude (Anthropic)" label (2026-11-23 review entry, merge 6e8b270) was wrong. Commit 2c207cd had correctly relabelled the file to "Vivek"; this session first reverted that (d2c7889) and has now reverted the revert, so the file again reads "Vivek". The older entries above are left as written (append-only); this entry supersedes them. No AI model was an assay reviewer.
- Endpoint count: 45 of 65 reviewed endpoints left Category A (32 to B, 12 to C, 1 excluded). Not checked directly: that all 65 started in Category A (the `assay_elig_v1` tag is not present locally; the 2026-11-23 entry says the sample is 65 of 103 flagged Category A endpoints). Authors should confirm with `git show assay_elig_v1:...` on the machine that has the tag.
- Paper: authors are Chloe (first author) and Vivek; AI-use statement corrected (AI did not review endpoints).

## 2026-11-27 - Author confirmations
- Authors: Chloe Li (first author) and Vivek Mav.
- Endpoint count: the review moved 44 of 65 endpoints out of Category A at the v1 freeze (32 B, 11 C, 1 excluded); the ATAD5 correction (aeid 781, A to C) made it 45 (32 B, 12 C, 1 excluded).
- Class-level compatibility review (`docs/compatibility_rationale.md`): Reviewer 1 Chloe Li, Reviewer 2 Vivek Mav (labelled blind to Chloe's labels); Vivek adjudicated.
- Placeholders now filled: ATAD5 reason and "results not seen"; tier1_v1 commit/dates; file SHA-256; ToxCast use in identity cleanup (yes).
- OPEN DISCREPANCY: the author described ATAD5 as "Claude C, Chloe B", but the committed file (and the author's earlier answer) has reviewer 1 = Vivek (C), reviewer 2 = Chloe (B). Kept as Vivek pending the author's confirmation.

## 2026-11-27 - Acceptance of the two 2026-11-23 DRAFT amendments (Tier 2 definition; oil rule). Retrospective, no rule changes, no analysis changes
**Tier 2 definition: accepted, retrospective.** It describes what was actually run (175 PROVISIONAL_FORMAT_MATCH + 46 FDA_ALIAS_SUPPORTED = 221 Tier 2). It was written after the 2026-11-22 tiering and before any association result was viewed. The four open issues in the entry above remain UNRESOLVED and are carried into the paper as limitations (section 4.3); the original entry is not edited.
- Name agreement is the main one: about 1,570 of 2,720 Tier 1 records do not match the DSSTox name even after normalization. Tier 1 as implemented is CAS-based matching to a single DSSTox record with a check-digit-valid CAS. No name check was run, and the paper says so.
- Issues 2 to 4 (format-only name matches for Tier 3 rule 6; meaning of "unresolved qualification"; missing evidence/ambiguity/qualifier columns) are likewise disclosed as limitations.
**Oil rule: accepted with four corrections.**
1. Wording: a named oil is "a mixture of variable or unresolved composition (UVCB)", not a "natural mixture" (mineral oil and epoxidized soybean oil are not natural).
2. The pattern is `\bOILS?\b` (`scripts/python/detect.py`), i.e. "oil" or "oils", run on the uppercased cleaned `canonical_name`, not the raw FDA name (field per the author).
3. Reproducibility: the "script not in repository" note is withdrawn. The pattern is in `detect.py`; per the author it was committed 2026-11-23 and the run is dated 2026-11-22 (in this clone the file first appears in e98f395, 2026-11-24). End-to-end reproduction of the 2026-11-22 run is NOT verified.
4. The rule is not changed now that results exist. Known edge cases are recorded, not fixed: oil-soluble chlorophyllin (11006-34-1), mineral oil (8012-95-1) and epoxidized soybean oil (8013-07-8), plus the borderline processed-oil records listed above.
- No ToxCast-vs-CTD result was viewed when either rule was written. AI involvement: the draft entries were written by Claude; acceptance decisions are the author's.

## 2026-11-27 - Paper build (no analysis changes)
- Added figure captions (Figures 1-3, from `figures/`), tier-definition limitations, and `paper/build_pdf.py`, which builds `paper/manuscript.pdf` (abstract + manuscript + formatted references from `references.bib`). The manuscript has no data tables; none were added. Captions drafted by Claude from the figures; authors to check them.
- The reference list is the five entries in `references.bib` (in-text citations are still prose, e.g. "Filer et al. (2017)"). The CTD "update 2027" entry (published 2026) could not be verified from this environment; authors should check it. No literature search has been done for the novelty claim.

## 2026-11-27 - Manuscript tables (no analysis changes)
- Added `scripts/22_paper_tables.py`, which writes Tables 1-3 into `paper/manuscript.md` from `results/funnel.csv`, `step13_2x2.csv` and `step14_models.csv` (no new analysis; numbers match the Results text). Drafted by Claude; authors to check.

## 2026-11-27 - Correction: identity cleanup did NOT use ToxCast data; AI-use statement; reviewer order
- CORRECTION to the entry above ("cleanup DID use ToxCast information"): the author clarified that the cleanup used identity information only (FDA names, CAS numbers, DSSTox records; DSSTox is the EPA chemical registry that ToxCast also uses) and that no ToxCast assay results were used or viewed. `clean.py` and `detect.py` contain no reference to ToxCast data (grep, this session). The earlier "yes" was a misreading of the question. The paper (section 2.3) now says this. Author statements, not independently verifiable here: 22 CAS numbers moved by hand, each with a written reason, chosen from substance identity alone.
- AI-use statement kept; only the "[AUTHOR TO CONFIRM]" placeholder line was removed at the author's request. Who rewrote the Discussion should be stated in it.
- Assay review order: the author states Chloe reviewed first, then Vivek, and no AI model took part. The committed file labels reviewer 1 = Vivek, reviewer 2 = Chloe. The labels are not reconciled; the paper says "two human reviewers" without an order.

## 2026-11-27 - Literature review started (not complete)
- `docs/literature_review.md`: five web searches; closest precedent is a Tox21/ToxCast + CTD integration study, so the paper must not claim to be the first ToxCast-CTD comparison. All citations unverified (pages unreachable from the session); nothing added to `references.bib` or the manuscript. Drafted by Claude.

## 2026-11-27 - References checked; related-work paragraph added; model Discussion (reference only)
- Checked by web search (abstract/listing level; full texts not opened): Kosnik et al. 2019 (Comput Toxicol 12), Karmaus et al. 2016 (Food Chem Toxicol 92:188-196), Karmaus et al. 2017 (Food Chem Toxicol 103:174-182; authors Karmaus, Trautman, Krishan, Filer, Fix) and Arowolo and Suvorov 2024 (J Xenobiotics 14(3):939-949) were found and their citation details match. Added to `references.bib`.
- NOT confirmed: Davis et al. 2026 "CTD: update 2027" (doi 10.1093/nar/gkag1041). Search found no record of it. The authors report it was published online 2026-10-23; it stays in `references.bib` as given by the authors until someone opens the DOI.
- Added a related-work paragraph to the Introduction (hedged: "To our knowledge"). The search was limited, so the novelty claim must be rechecked (docs/literature_review.md).
- `docs/discussion_model_example.md`: a model Discussion written by Claude at the author's request, for reference only; not part of the manuscript.
- Author states (2026-11-27) that she reviewed first, before Vivek, for the assay review; file labels (reviewer 1 = Vivek) still unreconciled; the paper gives no order.

## 2026-11-27 - Novelty claim softened; reference details (author-verified)
- CTD "update 2027": author-verified on PubMed (PMID 42922360; online ahead of print 2026 Oct 23). Cited as an advance article.
- Novelty sentence rewritten: "We found no earlier study that compares ToxCast bioactivity with CTD curated chemical-gene interactions, relationship by relationship, for FDA food-use chemicals ... (literature searches, November 2026); we cannot exclude that one exists." Added Gifford et al. 2015 (ToxCast vs CTD disease/adverse-event annotations; found by web search, abstract only) as a precedent. Counts from Kosnik et al. 2019 (9,019 chemicals, 359 assays; 3,237 shared chemicals; 285 shared genes; no concordance statistic) and Karmaus et al. 2016 (1,530) are author-verified from full text/PubMed; Claude did not open the full texts.
- STILL TO DO by the authors: run the PubMed query `ToxCast AND ("Comparative Toxicogenomics Database" OR CTD)` and record the date here; add the journal, volume and DOI for Gifford et al. 2015 (the `references.bib` entry is incomplete).

## 2026-11-27 - Correction: the 2015 paper is Hu et al., not Gifford et al.
- The paper entered above as "Gifford et al. (2015)" is Hu B, Gifford E, Wang H, Bailey WJ, Johnson TE, Chem Res Toxicol 28(11):2210-2223 (first author per PubMed). Manuscript, `references.bib` (key `hu2015toxcast`) and the earlier log entries are corrected by this entry.
- Novelty search. PubMed query `ToxCast AND ("Comparative Toxicogenomics Database" OR CTD)` run on 2026-11-27 by the author, 12 results. Closest prior work: Hu et al. 2015; Oki & Edwards 2016 (Toxicology 350-352:49-61); Kosnik et al. 2019 (Comput Toxicol 12:100094); Kosnik & Reif 2019 (Toxicol Appl Pharmacol 379:114674); Doktorova et al. 2020 (Regul Toxicol Pharmacol 114:104652). These integrate ToxCast and CTD to build disease associations or AOP hypotheses. None found compares ToxCast activity with CTD curated chemical-gene interactions or focuses on food-use chemicals (based on titles and snippets only).
- Limits: the five were judged from titles and abstracts; Vivek is to open the abstracts and confirm none reports an agreement analysis. 12 results is a narrow query; an optional second query is `(ToxCast OR Tox21) AND "Comparative Toxicogenomics Database" AND (concordance OR agreement OR validation)`.
- Reference status: Hu 2015 and Oki & Edwards 2016 are in `references.bib` and the Introduction (Oki & Edwards: authors by initials and title taken from a search record; confirm). Kosnik & Reif 2019 and Doktorova 2020 are NOT in the paper or `references.bib`: Claude could not confirm Doktorova by search, and full author lists and titles are missing for both.
- Wording in the paper: these works "related", "mined" or "integrated" the resources; none is described as comparing them.

## 2026-11-27 - Reference list completed from the authors' PubMed record
- `references.bib` now holds, as supplied by the authors from PubMed (not opened by Claude): Hu 2015 (doi 10.1021/acs.chemrestox.5b00369), Oki & Edwards 2016 (10.1016/j.tox.2016.04.004), Kosnik 2019 (PMID 31453412), Kosnik & Reif 2019 (10.1016/j.taap.2019.114674), Doktorova 2020 (10.1016/j.yrtph.2020.104652), Karmaus 2016 and 2017, Davis 2026 (advance article, PMID 42922360). Earlier guessed first names were replaced by initials. This supersedes the "not in the paper" status of Kosnik & Reif and Doktorova above; both now appear in one Introduction sentence (risk values; AOP hypothesis generation).
- Still unconfirmed by Claude: Doktorova 2020 and Kosnik & Reif 2019 content (taken from the supplied titles).

## 2026-11-27 - Proofread pass, methods citations, acknowledgments, plan (no analysis changes)
- Corrected `paper/manuscript.md`: (1) Methods section 2.3 conflated two AI-assisted identity reviews (128 CAS-matched, differing-name chemicals; 133 name-only rescue candidates); both are now described separately as in the decision log (Amendment E and the 2026-11-24 crosswalk entry). The count of student-verified rescue rows is not in the files; the paper states only the pre-set rule. Authors to confirm it was carried out. (2) The Methods AI paragraph still said an AI model was a first assay reviewer; corrected to "no AI model acted as a reviewer", matching the correction above. (3) Removed a stale paragraph saying Amendment L had not been run. (4) Past tense in 2.1; removed duplicated text in 2.2; "analysed" to "analyzed"; clarified identifier-only counts; fixed Table 2 kappa formatting.
- Added methods citations (checked by web search at abstract level, not opened): Bates et al. 2015 (lme4), Grulke et al. 2019 (DSSTox), Richard et al. 2016 (ToxCast landscape; author list truncated to "others" in `references.bib`), R Core Team 2024. The clustered standard errors use the R packages sandwich and survival; they are not cited.
- Added an Acknowledgments section naming the mentor (first name and affiliation still needed). Added `docs/project_plan.md` (draft; bracketed items need the authors).
- A spell check found no misspellings beyond "analysed"; no full grammar edit was done.

## 2026-11-27 - Rubric fixes (no analysis changes)
- Rewrote `paper/abstract.md` around the main claim (agreement is weak and tracks research attention; a missing record is not evidence of no effect); numbers unchanged from the Results. Added a hypothesis rationale paragraph to the Introduction and a "Controls and repeated trials" paragraph to section 2.7. Added `docs/portfolio_index.md`. Wording drafted by Claude; authors to review.

## 2026-11-27 - Amendment P: independent literature-attention analysis (POST HOC, exploratory; plan frozen BEFORE any PubMed counts are fetched)
**Why.** The paper's "literature volume" measure is the number of unique PubMed IDs in CTD's own records for a chemical (`n_pubmed_ids`). A chemical with no CTD record has 0 by construction (52% of the 523 chemicals), so its association with CTD representation is partly mechanical. Amendment P replaces it with attention measures taken from PubMed and NCBI Gene, which do not use CTD records, and asks whether ToxCast activity adds anything once independent attention is accounted for.
**What had and had not been viewed.** Steps 13, 14, 17-21 results (all CTD-derived) have been viewed. No independent PubMed or gene2pubmed count has been fetched; one test query (aspartame, count only) checked that the service works. This is post hoc relative to the step 13/14 results and is labelled exploratory. Everything below is fixed before the fetch.
**Data (new, public).** NCBI E-utilities (PubMed esearch; Gene-to-PubMed elink), queried on the date recorded in `docs/data_versions.csv`. For each of the 523 population chemicals: chemical set C = PubMed records matching `"<canonical_name>"[tiab]` (from `chemicals_tiered_all_clean.csv`). For each gene: gene set G = PubMed records linked to the NCBI Gene ID (gene2pubmed). For each chemical-gene pair: pair set = C intersect G. Where a chemical has over 9,500 records, its PMIDs are retrieved in year-by-year chunks so the set is complete. Measures: `chem_n = |C|`, `gene_n = |G|`, `pair_n = |C ∩ G|`; models use z-scored log(1 + count). Queries and counts are saved as `data/processed/pubmed_attention_v1.csv` (pairs) and `data/processed/pubmed_chem_counts_v1.csv`; scripts `26_pubmed_attention_fetch.py` and `26_attention_models.R`; outputs `results/step26_*`.
**Population.** Same as step 14: Primary + Related observations with N_strict > 0 (11,209 rows by scope filter; analysis rows as defined in `14_exploratory_model.R`). Outcome y and activity definitions unchanged.
**Descriptive (O1).** (a) CTD-record rate by pair_n band (0; 1-4; 5 or more). (b) For ToxCast-active observations (strict activity, A_strict > 0) with no same-relationship CTD record: the share with pair_n = 0 ("literature-silent") versus pair_n > 0 ("co-mentioned in PubMed but not curated as the same relationship"). Co-mention is not evidence of an interaction.
**Models (O2).** Same form as step 14 (logistic, chemical and gene random intercepts via lme4, with a chemical-clustered logistic companion): M0 = step 14 Model A (reproduced as a check against `results/step14_models.csv`); M1 = M0 + chem_n; M2 = M1 + gene_n; M3 = M2 + pair_n. Primary estimands: (a) OR per SD of chem_n in M1; (b) A_within and A_chem_mean ORs in M0 versus M3; (c) discrimination: grouped (by chemical) 10-fold cross-validated AUC, pooled out-of-fold predictions, of activity-only (A_within, A_chem_mean, logN, relationship), attention-only (chem_n, gene_n, pair_n, logN, relationship) and both, using ordinary logistic regression, with 95% CIs from 1,000 chemical-cluster bootstrap resamples; the key quantity is AUC(both) minus AUC(attention-only). Seeds: 20261127 for fold assignment and bootstrap.
**Pre-stated reading (fixed now).** If chem_n's OR excludes 1 and the AUC gain from adding activity to attention has a CI that includes 0, the paper may say activity adds nothing detectable beyond independent attention. If A_within's OR excludes 1 after attention, or the AUC gain excludes 0, the paper must say activity adds information beyond attention. Whichever happens is reported. No decision rule is changed after results.
**Sensitivity (O3).** S1: drop chemicals with chem_n over 50,000 (generic names such as common nutrients). S2: identifier-confirmed links only. S3: mixed models fitted without gene_n and pair_n (M1 only) versus full.
**Known limits, stated in advance.** Name queries in titles and abstracts miss synonyms and can match generic words, so chem_n is noisy and may bias toward the null; a gene2pubmed link means a paper is about the gene, not that it reports an interaction with the chemical; CTD curates from the same literature, so a positive attention-representation association is expected, and the informative result is what activity adds beyond it. R version here is 4.3.3 (step 14 used 4.4); the step 14 reproduction check will show whether estimates agree.
**Environment.** Created a personal cloud environment allowing only eutils.ncbi.nlm.nih.gov, with the authors' approval, to run the fetch. AI involvement: plan and code drafted by Claude.

## 2026-11-27 - Amendment P results (step 26) and corrections to earlier conclusions
- Ran `scripts/26_pubmed_attention_fetch.py` (PubMed run 2026-11-27, PubMed last update 2026/11/26; 523 chemicals, 183 genes, 6,069 pairs) and `scripts/26_attention_models.R` exactly as pre-specified in Amendment P (commit 3acf8d4). Data files registered in `docs/data_versions.csv`. R 4.3.3 here; the step 14 models reproduced to within 0.00002 (`results/step26_repro_check.csv`).
- Results: pair-level attention OR 1.34 per SD (1.11 to 1.61, mixed); chemical attention 1.62 (1.09 to 2.40) in M1, 1.31 (0.87 to 1.98) in M3; between-chemical activity OR 1.87 (M0), 1.90 (M1), 1.84 (M3), so it did not shrink; within-chemical OR 1.10 to 1.08, CI including 1. Grouped 10-fold CV AUC: activity 0.710, attention 0.687, both 0.730; gain 0.043 (0.009 to 0.077). Of 205 active observations without a same-relationship record, 180 (88%) had pair_n = 0. Sensitivities S1 (drop chem_n over 50,000) and S2 (identifier-confirmed only) agreed.
- Pre-stated reading applied as written: the AUC-gain CI excludes 0, so the paper must say activity adds information beyond independent attention. It does, with the caveats in Amendment P (attention measured with error; chemical-level activity may proxy chemical properties such as toxicity).
- CORRECTIONS. (1) The earlier conclusion that the overlap is "largely explained by research attention" (abstract, sections 4.1, 4.4, 4.5) rested on a CTD-derived literature measure that is partly circular. It is replaced by the conclusion above: chemical-level activity and attention both contribute; gene-specific activity adds almost nothing. (2) The Amendment N synthesis ("activity adds nothing beyond literature volume") used the same circular measure and is superseded. The Amendment N analyses themselves are unchanged. (3) The first part of Amendment L ("studied" = has a CTD record, predicted by CTD-derived literature volume) is partly circular; its second-step result is kept and consistent with the new analysis.
- Paper changes: new section 2.8 (methods), 3.6 (results), Table 4, Figure 4, revised abstract, Discussion 4.1-4.5, limitations. `docs/discussion_model_example.md` marked superseded.
- Not done from this session: the tag `amendmentP_prereg_v1` (local, at 3acf8d4) could not be pushed from the cloud (HTTP error); push it from a local clone. A tag for the step 26 results should be created at the results commit. AI involvement: plan, code and text drafted by Claude.

## 2026-11-27 - Renaming note: this session's attention analysis is Amendment P and step 26
- While this session was working, another session pushed its own "Amendment O" (Tier 2 sensitivity and ER/AR check) and steps 22-25 to `main`. This session's independent-attention analysis was first labelled Amendment O and step 23 in the entries above; it is renamed Amendment P and step 26 everywhere (scripts `26_*`, results `step26_*`, tag `amendmentP_prereg_v1` at 3acf8d4). The pre-registration text and its commit (3acf8d4) are unchanged apart from the label.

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

## 2026-11-27 - Merge with main; effect of Amendment P on earlier statements
- Merged `origin/main` (steps 22-25, Amendment O, housekeeping, tightened abstract and Discussion by other sessions) into the working branch with no force or rebase. Manuscript sections renumbered so that main's §3.6 (sensitivity and validation) and §3.7 (post hoc extensions) are kept and this session's attention results are §3.8; abstract rewritten to carry both main's caveats (kappa 0.10, permutation p = 0.14, 29 null exploratory tests, detectable effect 0.03 to 0.08) and the Amendment P findings.
- The 2026-11-27 entry "Gene research attention decided (methodology 7.4)" states that no independent attention measure has been built. That is superseded: Amendment P built one (PubMed counts per chemical, gene2pubmed per gene, and their intersection per pair; steps 26). The 7.4 decision itself stands: the CTD-derived `log_pubmed` is not used in the primary analysis and is exploratory. The manuscript sentence "We did not evaluate prediction accuracy directly" is replaced by a pointer to the post hoc cross-validated AUC in §3.8.
- The merged provenance entries keep this session's author-confirmed facts (reviewer 1 = Vivek; identity cleanup used no ToxCast data per the author; ATAD5 activity results had not been seen per the author) together with the repository evidence main added (endpoint states computed 66 seconds before the ATAD5 correction; the cleanup script is not in the repository). Where the two differ, both are stated.
- `docs/agent_claims.md` row added; it was not opened before starting, which the protocol requires. `docs/FILE_MANIFEST.md`, `docs/portfolio_index.md` and `docs/project_plan.md` updated for step 26.

## 2026-11-27 - Abbreviations defined at first use (no analysis changes)
- Added definitions at first use in the abstract and body for EPA, FDA, CAS, DSSTox, CI, OR, SD, AUC/ROC, BH, MeSH, AI, NCBI, UVCB and ER/AR, to meet the competition rubric item on abbreviations. Wording only.

## 2026-11-27 - Grammar, clarity and critical-review pass on the manuscript (no analysis changes; AI-assisted)
- Edits: removed the internal status line and the AI-use block from Methods 2.7 (section 5 now holds it); split long paragraphs (Introduction prior work, section 2.3); initials (C.L., V.M.) in place of "the student"; removed a reference to a non-existent Appendix; fixed a wrong cross-reference (flagged-chemical sensitivity is §3.6) and a stray rule; US spelling; abstract cut to about 250 words and its post hoc and exploratory parts labelled; ATAD5 sentence now states both the author's recollection and the 66-second repository evidence.
- Scientific content added (text only): an "Answer to the research question" paragraph (hypothesis not confirmed at the gene level; exploratorily supported at the chemical level); new limitations on population selection (523 of 3,970 records), chemical-level confounding, prediction-interval construction, and multiplicity; "The difference is real" softened.
- Section 5 corrected: it no longer says the human authors made all amendment decisions (Claude drafted Amendments L, N and P at the authors' direction or request), and it flags that the authors must state which text they rewrote. The Writing bullet contains an `[AUTHORS: ...]` placeholder that must be resolved before submission.

## 2026-11-27 - Amendment Q: use-class adjustment of the chemical-level activity association (POST HOC, exploratory; plan frozen BEFORE any class-adjusted model is fitted)
**Why.** A critical reader can object that the chemical-level activity association (Amendment P: between-chemical activity OR about 1.84 after attention; AUC gain 0.043) merely reflects what kind of chemical it is. Amendment Q adds the FDA technical-effect (use) class as a covariate and asks whether the association survives.
**What had and had not been viewed.** Steps 13, 14, 17, 21 (including 21D: uncurated share of active observations by use class, no class difference) and 26 have been viewed. No model with a use-class covariate has been fitted. Class membership counts were tabulated only to design this plan: of the 523 analysed chemicals, 438 have a flavoring technical effect, 30 have no FDA technical-effect text, and each non-flavoring class has only 8 to 30 chemicals.
**Class variable.** Chemical-level, from the step 21D keyword rules applied to the FDA "Used for (Technical Effect)" text in `results/fda_dsstox_join.csv`. Because most non-flavoring classes are too small for 76 CTD-positive observations, the covariate is a coarse 3-level factor `use3`: flavoring (any flavoring keyword; 438 chemicals), other_known (a technical effect but no flavoring keyword; 55), unknown (no technical-effect text; 30).
**Models and estimands (O/P conventions, same population and seed 20261127).** (a) M0 + use3 and M3 + use3 (activity-only and activity-plus-attention models of Amendment P), fitted as in step 14 (mixed with chemical and gene random intercepts, and chemical-clustered logistic). Primary estimand: the between-chemical activity OR (per 0.10) in M3 + use3 with its 95% CI, compared with 1.84 (M3 without class). (b) Grouped 10-fold cross-validated AUC with the same fold assignment as step 26 (reproduction of step 26's 0.710, 0.687, 0.730 is a check), for: class only; attention + class; attention + class + activity. Key quantity: AUC(attention + class + activity) minus AUC(attention + class), with a 1,000-resample chemical-cluster bootstrap 95% CI.
**Pre-stated reading (fixed now).** If the between-chemical activity OR CI (mixed model) excludes 1 and the AUC-gain CI excludes 0, the paper may say the chemical-level association survives adjustment for use class. If either interval includes the null, the paper must say it is not robust to that adjustment. Whichever happens is reported.
**Known limits, stated in advance.** Use class is a crude control (84% flavorings; nothing separates synthetic from natural flavors); toxicity, assay promiscuity, exposure and chemical structure remain unadjusted; the AUC interval does not include refitting variation; this adds one more post hoc analysis. AI involvement: plan and code drafted by Claude.

## 2026-11-27 - Amendment Q results (step 27): the association is not robust to use-class adjustment by the pre-stated rule
- Ran `scripts/27_use_class.py` and `scripts/27_class_adjusted.R` as pre-specified (plan commit e2b7018). Class counts match the plan: 438 flavoring, 55 other known, 30 unknown chemicals (observations 5,039 / 709 / 367; CTD-positive 49 / 16 / 11).
- Results: M3 + class mixed between-chemical activity OR 1.79 (1.36 to 2.36) versus 1.84 without class; clustered 1.40 (1.18 to 1.65); within-chemical OR 1.08 (0.96 to 1.21). Cross-validated AUC: class only 0.602; attention + class 0.703; attention + class + activity 0.740; gain 0.037 (-0.003 to 0.078) versus 0.043 (0.009 to 0.077) without class.
- Pre-stated reading applied as written: the mixed OR excludes 1, but the AUC-gain interval includes 0, so the paper must say the chemical-level association is not robust to this adjustment. The paper does: Methods 2.9, Results 3.9, Discussion 4.1/4.3, abstract. This weakens the Amendment P claim that activity adds information beyond attention; it is now stated as suggestive.
- Errors found and fixed during the run (disclosed): (1) a first run read the FDA file with R's `read.csv`, which truncated it (quote handling), so class counts were wrong (127 / 14 / 382); that run was discarded and the class table is now built in Python (`27_use_class.py`) with the step 21D logic. (2) In the first valid run the class term was dropped from the mixed-model formula because `deparse` split a long formula across strings; fixed with `width.cutoff = 500` and rerun. The same `deparse` pattern in `26_attention_models.R` was patched and the script rerun: results are identical (no change in `step26_models.csv`, `step26_auc.csv`), so Amendment P results were not affected; only a column label in `step26_repro_check.csv` changed.
- Tag `amendmentQ_prereg_v1` (plan, e2b7018) and `step27_results_v1` are local only (cloud cannot push tags). AI involvement: plan, code and text drafted by Claude.

## 2026-11-27 - Internal references removed from the paper (no analysis changes)
- The manuscript no longer cites repository file paths, scripts, tags, step numbers or amendment letters; judges will not have the repository. Post hoc analyses are named by what they do (studied-versus-confirmed analysis, four exploratory checks, independent-attention analysis, use-class adjustment). Public source file names (FDA, EPA, CTD downloads) are kept because they identify the data. Methodology section numbers and code variable names were removed from headings. A "Data and code availability" section was added with an `[AUTHORS: ...]` placeholder for the repository link. Table captions no longer name result files. The decision log, manifest and scripts are unchanged.

## 2026-11-27 - Final-scan fixes to the paper (no analysis changes)
- Scanned the rendered PDF text for repository and internal references and other slips. Fixed: a citation to non-existent "supplementary tables"; "v1 freeze" and "frozen processing scripts / registered ToxCast file" wording; "provenance record" phrasing; "This step used R 4.3.3"; two reference-list entries that were never cited in the text (FDA 2026, EPA 2025); Tables 1-3 were never mentioned in the text (now cited in sections 3.1 and 3.5). All section, figure and table cross-references were checked and resolve. Remaining placeholders: two `[AUTHORS: ...]` lines (repository link; which text the authors rewrote).

## 2026-11-27 - Validation check of the literature-silent share (post hoc; plan written before the queries are run)
- Prompted by a judge-style read: the top evidence-gap pair (curcumin, CYP2C19) has pair_n = 0 in `pubmed_attention_v1.csv`, but a direct PubMed title/abstract query finds 8 co-mentions, because pair_n counts only papers that NCBI links to the gene (gene2pubmed). Three other pairs checked gave 0 directly. So "no paper mentioning both" (88%) may be overstated.
- Plan: for each distinct chemical-gene pair among the 205 ToxCast-active (A_strict > 0) observations with no same-relationship CTD record, query PubMed once with `"<canonical_name>"[tiab] AND "<gene symbol>"[tiab]` (gene symbol = intended target name in the assay annotation), record the count, and report the share with count 0. No decision rule; the result is reported as it comes and the paper's "literature-silent" wording is changed to match. Limits: gene symbols can be ambiguous or missed, and a co-mention is not evidence of an interaction. Script `scripts/28_text_comention_check.py`, output `results/step28_text_comention.csv`. AI involvement: plan and code drafted by Claude.

## 2026-11-27 - Results of the text co-mention validation (step 28) and fixes from a judge-style read of the full PDF
- Step 28 (`scripts/28_text_comention_check.py`, `results/step28_text_comention.csv`) ran as planned: 203 distinct chemical-gene pairs (205 observations). A direct PubMed title/abstract search for chemical name AND gene symbol found no co-mention for 154 of 205 observations (75%) and at least one for 51 (25%; 18 with five or more, e.g. curcumin with PTEN 117 papers, rutin with ACHE 144). The gene-linked (gene2pubmed) count had said 180 of 205 (88%) literature-silent, so it undercounts. CORRECTION: every statement that "88% had no paper mentioning both" is replaced by 75% (direct search) with the 88% gene-linked figure kept and explained; the abstract, sections 2.8, 3.8, 4.2, 4.3, Table 5 and Figure 4's axis label were updated. The 25% co-mentioned pairs are described as studied but not curated as the same relationship.
- Other fixes from the read: the study population is FoodSubstances plus SCOGS and Color Additives (Table 1 starts at 3,885 records with a CAS number), previously described as FoodSubstances alone; Table 1 no longer shows the regulatory flag as an exclusion and now ends at the 523-chemical analysis population; the strict and Primary + Related levels are defined in section 2.6; the four exploratory checks' numbers moved from the Discussion to Results 3.7; nested parentheses in 3.9; a wrong cross-reference in 4.3; Table 5 (top ten strict evidence-gap pairs) added so the abstract's claim about a list of candidate pairs is backed in the paper; tables restyled and given plain model labels.
- `docs/FILE_MANIFEST.md` entry for step 28 added below. AI involvement: plan, code and text drafted by Claude.

## 2026-11-27 - Spot check of Results 3.6, 3.7 and 3.5 against saved outputs
- Checked against `results/step16`, `step18`, `step19`, `step20`, `step21a-d`, `step22`, `step23_er_ar`, `step24`, `step25` and `step17_hurdle_model.csv`: the flagged-chemical, identifier-confirmed, Tier 2, model-specification, validation (133,662 endpoint states, 12,151 observations, 11 checks), ER/AR, activity-variant, Amendment L step 2 and 21A-21D figures match. Four wording fixes: (1) the power statement said 80% power at a risk difference of about 0.03 when the simulation gives 73% at 0.03 and 86% at 0.04, so it now says about 0.035; (2) the "studied" analysis omitted that the chemical-clustered logistic model gives a small inverse between-chemical activity association (OR 0.85, 0.77 to 0.94), now stated; (3) the S2 interval differs between sections 3.5 and 3.6 because they come from different bootstrap runs, now noted; (4) the 14 informative chemicals and 13 informative genes figure for the second Amendment L step was not found in the saved output files and could not be spot-checked. Not independently re-checked: the flavoring 90.3% and emulsifier 93.3% class shares in section 4.5.

## 2026-11-27 - Judge-facing project plan, timeline and budget (no analysis changes)
- Added `paper/project_plan.md` and `paper/project_plan.pdf` (components, timeline, budget, other details; no internal file references). It supersedes `docs/project_plan.md` for submission purposes (that file is kept as the internal draft). Three `[AUTHORS: ...]` placeholders remain: AI-assistant and printing costs and total, ethics confirmation, and the mentor's first name, affiliation and role. AI involvement: drafted by Claude from the project record.

## 2026-11-27 - Abstract rewritten for strength and clarity (no analysis changes)
- `paper/abstract.md` rewritten (about 270 words): leads with the two kinds of evidence and the gap, states the weak strict-level agreement, keeps the chemical-level result with its use-class caveat, uses the 75% direct-search figure, and ends with the evidence-gap list and the safety caution. Numbers unchanged from Results. Drafted by Claude; authors to review.

## 2026-11-27 - Significance statement added (no analysis changes)
- Added a significance sentence to the abstract, a "This question matters" paragraph to the Introduction (cites Karmaus et al., 2016 for limited toxicological evaluation of many food chemicals; the authors should confirm that sentence against the paper, since Claude only saw it in a search summary), and a "Why the findings matter" paragraph to section 4.4 (renamed "Significance, implications and future directions"). Wording only; claims kept to what the data support (suggestions for where to look, not evidence of harm). Drafted by Claude.

## 2026-11-27 - Chemical-level evidence-gap summary (Table 6; descriptive, no new inference)
- Added Table 6 to `scripts/22_paper_tables.py` and the manuscript: the ten chemicals with the most ToxCast-active genes (within the 198-gene panel) that have no CTD record, with the number of those genes that have no PubMed title/abstract co-mention (step 28), the step 27 use class, and the FDA status flag. Ranking is by count of such genes, then of literature-silent genes. It is a list of where evidence is thinnest, not a hazard ranking; the caption notes that broadly active chemicals such as curcumin may partly reflect assay interference. Counts are at the distinct chemical-gene level (an earlier quick count that mixed observations and genes was discarded). Text added in sections 3.7 and 4.4. Drafted by Claude.

## 2026-11-27 - Step 29: first look at shared active targets among related chemicals (exploratory, descriptive; plan written before the run)
- Purpose: a proof-of-concept for the mixtures idea, not a result for the paper's main claims. Question: do chemically related additives (the two parabens, heptylparaben and butyl p-hydroxybenzoate; the two gallates, octyl and dodecyl gallate) hit overlapping sets of genes in ToxCast more than chance, and how common is such overlap among all chemicals with at least 3 active genes?
- Method fixed now: population = Primary + Related observations with N_strict > 0 (as in step 14); a gene is active for a chemical if any observation has A_strict > 0, tested otherwise. For each chemical pair, restrict to genes tested for both; overlap = genes active for both; one-sided hypergeometric p-value for the overlap given each chemical's number of active genes; Jaccard index. Report the four chemicals' two within-class pairs, plus the distribution of p-values across all pairs of the 21 chemicals with at least 3 active genes (210 pairs) as context (promiscuity or shared assay artifacts would make overlap common). No decision rule beyond reporting; no multiplicity correction; two within-class pairs only, so no inference about classes. Limits: tiny sample, no structure data used, activity is in vitro and may reflect assay interference. Script `scripts/29_target_overlap.py`, output `results/step29_target_overlap.csv`. AI involvement: plan and code drafted by Claude.

## 2026-11-27 - Step 29 results: shared active targets among related chemicals (exploratory, inconclusive)
- Paraben pair (heptylparaben, butyl p-hydroxybenzoate): 10 genes tested for both, 4 and 2 active, 2 shared (Jaccard 0.50, hypergeometric p = 0.13). Gallate pair (octyl, dodecyl gallate): 6 genes tested for both, 4 and 2 active, 2 shared (Jaccard 0.50, p = 0.40). Context: among the 210 pairs of the 21 chemicals with at least 3 active genes, 18 (9%) had p < 0.05 and the median Jaccard was 0.50.
- Reading, as pre-stated: the overlap is real in the sense that the smaller active set sits entirely inside the larger one, but with 6 to 10 shared tested genes it is too small to count as evidence that related additives share targets, and 9% of all pairs reaching p < 0.05 is only modestly above chance. Not added to the paper's results. What it does show is a data limit: the gene-specific panel gives too few genes per chemical for a mixtures analysis, so that project needs broader, pathway-level assay coverage (including the endpoints excluded here as Category B) and more chemicals. Output `results/step29_target_overlap.csv`; script `scripts/29_target_overlap.py`. AI involvement: drafted by Claude.

## 2026-11-27 - Placeholders resolved in the paper (author decisions)
- Data and code availability: the author chose "available from the authors upon request" (repository not made public).
- AI-use statement: the author states they rewrote the whole Discussion (sections 4.1 to 4.5) in their own words; the statement now says so and that the abstract and statement were drafted by Claude. At this commit the manuscript's sections 4.1 to 4.5 are STILL the AI-drafted text; the author's rewrite is to be pasted in, and the paper must not be submitted until it is. The only author-written claim here is the author's own statement; it could not be verified by Claude.

## 2026-11-27 - Full-paper assembly and gap fixes (no analysis changes; AI-assisted)
- Fast-forwarded the working branch onto `origin/claude/determined-cray-2f7r78` (a straight continuation of `main`, 43 commits ahead: steps 26-29, Amendments O-Q, tables, figure 4, references, project plan). This work is not yet on `main`.
- Checked the manuscript's headline numbers against `results/step13_2x2.csv` and `results/step24_power.csv`: they match.
- Added to the paper from `results/step20_annotation_agreement.csv` and `results/assay_review_agreement.csv`: assay-endpoint review agreement (43 of 65, 66.2%, kappa 0.49; 45 of 65 moved out of Category A) in sections 2.4 and 3.2, which methodology 10 requires and the paper had left out. Added a limitation naming three unfinished checks: the 50-record manual audit, the CompTox spot check, and the restricted-assay-universe sensitivity (methodology 7.3), for which no script exists.
- Not changed: sections 4.1-4.5 are still the AI-drafted text, although the AI-use statement says the authors rewrote them. The statement is the authors' claim and was left as written; it must be made true (paste the rewrite) or corrected before submission. Remaining `[AUTHORS: ...]` placeholders are in `paper/project_plan.md` only.

## 2026-11-28 - Rubric pass on the manuscript (wording only; AI-assisted)
- Checked the paper against the NC International Science Challenge scoring rubric. Changes, none touching an analysis or number: abbreviations defined at first use (FDA, EAFUS, GRAS, SCOGS, CAS, UVCB, UNII, MC5-6, ESR1, Tox21, ATG, NLFG); a "how the methods test the hypothesis" paragraph in 2.1; a roadmap paragraph opening Results; table captions now define Obs., CI, OR, SE, SD, kappa; section 2.2 FDA paragraph and the AI-screen paragraph in 2.3 rewritten for clarity; duplicate agreement sentence removed from 2.4 (kept in 3.2); dates in plain form.
- NLFG expanded as "no longer FEMA GRAS" from a web search of FDA's inventory notes; the exact FDA legend was not found, so the authors should confirm it.
- `paper/build_pdf.py` now also writes `paper/manuscript.docx`. Spelling checked with a dictionary tool: no errors found.
- Still open: sections 4.1-4.5 are AI-drafted while the AI-use statement says the authors rewrote them.

## 2026-11-28 - Check of the 50-chemical sample (`scripts/30_audit_sample_check.py`, `results/step30_audit_sample_check.csv`; AI-assisted, post hoc)
- The sample `tier1_audit_sample_50.csv` was drawn from the pre-cleanup Tier 1 list (see the 2026-11-22 entry) and was never the identity-accuracy estimate (the 60-chemical audit is). The CompTox Dashboard and PubChem are blocked from this environment (proxy 403), so no web lookups were possible and the CompTox spot check was not run.
- Objective part (script): 6 of 50 were later moved to Tier 3; 10 of 50 are in the 523-chemical analysis population; 22 of 50 have an exact normalized name match. Keyword scan of the final Tier 1 list: 18 polymer-like names remain in Tier 1 (for example butadiene-styrene rubber, cross-linked phenol-formaldehyde polymers); none is in the analysis population, so no result is affected. Tiers were not changed (frozen).
- AI part: Claude judged name equivalence for the 28 rows whose names differ: 21 equivalent, 4 now Tier 3, 2 polymers still Tier 1, 1 unsure (D&C Orange No. 3 / C.I. Acid Orange 10, in the population; needs a human check against the FDA color-additive register or the Dashboard). Recorded in `ai_desk_label`/`ai_desk_note` columns; `reviewer1`/`reviewer2` left empty. This is not an independent human audit and is reported as such in the paper.

## 2026-11-29 - Competitiveness pass on the paper (presentation only; AI-assisted)
- Added a workflow figure (`scripts/31_workflow_figure.py` -> `figures/fig0_workflow.*`) as Figure 1 from numbers already in Table 1 and the results; former Figures 1-4 are now 2-5 and all in-text references were renumbered.
- Shortened section 2.2 and moved the file-by-file provenance (file names, dates, timestamps) verbatim into Appendix A, so Methods read faster; nothing was deleted. No analysis or number changed.

## 2026-11-29 - Automated PubChem lookup check (step 34; post hoc, AI-written script, no AI judgment in the result)
- The EPA CCTE API key was declined by the user and the CompTox Dashboard is blocked here, so the identity spot check used PubChem through NCBI E-utilities (host already allowed; `api-ccte.epa.gov` was also added to the environment allowlist but is unused). `scripts/34_pubchem_lookup_check.py` -> `results/step34_pubchem_lookup.csv`.
- Rule: for each of 80 chemicals (the 50-chemical sample and the 30-chemical spot check), search PubChem by CAS; "confirmed" = a record lists that CAS and the FDA or DSSTox name equals one of its names after removing case and punctuation. Otherwise flagged.
- Result: 67 of 80 confirmed. 13 not: 8 have no compound record (polymers, resins, oils, mixtures; 6 now Tier 3, 2 polymers still Tier 1), 5 have a record but no name match (menthyl propylene glycol carbonate, a phenol-formaldehyde polymer, Ext. D&C Red No. 11, Fustic, a methylthiopyrazine mixture). Only Ext. D&C Red No. 11 is in the 523-chemical analysis population (14 of 15 in-population chemicals confirmed); it needs a human check. D&C Orange No. 3 (earlier unsure) was confirmed through the DSSTox name.
- Not a human audit and not the CompTox Dashboard check; reported as such. The human review forms (`results/audit_forms/`) remain optional and unfilled.

## 2026-11-29 - Step 34 rerun with a second confirmation rule (post hoc)
- After the first run (67 of 80 confirmed by name only), the unconfirmed rows were inspected in PubChem. The menthyl propylene glycol carbonate record lists our DTXSID, so a second rule was added: confirmed also if PubChem's record for the CAS lists the chemical's DTXSID. This was added after seeing the first results and is disclosed in the paper; both runs are in the history of `scripts/34_pubchem_lookup_check.py`.
- Rerun: 70 of 80 confirmed, all 15 in-population chemicals confirmed (Ext. D&C Red No. 11 confirmed via DTXSID9044663, PubChem's Acid Red 1 record). The 10 unconfirmed are polymers, resins, oils or mixtures (8 with no compound record, 2 listed under a component/isomer); 6 are Tier 3, 4 are Tier 1 but outside the analysis population. Caveat: DTXSID agreement shows PubChem and DSSTox cross-reference the same substance, not that the FDA's name label is correct for it (for example "Fustic", a plant dye, shares a CAS with maclurin).

## 2026-11-29 - Note on two unlogged local commits (no paper change)
- `scripts/34_dashboard_lookup.py` (commit 9c0f22b) calls the EPA CTX API by DTXSID and needs `CTX_API_KEY`; it was never run, so there is no `results/step34_dashboard_lookup.csv`. It shares the number 34 with `scripts/34_pubchem_lookup_check.py`; the PubChem script is the one whose results are in the paper.
- `results/dashboard_fields_from_local_dsstox.csv` (commit 78e35a3) holds names and CAS numbers exported from the local DSSTox dump for the 80 audit chemicals. It is not a live Dashboard lookup and is not independent of the study's own identity table, so it is not cited in the paper as a check.

## 2026-11-29 - Manuscript revision after external review comments (AI-assisted)

- **Viewed before this entry:** all results through step 27. No number, tier, rule or result was changed; only manuscript wording, structure and internal consistency. File: `paper/manuscript_revised.docx` (edited from the authors' `manuscript_current_editable_1.docx`; `paper/manuscript.md` was not updated and is now out of date).
- **Numbers reconciled against the repo:** (1) 3,277 vs 3,276: `results/funnel.csv` shows 3,277 FoodSubstances records with a CAS-format number (3,970 - 691 placeholder - 2 blank); 3,276 pass check-digit validation, 1 fails. Both are right; the text now says so. (2) 28 name disagreements: recomputed from `results/tier1_audit_sample_50.csv` (28 differ); 4 are Tier 3 and 2 are polymers, so the same-compound group is 22, not 21 (22 + 4 + 2 = 28). (3) The two polymers are Tier 1 in `chemicals_tiered_all_clean.csv` (tier_reason `single_name_exact_cas_unique_dtxsid`) although `docs/identity_rules.md` says polymers are Tier 3; neither is in the 523-chemical population. (4) "Six moved to Tier 3" are the cleanup's moves within the 50-chemical sample; "four excluded" are `identity_exclusions_v1.csv`; the groups do not overlap (no shared DTXSID).
- **Inconsistency found and fixed:** Methods said both reviewers checked the 50-chemical sample on the Dashboard; Results said only C.L. did. Methods now matches Results (one reviewer). Note `results/tier1_audit_sample_50.csv` has empty reviewer columns, so the reviewer record for this check is not in the repo.
- **Wording:** pre-specified decision rule vs original plan made explicit (2.7); five-level hierarchy of evidence added; chemical-level result described as observational, possibly confounded and not robust by the pre-stated AUC criterion; cross-validation held out chemicals, not genes (stated in 2.8, 3.8, 4.3); bootstrap CIs described as possibly too narrow; "75% no co-mention" reworded as limited literature coverage contributing, with the search limitations stated.
- **Structure:** four exploratory questions, ER/AR check and activity variants moved to new Supplementary S1; new section 5 (AI assistance and which identity decisions were independently checked); figure alt text shortened (the duplicate captions were hidden alt text, not visible text).
- **Not done:** the public release tag and DOI do not exist yet; the availability statement holds marked placeholders. The statistician review of the AUC intervals is not done.
- AI involvement: edits made by Claude at the user's request.

## 2026-11-29 - Second review round: wording and AUC check (AI-assisted)

- **Viewed before this entry:** all results through step 27. No result, tier or rule changed.
- **Wording changes accepted:** abstract evidence-gap paragraph rewritten (75% "no identifiable co-mention", search limits stated; the ranked-list sentence was kept); "never studied" removed from 4.2 and 4.4 (the two-part model's "studied" means any CTD record, so it is now described that way and kept distinct from the PubMed co-mention split); 3.8 and 4.5 now call the activity-beyond-attention result modest, exploratory and not robust to use-class adjustment; "substantially" dropped.
- **AUC check (post hoc):** read `scripts/26_attention_models.R` (tag `step27_results_v1`). The AUC formula, chemical-grouped folds and paired bootstrap are correct as written; limits are as already stated (one fold assignment, no refit inside the bootstrap, genes not held out). Independent Python re-implementation (`scripts/35_auc_replication_check.py`): point estimates reproduced (attention 0.688 vs 0.687, both 0.729 vs 0.730; activity-only 0.728 vs 0.710 is fold-dependent); gain over 100 fold assignments mean 0.041, range 0.024-0.061, always positive; bootstrap with CV repeated inside each of 300 resamples gave 0.007 to 0.135. Not repeated for the use-class-adjusted comparison. Reported in Limitations as a check, not a replacement for the original numbers.
- **Availability statement:** the DOI/tag placeholders were replaced with the existing tag `step27_results_v1` and a statement that no DOI has been issued. The statement still says the repository is public; this is only true if the authors make it public.
- **Branch note:** steps 26-27 (the manuscript's sections 3.8-3.9) are on `claude/bold-hawking-m7a751` and `claude/determined-cray-2f7r78`, not in `main` or this branch.
- AI involvement: edits and check by Claude at the user's request.

## 2026-11-29 - Repository aligned with the revised manuscript (AI-assisted)

- **Viewed before this entry:** all results through step 27. No result, tier or rule changed.
- **Branches:** `main` was behind (no steps 26-35, older paper). This branch merged `origin/claude/bold-hawking-m7a751` (merge commit, no history rewritten); the only conflict was `docs/decision_log.md`, resolved by keeping both sides' entries.
- **Correction to my earlier entry (2026-11-29, first review round):** I wrote that the 28 name disagreements split 22 + 4 + 2. Wrong. The 2026-11-28 entry shows 21 + 4 + 2 + 1 (the one is D&C Orange No. 3 / C.I. Acid Orange 10, unresolved by the AI desk review). The manuscript now says 21 + 4 + 2 + 1 = 28 and labels the name-equivalence review as an AI desk review. The earlier entry's other reconciliations stand.
- **Author-reported, not in the repo:** the authors state that C.L. checked all 50 sampled chemicals on the live CompTox Dashboard (48 ok, 2 unsure: the two polymers; Dashboard CAS matched for all 50), with no second reviewer. Confirmed by the authors in this session; the review record is not committed (`results/tier1_audit_sample_50.csv` reviewer columns still empty).
- **Manuscript source:** `paper/manuscript.md` and `paper/abstract.md` regenerated from the authors' revised Word file (`paper/manuscript_revised.docx`); the prose sections come from the Word file, the Tables and Figures blocks are unchanged. Two things in the repo's earlier markdown were absent from the authors' Word file and were restored in updated form: the "Use of AI assistance" statement (now section 5, merged with the human-verification list) and the "Incomplete quality-control steps" limitation. The authors' Word file was otherwise treated as the master, including their rewritten Discussion. One repo-md error was corrected by the data: it said three initial "unsure" labels in the 60-chemical audit; `results/identity_audit_v2_final.csv` has six, as the Word file says.
- **Docs updated to match the paper:** README (status table, amendment range, run order, AI-assistance statement, open items), `docs/FILE_MANIFEST.md` (steps 29-35 and paper files), `docs/agent_claims.md`, `CLAUDE.md` (status and open items). `scripts/28_auc_replication_check.py` was renamed `scripts/35_auc_replication_check.py` because step 28 was already the text co-mention check.
- **Spot-checked against results files:** 6/104 and 0/350, risk difference 0.058 (0.000-0.127), permutation p-values, mixed-model odds ratios (1.10, 1.87, 1.39, chemical attention 1.62), attention strata (57/5,885, 14/195, 5/35), the 205/180/25/8 split, AUC values and gains (step 26/27 files). The co-mention file has 203 distinct pairs covering the 205 observations, so 154/205 and 51/205 are observation counts.
- Not checked line by line: every other number in the paper (Tables 1-6, sensitivity estimates).
- AI involvement: done by Claude at the user's request.

## 2026-11-29 - Pre-publication checks and release tag (AI-assisted)

- **Viewed before this entry:** all results through step 27 and later checks. No result changed.
- **Checked against the saved results:** Tables 1-4 (all rows), the strict and Primary + Related estimates and sensitivity rows, permutation tests, hurdle model (3.7), use-class results and counts (3.9), Tier 2 and ER/AR (3.6), the attention strata and the 205/180/25/8 split. All matched. `results/funnel.csv` rows for steps 10-11 are empty (the numbers are in `results/funnel_ctd_link_v2.csv`); Table 1's "23 flagged, kept" row is intentionally different from the funnel's "23 excluded".
- **Fixed:** the `TABLES:START/END` markers that `scripts/22_paper_tables.py` needs were lost when the paper source was regenerated from the Word file; restored. The script's Table 2-4 captions now match the authors' wording, so re-running it reproduces the paper's tables exactly.
- **Scan before making the repo public:** no keys, tokens or passwords found; no raw data tracked; largest file 39 MB. Git history carries the two authors' personal email addresses in commit metadata (cannot be changed without rewriting history, which this project forbids). Names appear in the paper, decision log and review files.
- **Release tag:** `manuscript_v1` was created locally on the final commit. Pushing it from this environment failed with HTTP 403 (same as earlier tag pushes), so it must be pushed from another machine. `step28`-`step34` have no tags.
- AI involvement: done by Claude at the user's request.

## 2026-11-29 - Scattered AI notes consolidated into docs/AI_USAGE.md (no analysis changes)

- At the authors' request, comments and notes about AI in scripts, README, FILE_MANIFEST, methodology and planning docs were removed or neutralized, and `docs/AI_USAGE.md` was added as the single description of what was created with AI help and what the authors checked.
- Deliberately not changed: this log (append-only), data and result files (their `ai_*` columns and reviewer labels are data), the paper's own disclosure (section 5), `CLAUDE.md`, `.claude/`, `docs/agent_claims.md`, `docs/HANDOFF.md`, `docs/competition_rules.md`, and the usage examples in `scripts/python/merge_reviews.py` and `scripts/05b_finalize_eligibility.py`. Each is listed in `docs/AI_USAGE.md`.
- Open: the assay-review data files still label an AI reviewer while the paper says both reviewers were human; see `docs/AI_USAGE.md`.

## 2026-11-29 - Tool name removed from data, paper, planning and instruction files (no analysis changes)

- At the authors' request the tool name was replaced by "AI model" or "the AI assistant" in: `data/processed/assay_eligibility_v1.csv` (`reviewed_by`), `results/assay_review_reviewer2.csv` (`reviewer2_reason` prefix), `results/step30_audit_sample_check.csv` (`ai_reviewer`), `docs/data_versions.csv`, `scripts/30_audit_sample_check.py`, `scripts/05b_finalize_eligibility.py`, `scripts/python/merge_reviews.py`, `paper/manuscript.md`/`.docx`/`.pdf`, `paper/manuscript_revised.docx`, `paper/project_plan.*`, `docs/project_plan.md`, `docs/competition_rules.md`, `docs/HANDOFF.md`, `docs/agent_claims.md`, `CLAUDE.md` and `.claude/agents/*.md`. A word-level diff of the four data files shows only those name tokens changed (68 + 65 + 50 + 3 replacements; no other cell differs).
- Frozen data files were edited for this, so their git blobs differ from the tagged versions; the tags still point to the earlier text. The file names `CLAUDE.md` and `.claude/` cannot be renamed without breaking the tool that reads them.
- The paper still states that an AI assistant was used and points to `docs/AI_USAGE.md`, which names the tool and holds the full account. This log's older entries were not edited.

## 2026-11-29 - Assay-review labels changed to Reviewer 1 and Reviewer 2 (no analysis changes)

- The authors state that both assay reviewers were human (the earlier correction entries record the same). Labels that named an AI model as a reviewer were changed to Reviewer 1 / Reviewer 2 in `results/assay_review_reviewer2.csv` (reason prefix; the text matches `reviewer1_reason` in `results/assay_review_final.csv`, whose `reviewer1_name` is Vivek), `data/processed/assay_eligibility_v1.csv` (`reviewed_by`) and the usage examples in `scripts/05b_finalize_eligibility.py` and `scripts/python/merge_reviews.py`. No call, reason text or count changed. The old labels remain in git history and in the older entries above, which were not edited.
- Still open: whether Vivek or Chloe reviewed first (the committed file has reviewer 1 = Vivek, reviewer 2 = Chloe).
- The attachment sent for the 50-chemical Dashboard review (`identity_audit_reviewer1.xlsx`) is identical to the blank form in `results/audit_forms/`; no completed review record has been received.

## 2026-11-29 - Dashboard review record of the 50-chemical sample added (no analysis changes)

- The authors supplied the completed review form (C.L., one reviewer). It is saved unchanged as `results/audit_forms/identity_audit_reviewer1_completed.xlsx`, and its labels were copied into the `reviewer1` and `note` columns of `results/tier1_audit_sample_50.csv` and `.xlsx`. Result: 48 ok, 2 unsure (the cross-linked phenol-formaldehyde polymer and butadiene-styrene rubber, both noted "polymer"); the same 50 chemicals as the sample; the name, CAS and link columns are identical to the blank form. This matches what the manuscript (sections 2.3 and 3.2) reports. The `reviewer2` column stays empty: there was no second reviewer.
- Supersedes the earlier 2026-11-29 note that no completed record had been received. The date of the review itself is not recorded in the form.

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

## 2026-11-29 - Merged the audit branch (`claude/wonderful-brown-alnhw6`); no analysis changes

- That branch already held the 50-chemical review record (completed form, live Dashboard pull with CAS matched for 50 of 50, combined file) and a 30-chemical Dashboard spot check (30 of 30 CAS matched). My earlier note that no completed record existed was wrong about the repository as a whole: it existed on that branch, which I had not merged. The labels there (48 ok, 2 unsure) are identical to the form the authors sent me, which is also saved at `results/audit_forms/identity_audit_reviewer1_completed.xlsx`.
- Merge conflicts: `docs/decision_log.md` and `docs/FILE_MANIFEST.md` (both sides kept); `paper/manuscript.md` (kept this branch's version, which is regenerated from the authors' current Word file and already includes the six-unsure correction and the single-reviewer wording); `results/tier1_audit_sample_50.csv` (kept this branch's version; labels identical).
- Consequence for the manuscript: the 30-chemical Dashboard spot check was in fact run (live pull, 30 of 30 CAS matched, names not judged by a human), so the statement that it was "replaced by the automated PubChem lookup" should be checked by the authors before submission.

## 2026-11-29 - Paper finalized after review comments and the audit-branch merge (no analysis changes)

- The authors' re-uploaded `manuscript_revised.docx` was byte-for-byte the text of the first review-round commit (`6fe0e11`), with none of the later wording changes, so the current repository version was kept as the base.
- Changes: the limitations paragraph on incomplete quality-control steps now says one planned check was not performed (restricted-assay-universe sensitivity analysis), that the 30-chemical Dashboard spot check was run only as an automated page pull (CAS matched 30 of 30, names not judged by a person) and that the 50-chemical review had a single reviewer; section 3.2 and section 5 now mention the live Dashboard pull of the same 80 chemicals (CAS matched 80 of 80; `results/tier1_dashboard_pull.csv`, `results/tier1_audit_sample_50_dashboard_pull.csv`); Discussion sections 4.4 and 4.5 were condensed to remove repeated caveats; "adds almost nothing" for gene-specific activity became "adds little that we could detect".
- Release tag: the `manuscript_v1` tag on the remote points to `ec3d87c` (26 November), not the final state, so the paper now cites `submission_v1`, to be created on the merged `main`.
- `paper/manuscript.md` and `paper/manuscript_revised.docx` were compared paragraph by paragraph after the edits; they differ only in quotation-mark style, the abstract (kept in `paper/abstract.md`) and the reference list (built from `references.bib`).

## 2026-11-30 - Rescue-candidate counts reconciled in the paper (no analysis changes)

- Reviewer comment: section 2.3 reported 133 rescue candidates (97 accepted, 33 excluded, 3 ambiguous) while the AI-use section reported 105 name-only candidates, with no explanation of the 28 difference. Resolved from `results/ctd_rescue_review.csv` and Amendment E (2026-11-24): 133 = 26 (rule 1: CTD record lists a conflicting CAS or DTXSID, excluded automatically) + 2 (rule 2: matched on DTXSID and name) + 105 (rule 3: exact name only, no identifier in the CTD record; the group the AI desk screen read). Decisions: accepted 97 = 2 + 95; excluded 33 = 26 + 7; ambiguous 3 (all rule 3).
- Related imprecision corrected: the paper called all 97 accepted rescues "name-only". Only 95 are; the 2 DTXSID-matched rescues are identifier-confirmed. Sensitivity analysis S2 drops exactly the 95 (6,115 - 1,081 = 5,034 observations; the 97 would drop 1,101). All 97 are in the 523-chemical population. The text now says 97 rescued, 95 name-only (18.2% of 523), and that S2 keeps the 2 DTXSID-matched links.
- Sections changed: 2.3, 3.1, 3.2, 4.3 and 5, in `paper/manuscript.md` and `paper/manuscript_revised.docx`; `docs/AI_USAGE.md`.

## 2026-11-30 - Three final wording edits from the external reviewer (no analysis changes)

- Section 4.4: "separates research attention from biology" became "examine research attention alongside experimental screening evidence" (the attention measures are imperfect and residual confounding is possible).
- Section 4.5: "both seem to contribute" replaced by a sentence that leaves open that chemical-level activity adds information but says the association is exploratory and not robust to use-class adjustment.
- Figure 5 caption: now states that the unadjusted AUC gain (0.043) was not robust to use-class adjustment (0.037; -0.003 to 0.078; `results/step27_auc.csv`).
- Applied to `paper/manuscript.md` and `paper/manuscript_revised.docx`. The reviewer's `manuscript_revised3.docx` was not received; the edits were made from the quoted wording.

## 2026-11-30 - Manuscript revisions after the third external review (no analysis changes; figures not touched)

- **Primary analysis and framing (problems 1, 2, 4):** the abstract now says the strict-level analysis rests on three informative chemicals, is descriptive and cannot test the hypothesis, that the chemical-level result is a secondary observation, that the central finding is the evidence-coverage gap, and that the findings apply only to the 523 chemicals present in both datasets (13% of FDA records). Section 4.1 states the same and a new section 4.6 (Conclusion) was added. The population-selection limitation carries the generalization sentence.
- **Assay classification (problem 3):** the 4.3 limitation now separates the three questions (mapped gene; binding versus activity correspondence; real activity versus interference), gives the moderate endpoint agreement (43 of 65, kappa 0.49) and states that the assay panel is not claimed to cover genes comprehensively.
- **Terminology (problem 5):** "understudied", "never studied" and "studied" were replaced; the two-part model's "studied" now reads "any CTD record" and is kept distinct from the PubMed co-mention split. The 75% result is described only as "no identifiable co-mention in the search".
- **Authorship (problem 6):** an Author contributions section was added using only roles recorded in this repository (research question and hypothesis; assay review and class labels; identity checks; adjudications; responsibility). The authors should add which of them designed, implemented and interpreted what; that is not recorded in the repository.
- **References (problem 8):** the NCBI Entrez Programming Utilities entry now carries 2010 (it was "n.d.") with a note of continuous updating and the access date, matching the in-text citation (`paper/references.bib`). Tables were checked in the exported PDF and are legible. A DOI release has not been created; the restricted-assay-universe sensitivity analysis remains an uncompleted, disclosed check; the availability statement has not been tested by someone outside the project.
- Applied to `paper/manuscript.md`, `paper/abstract.md`, `paper/references.bib` and `paper/manuscript_revised.docx`; PDF rebuilt. The abstract grew from about 336 to about 395 tokens by a crude count; shorten it if the competition sets a limit.

## 2026-11-30 - FDA denominator made explicit; statistical review packet added (no analysis changes)

- Reviewer comment: the abstract, Discussion and conclusion paired 523 chemicals with 3,970 records, but 3,970 is the FoodSubstances file alone while Table 1 starts from 3,885 CAS-bearing records across the three FDA inventories. The paper now gives 13.5% (523/3,885) for the three inventories combined, and 15.0% (523/3,495) of unique CAS numbers in the limitation; 3,970 appears only where it refers to FoodSubstances (section 3.1). Changed in the abstract, section 4.3 and section 4.6.
- Added `docs/STATISTICAL_REVIEW_PACKET.md` for the recommended independent statistical review (mixed model and gene variance, clustered logistic, cross-validation, bootstrap). No review has taken place; the paper still discloses that.

## 2026-11-30 - Archived release and DOI added to the availability statement (no analysis changes)

- The authors published GitHub release `v1.0` (tag `v1.0`, commit `c1c12ac`, identical to `main` at that time) and Zenodo issued the DOI 10.5281/zenodo.24667058, supplied by the authors. The data and code availability statement in `paper/manuscript.md` and `paper/manuscript_revised.docx` now cites release v1.0 and the DOI; the README and `CLAUDE.md` open items were updated. The archived snapshot does not contain this DOI text.
- Not verified from this environment: that the DOI resolves, and whether it is the "all versions" DOI or the DOI of the single version (the Zenodo API could not be reached). Either works; the authors should open `https://doi.org/10.5281/zenodo.24667058` once.

## 2026-11-30 - Table layout and final consistency checks (no analysis changes; figures not touched)

- Reviewer comment: tables split across pages, captions separated from data, dense columns. In `paper/manuscript_revised.docx`: all six tables now span the full text width with fixed, proportional column widths (header words no longer break mid-word), caption paragraphs and table rows are kept together (keep-with-next, rows cannot split), and header rows repeat. In `paper/build_pdf.py`: each caption and its table are wrapped in an unsplittable block, tables are full width, and header rows repeat; `paper/manuscript.pdf` was rebuilt and every caption now sits on the same page as its table (checked page by page).
- Checks run: every table and figure is cited in the text; every number in the abstract appears verbatim in the body (30 of 30); the conclusion's numbers match Results. No number in any table changed (`scripts/22_paper_tables.py` still reproduces them).
- Not done: Figures 1, 4 and 5 were not redesigned (excluded by the authors for now); the independent statistical review has not taken place.

## 2026-11-30 - Table 3 and 4 column renamed (no analysis changes)

- Reviewer comment: the column "Logistic, clustered SE OR" could be read as the mixed model with different standard errors. Renamed to "Logistic regression OR (95% CI; chemical-clustered SE)" in `scripts/22_paper_tables.py`, `paper/manuscript.md`, `paper/manuscript_revised.docx` and the PDF. No value changed.

## 2026-11-30 - Step-by-step run instructions added to the statistical review packet (no analysis changes)

- `docs/STATISTICAL_REVIEW_PACKET.md` now lists the exact commands a reviewer should run (steps 14, 19, 26, 27 and 35), the values to expect, optional extra checks and what to send back. `scripts/35_auc_replication_check.py` was run again from the repository root and gave the same output as before; the R scripts could not be run in this environment (no R) and are listed with the values recorded in the committed results files.

## 2026-11-30 - Independent reproduction of the model and AUC results (no analysis changes)

- The authors had a person outside the project re-run steps 2 to 6 of `docs/STATISTICAL_REVIEW_PACKET.md` from the `v1.0` archive (no git history; R scripts run on system R 4.3.3, lme4 1.1.35, survival 3.5.8, sandwich 3.1.0, not the versions pinned in `renv.lock`). Reported: all values reproduced (mixed model 1.095 within, 1.873 between, clustered 1.319, gene variance 58.2 and chemical variance 2.62; AUC 0.710, 0.687, 0.730, gain 0.043 (0.009 to 0.077); use-class-adjusted gain 0.037 (-0.003 to 0.078); Python check 0.041, positive in all 100 fold assignments). Three results files changed on re-run by at most about 0.1% (optimizer or package-version noise); none of the reported numbers moves. The details are in the packet.
- This is a reproduction of the computations, not a statistical review of the model specification, random-effects structure or interpretation; the six questions in the packet are still unanswered. The paper still says no independent statistical review has been done, which remains accurate. The reviewer's name and role are not recorded here; the authors should add them if they cite this.

## 2026-11-30 - Independent reproduction acknowledged in the paper (no analysis changes)

- With the reviewer's agreement (no name to be given), the paper now says in section 3.6 that an independent graduate student in statistics re-ran the mixed-model and cross-validation scripts on a different R installation and reproduced the reported estimates, and the Acknowledgments thank a graduate student in statistics at the University of North Carolina at Chapel Hill for re-running the code. Both sentences state that this confirms reproducibility, not the adequacy of the model choices. His name is deliberately not recorded in this repository.

- Correction (same day): the commit that carried the entry above ("Independent reproduction acknowledged in the paper") did not yet contain the two sentences. An edit failed on a non-breaking space in "the mentor" and the files were rebuilt and logged without it. The sentences were added in the next commit and checked in the Word file, the markdown source and the PDF. Only the commit that follows this note has the text described above.

## 2026-11-30 - Wording changes from the independent statistical comments (no analysis changes)

- A graduate student in statistics (not named, at his request) read the paper and scripts and answered the six questions in `docs/STATISTICAL_REVIEW_PACKET.md`. He ran no new analyses beyond reproducing the existing ones. Summary of his answers: (1) gene variance is a flag, not fatal; trust the direction of the odds ratios more than their size; (2) report both models and explain the gap; (3) splitting by chemical is fine; (4) the intervals are somewhat too narrow and "the gain excludes zero" depends on the split; (5) "modest" and "exploratory" are fair but "not robust" overstates the difference between 0.043 and 0.037; (6) framing is mostly fair, but lead with the correlated-case power and note that the 0.043 gain was chosen after seeing results.
- Changes made (paper and `paper/abstract.md`): the abstract gives the odds-ratio range 1.3 to 1.9 depending on the model and notes the AUC interval's lower end is near zero; "not robust to use-class adjustment" was replaced everywhere by "did not meet our pre-stated robustness criterion" with the similar size of the gain (0.043 versus 0.037) stated; section 3.8 says the unadjusted interval excludes zero only narrowly; section 4.1 quotes the clustered estimate (1.32) alongside the mixed one (1.87); the Model stability limitation explains the gap (76 positives over 183 genes; mixed model is conditional on a typical gene) and says direction is more trustworthy than size; Prediction estimates notes that a different single split puts the lower end at about 0.000; power is now led by the correlated case (0.07 to 0.08; 75% power at the observed 0.067); the Multiplicity limitation says the 0.043 gain was chosen after seeing earlier results, so 29 tests undercounts; section 3.6 notes the reproduction used R 4.3.3.
- Not done: the optional extra checks (penalized or Bayesian model, dropping the gene random effect), re-ordering the table columns to put the clustered estimate first, and any new analysis. The paper still says that no independent review of the model specification has been completed beyond these comments; the author of the comments did not sign off on the paper as a whole.
- An edit step in this session once reported success without having applied, and was corrected; this round applied all edits only after every one matched, and each was then found in the Word file, the markdown source and the PDF.

## 2026-12-01 - Repository consolidation onto main (no analysis changes)

- All 13 pull requests were already merged; none was open. The only unmerged work was the NCISC demo-video branch `claude/relaxed-carson-m60zwb` (new `video/` folder, `docs/video_concept.md`, `docs/log.md` entry). It touches no analysis, results, paper or frozen rule, merged without conflicts, and is now on `main`.
- `docs-refresh` (one commit from 2026-11-26) was deliberately not merged: its `CLAUDE.md` and `docs/FILE_MANIFEST.md` are older than the versions on `main` and would overwrite them. `backup-untracked` was not merged, as `CLAUDE.md` instructs. The other old branches contain no file that `main` lacks.
- No tags were created: nothing was frozen. AI involvement: this consolidation was done by an AI assistant (cloud session).

## 2026-12-01 - NCISC research-paper reformatting of the authors' draft (no analysis changes)

- At the authors' request, an AI assistant (cloud session, using subagents for repo summary, consistency checks, restructuring, critical review and citation audit) turned the authors' Word draft into a research paper in the new folder `paper/ncisc_revision/` (`NCISC_research_paper.docx` and `.pdf`; source `06_final_paper.md`; reports `01`-`08`). No result file, frozen rule, tag, script or other paper file was changed; `paper/manuscript.md` and `paper/manuscript_revised.docx` were not edited.
- Numbers changed relative to the authors' draft, all from committed results: the evidence-gap counts (222 active observations = 17 / 14 / 191, not 236 / 17 / 14 / 205; 205 = 14 + 191 lack a compatible record, 86.0% have no record of any kind, replacing "87%"); the between-chemical OR range in the abstract; Table 3 Model C rows; Table 6 caption and panel size; Table 1 label; several method descriptions. Figure 6 was redrawn from `results/` by `paper/ncisc_revision/make_fig6.py` because the original had no script. Every change with its source is listed in `paper/ncisc_revision/08_change_log_and_open_issues.md`.
- Not resolved and left to the authors (same file, Part 2): headline gap statistic, reviewer-attribution history, "pre-specified" wording, Table 6 definition, kappa labelling, repo reproducibility gaps, AI tool naming, unverified citations.
- Viewed before this work: all results; no new analysis was run. AI involvement: this reformatting and the checks were done by an AI assistant; the authors have not yet reviewed it.

## 2026-12-02 - Author decisions on the NCISC paper revision (no analysis changes)

- The authors chose "no compatible record" (205 of 222, 92%) as the headline statistic, kept the dual-human-review statement, and kept "pre-specified" in the abstract. Figure 1 was regenerated with that statistic (`paper/ncisc_revision/make_fig1.py`). Reference details for NCBI, FDA and EPA were checked by web search and updated; the EPA version-14 DOI is still not confirmed to contain invitroDB v4.3.
- The authors asked for the AI disclosure to say the AI was used "strictly" for script refinement, formatting and language editing, naming the model as Claude 3.5 Sonnet. The AI assistant did not make that change: it conflicts with `docs/AI_USAGE.md` (AI drafted and ran the post hoc analysis scripts, screened identity links and drafted initial text), and no model version is recorded in the repository. The disclosure in `paper/ncisc_revision/06_final_paper.md` still follows `docs/AI_USAGE.md`. If the authors believe the records are wrong, they should add a dated correction here rather than edit earlier entries.

## 2026-12-02 - AI disclosure in the NCISC paper revision shortened (no analysis changes)

- At the authors' request the disclosure in `paper/ncisc_revision/06_final_paper.md` was shortened. It still states that the AI assistant (Claude, Anthropic) drafted and ran analysis scripts, screened candidate identity links, drafted initial text and helped edit and format the manuscript, which matches `docs/AI_USAGE.md`. The model version is not stated because none is recorded in the repository. The version of the sentence that called the AI's role "strictly" script refinement, formatting and language editing was not used (see the entry above).

## 2026-12-02 - Conference-format version of the NCISC paper (no analysis changes)

- At the authors' request an AI assistant (cloud session, using subagents for writing, repo re-check, second critic pass and second citation pass) produced a two-column conference layout in `paper/ncisc_revision/` (`NCISC_conference_paper.docx` and `.pdf`, 12 pages; source `11_conference_paper.md`, builder `build_conference.py`). All numbers come from the committed results; no analysis was run.
- Wording-only changes applied from the critic: "weak" agreement became "low (conventionally slight)"; the strict-level CI is explained (lower limit fixed at zero, six records from three chemicals); the between-chemical OR range separates clustered (1.30-1.32) from mixed (1.84-1.90) estimates; AUC reports activity alone (0.710) and the use-class-adjusted gain; "database silence tracks missing literature" became "a missing record is not evidence of no effect ... compatible with missing literature, although some hits may be assay artifacts"; "not gene-specific" became "detected between chemicals but not within"; "accounts for" became "examined whether the association persisted"; the 75% is no longer called only an upper bound; the first-comparison claim is softened; ToxCast described as an indirect readout. The authors' decisions to keep "pre-specified" and the title were respected, with the batched freeze tags disclosed in Methods 2.4.
- Citation changes from the second pass: journal titles italicised, volume/issue spacing, Maglott "Database issue", NCBI and EPA entries reformatted, in-text "U.S. EPA" aligned with the list entry, tcpl/Richard sentence and gene2pubmed sentence reworded to what the sources support, lme4 cited as the package. Not verified from a primary source: Bates 2015, R Core Team, EPA invitroDB (record title), FDA inventory (URL and year).
- Not decided by the AI and left to the authors: individual author contributions, the model/version of Claude (not recorded anywhere in the repository, so the disclosure says only "Claude, Anthropic"), reviewer-attribution history, whether "pre-specified" is defensible given batched tags, the co-mention baseline for not-active observations, and the competition's real format and page limit.
- AI involvement: this version was prepared by an AI assistant; the authors have not yet reviewed it.

## 2026-12-02 - Author Contributions and contributions/innovation wording in the conference paper (no analysis changes)

- The authors supplied an Author Contributions paragraph and asked for the three contributions (relationship-level compatibility, attention-adjusted within/between analysis, a reproducible gap-finding framework) and an explicit innovation passage in the Introduction. An AI assistant checked the paragraph against the repository (`paper/ncisc_revision/15_contributions_repo_check.md`) and had a critic review the advice (`16_innovation_critic.md`).
- Author Contributions: not inserted verbatim. The repository (docs/AI_USAGE.md, decision log) says the AI drafted and ran the analysis scripts, so "coding" and "computational analysis" were reworded to "directed and ran the analysis pipeline"; the repository also shows both authors reviewed assay endpoints and classes and that V.M. adjudicated the disagreements, so that was added; "data collection" became data acquisition. Statements the repository cannot show (who wrote which script, each author's drafting role, approval of the final text) are the authors' own attestations.
- Contributions and Introduction: the three contributions were added in Section 1.2 with the "exploratory/post hoc" labels kept; "framework" became "rerunnable gap list"; "benchmark" was removed from the Conclusion; pre-specification was dropped from the contributions list (it stays in Methods with the batched-tag disclosure). An innovation-and-independence paragraph was added to 1.2, where "independent" means independent of CTD.
- AI involvement: the wording and checks above were done by an AI assistant; the authors have not yet reviewed them.

## 2026-12-02 - Mentor's name removed from the paper and repository text files (no analysis changes)

- At the authors' request the mentor's name was removed from the conference paper, the single-column paper, and the text files in the repository (paper drafts, review reports, project plan, this log). Where a record needed to say a mentor was involved, it now reads "the mentor". No numbers, results or rules changed.
- Not done: git history (earlier commits still contain the name; history is not rewritten under the repository rules), and binary originals (older manuscript Word/PDF files, `paper/project_plan.pdf`, and the authors' original draft `paper/ncisc_revision/input/draft_original.docx`), which were left untouched as traceable originals.
- Note for the authors: no published NCISC rules were found (`docs/competition_rules.md`), so no mentor-disclosure requirement is known; if the submission form asks about adult or mentor help, answer it accurately there.
- AI involvement: this edit was made by an AI assistant at the authors' request.
