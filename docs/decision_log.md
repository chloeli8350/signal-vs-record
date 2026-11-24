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

## 2026-11-24 - Provenance clarifications (no analysis changes; no CTD results viewed)
- Identity file: the tiered CAS-level file was finalized 2026-11-22, before ToxCast data were joined. Tag tier1_v1 was applied retrospectively on 2026-11-24 to commit <hash>; it was not backdated. The Part 1 cleanup scripts (clean.py, detect.py) were committed later, in e8fba36. The cleanup did not use ToxCast information: [CONFIRM yes/no].
- ATAD5 (aeid 781) was moved to Category C in eligibility v1.1 because [REASON]. Activity results for this endpoint [had / had not] been seen at that point. No CTD data had been opened.
- Assay review: the student first made independent calls (commit fd9eea1). The final review file instead merges independent calls by Claude (AI, disclosed) and Chloe (6e8b270). The student's file was removed from the working tree because [REASON] and is kept as results/assay_review_student_original.csv. The student adjudicated all 22 disagreements (cf055c4). Agreement 43/65 (66.2%and kept. The audit covered flagged endpoints only, so it does not validate the unreviewed Category A endpoints.

## 2026-11-24 - Identity file first committed
- The cleaned tiered file (data/processed/chemicals_tiered_all_clean.csv) was not committed until 2026-11-24. Its modification date was [DATE] and its SHA-256 is [HASH]. It was used as the identity file for Parts 2 and 3 from 2026-11-22. Tag tier1_v1 marks its first commit; it is not a freeze made before ToxCast was joined.
- The identity cleanup did not use ToxCast information: [CONFIRM yes/no].

## 2026-11-24 - Superseded pre-cleanup files
- data/processed/chemicals_tier1.csv (3,100 rows) is the Tier 1 list before the 2026-11-22 cleanup moved 380 complex materials to Tier 3. Renamed superseded_chemicals_tier1_pre_cleanup.csv. scripts/02_tier_chemicals.R, which reads it, is superseded. All ToxCast steps (03_load_toxcast.py, 07a_assay_inventory.py) use chemicals_tiered_all_clean.csv (Tier 1 = 2,720).
- results/tier1_audit_sample_50.csv was drawn from the pre-cleanup list. It is not used as the identity-accuracy estimate for the final Tier 1; a new sample will be drawn from the analysis population.

## 2026-11-24 - Population and zero-gene-record rule (frozen before any ToxCast-vs-CTD association is viewed)
- Primary population: Tier 1 chemicals with at least one usable ToxCast Category A result AND an accepted CTD chemical link (n = 426 per results/funnel_ctd_link.csv).
- Coding: for a chemical-gene pair, CTD evidence = 1 if CTD has at least one curated human interaction for that chemical and gene (at the compatibility level being analyzed), otherwise 0, read as "no curated human evidence", not as proof of no effect. A linked chemical with no human gene interactions at all (199 of 426) stays in the primary population, with all its pairs coded 0.
- Chemicals with no accepted CTD link (360 Category A chemicals) are outside the population. They are described as "not linked to CTD", never as "no evidence".
- Sensitivity analysis S1 (pre-specified): repeat the analysis only on chemicals with at least one human gene interaction (n = 227).
- Reporting: both analyses are reported whatevere favors well-studied chemicals, so conclusions apply to curated food-use chemicals.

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
