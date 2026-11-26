# Do High-Throughput Screening Hits Agree With Curated Literature?

## A coverage-aware comparison of EPA ToxCast and the Comparative Toxicogenomics Database for FDA-listed food-use chemicals
**Author:** Vivek Mav  
**Institution:** [school name still needed]  
**Study status:** Analysis complete through the primary descriptive and exploratory-model stages (Amendments A-K); a post-hoc exploratory extension (Amendment L) is drafted and under review but not yet run. Methods and Results below are drafted from committed output files; Discussion is not yet written.

---

# 1. Introduction

Food-use chemicals are evaluated through multiple sources of scientific evidence, including experimental high-throughput screening and findings from published studies. However, these sources capture different aspects of biological activity and may differ in their coverage of chemicals, biological targets, and experimental outcomes.

The U.S. Environmental Protection Agency's ToxCast program uses high-throughput in vitro assays to characterize chemical interactions with biological targets and pathways. The Comparative Toxicogenomics Database (CTD) provides curated chemical–gene interaction records extracted from published scientific literature. Comparing these resources may help characterize where experimental screening results and curated literature evidence converge or differ.

However, apparent disagreement between the datasets may reflect differences in assay coverage, biological relationships measured, chemical identity mapping, and the availability of published research rather than true biological disagreement.

This study investigates whether chemical–gene pairs with stronger ToxCast activity are more likely to have a compatible curated interaction record in CTD, focusing on FDA-listed food-use chemicals.

**Research question:** To what extent is ToxCast bioactivity associated with the presence of compatible curated chemical–gene interaction records in CTD for FDA-listed food-use chemicals?

**Hypothesis:** Chemical–gene pairs exhibiting stronger ToxCast bioactivity will have a higher probability of a compatible curated CTD interaction record, after accounting for differences in chemical and gene coverage.

The study is hypothesis-generating. ToxCast activity is not interpreted as proof of human toxicity, and the absence of a CTD record is not interpreted as evidence of safety.

---

# 2. Methods

## 2.1 Study design

This study uses a computational observational design integrating FDA food-use chemical records, EPA ToxCast high-throughput screening data, DSSTox chemical identifiers, and CTD chemical–gene interaction records.

The primary analysis will examine chemical–gene relationships rather than treating individual assay records as independent observations. Chemical identity, assay coverage, gene coverage, and interaction compatibility will be evaluated before statistical modeling.

## 2.2 Data sources

### FDA food-use chemical records

The initial study population was drawn from the U.S. Food and Drug Administration's *Substances Added to Food* inventory, formerly known as EAFUS. The downloaded file, `FoodSubstances.csv`, was obtained on November 5, 2026. Its file header identifies September 8, 2026, as the source's last-updated date.

Additional FDA-related source files retained for identity review and potential supplementary analyses included:

- `GRASNotices.csv` — source last updated November 2, 2026.
- `SCOGS.csv` — source last updated February 13, 2025.
- `ColorAdditives.csv` — source last updated August 14, 2026.

All four files were downloaded on November 5, 2026. These inventories represent distinct FDA information sources and are not assumed to describe equivalent regulatory statuses.

### Chemical identity mapping and DSSTox

Chemical identifiers were harmonized using the EPA FDAFOODSUBS chemical list, `Chemical List FDAFOODSUBS-2026-11-21.csv`, exported November 21, 2026. This file was used to associate CAS Registry Numbers with DSSTox substance identifiers (DTXSIDs).

A separate DSSTox chemical-characterization reference dump was retained locally for chemical identity review and cross-reference. The EPA FDAFOODSUBS mapping file and DSSTox reference dump were treated as distinct resources. A mapping obtained from the former was not considered independent validation by the latter.

### EPA ToxCast

The primary ToxCast activity file was `mc5-6_winning_model_fits-flags_invitrodbv4_3_AUG2024.csv` (file designation: August 2024). Supporting assay annotation, target mapping, cytotoxicity, and analytical quality-control files carry August 2025 designations. Before integration, assay identifiers were compared across files. All 1,583 assay endpoint identifiers (*aeid*) in the hit-call file were present in both the annotation workbook (1,647 endpoints) and the target-mapping workbook, and the endpoint names agreed for all 1,583 endpoints matched by *aeid*. This establishes consistency of identifiers and names, not that data processing is identical across versions. Individual file designations are retained in the provenance record.

The primary hit-call file (file designation AUG2024) and the supporting annotation and target-mapping files (designation AUG2025) were checked for consistency before integration. All 1,583 assay endpoint identifiers (aeid) in the hit-call file were present in both the annotation and target-mapping workbooks, which contained 1,647 endpoints each.

Supplementary assay metadata were obtained from the supporting files listed below. Their individual file designations and dates are retained in the project provenance documentation:

- `assay_annotations_invitrodb_v4_3_AUG2025.xlsx`
- `assay_target_mappings_invitrodb_v4_3_AUG2025.xlsx`
- `cytotox_invitrodb_v4_3_AUG2025.xlsx`
- `analytical_qc_invitrodb_v4_3_AUG2025.xlsx`
- `invitrodb_v4_3_release_note_21AUG2025.html`

The primary MC5–6 file and supplementary metadata files have different file designations and dates. Assay identifiers and relevant metadata fields will be checked for consistency before integration. The version designation and provenance of each individual file will be retained in the data record.

The ToxCast data-processing framework is described by Filer et al. (2017).

### Comparative Toxicogenomics Database

Curated chemical–gene interaction records were obtained from the Comparative Toxicogenomics Database (CTD). The downloaded files were:

- `CTD_chem_gene_ixns.tsv.gz`
- `CTD_chemicals.tsv.gz`

The interaction file contains chemical identifiers, gene identifiers, organism information, interaction descriptions, interaction actions, and PubMed identifiers. The chemical catalog contains chemical identifiers and cross-reference fields, including CAS Registry Numbers and DTXSIDs.

The CTD chemical–gene interaction file (`CTD_chem_gene_ixns.tsv.gz`) reports a generation date of October 29, 2026, at 12:43:06 EDT. The CTD chemical catalog (`CTD_chemicals.tsv.gz`) reports a generation date of October 29, 2026, at 12:27:38 EDT. These timestamps represent report-generation dates rather than independently verified download dates. The two files were retained as separate resources, and their respective generation dates were recorded in the project provenance documentation. CTD database update publications by Davis et al. (2025, 2026) provide background on the database and its curation.

### Data provenance and file integrity

The original downloaded files were retained in their source directories. A SHA-256 checksum log, file_checksums_sha256.txt, was maintained with the project files to record file hashes and support subsequent verification of file integrity. Source-reported update dates, download or export dates, file-version designations, and original file locations are retained separately.

## 2.3 Chemical identity harmonization

FDA-source records were linked to DSSTox substances by exact CAS Registry Number match, and only records with a unique, check-digit-valid match whose CAS agreed with DSSTox and that carried no material flag were retained as Tier 1 (Tier 2 and Tier 3 records were excluded from the primary analysis and counted). Tier 1 substances were linked to CTD chemical identifiers (MeSH IDs) by exact CAS match. Chemicals without a CAS match were rescued only by exact, case-normalized name or synonym match to CTD, with no fuzzy matching; each of the 133 candidates was checked against its CTD chemical page and accepted, excluded, or marked ambiguous (results/ctd_rescue_review.csv: 97 accepted, 33 excluded, 3 ambiguous), and 97 rescued links were accepted. *[DISCLOSE: describe any AI-assisted desk screening of the rescue candidates, who made the final decisions, and that the second review of the 30 rows was also AI-assisted — in Vivek's and Chloe's own words; see Amendment E in docs/decision_log.md for what actually happened.]* A random audit of 60 linked chemicals was reviewed independently by two reviewers (Appendix, identity audit; results/identity_audit_v2_final.csv); no identity errors were found (0/60; exact 95% CI 0% to 6.0%), and three rows with an initial "unsure" label from both reviewers were resolved against identifier chains (UNII, CAS, DTXSID, MeSH) to a final "ok" label. Four chemicals flagged in earlier checks were excluded (data/processed/identity_exclusions_v1.csv). The analysis population is the 523 chemicals with an accepted CTD link, at least one eligible ToxCast result, and no identity exclusion.

## 2.4 ToxCast data processing

ToxCast data came from invitroDB v4.3, MC5-6 level (file designation AUG2024; see §2.2 for the full provenance and version-consistency check). Assay endpoints were classified before any CTD data were examined: Category A endpoints measure a specific, mapped human gene target; Category B (broader pathway) and Category C (nonspecific or ambiguous) endpoints were excluded from the primary analysis. Restricted to chemicals actually tested (the 786-chemical Tier 1 + Category A population), 292 Category A endpoints cover 198 human genes (docs/decision_log.md, minimum assay-opportunity rule entry; results/assay_inventory_by_gene.csv). For each chemical and endpoint, replicates were consolidated and the result was assigned one of three states: active, inactive with evaluable data, or inconclusive; a missing value was never treated as inactive. Chemical-specific cytotoxicity-burst information was used to classify each active result. The primary (strict) definition of gene-specific activity counts an active result only when it was not identified as near or above the cytotoxicity-burst region. A lenient definition additionally counts actives with an inconclusive cytotoxicity classification, and an unfiltered definition counts every active result. Active results that were not counted as active under a given definition were excluded from that definition's denominator and were not treated as inactive.

## 2.5 CTD data processing

Human (organism ID 9606) curated chemical-gene interaction records were taken from a single dated CTD release and expanded to one row per interaction action; each action carries one of three types (binding, activity, expression). Interactions whose text contains a bracketed compound (for example, a chemical in combination with another) were flagged and analyzed separately in a sensitivity analysis. For each chemical, the number of unique CTD PubMed IDs and the number of distinct curated human genes were computed as descriptive measures of literature volume.

## 2.6 Defining compatible biological relationships

Each ToxCast endpoint belongs to one of 19 assay classes defined by assay source, design, measurement type, mode and signal direction. Two reviewers independently judged, for each class, whether its measurement corresponds to a CTD relationship category (binding or activity) as Primary compatible, Related but not strictly compatible, or incompatible, using the assay documentation and CTD definitions; the two reviewers agreed on the final label for 18 of 19 classes (results/compat_agreement.csv). The one disagreement (class C10) was adjudicated against the endpoint documentation: three of four KINOMEscan endpoint descriptions confirmed binding, the fourth was missing, so the class-level rule (all endpoints must be confirmed for Primary) set the final label to Related. Six classes (C01, C02, C05, C09, C13, C16) were labelled Primary. Eleven further classes were labelled Related and were reserved for secondary analyses; two classes (C18, C19) had no CTD category in the overlap table and were excluded. A CTD record counts as the same relationship only if its type (binding or activity) matches the relationship category of the ToxCast endpoints in the observation. *[The 18/19 class-level agreement (Cohen's kappa ~0.88, computed directly from results/compat_agreement.csv — not yet produced by a committed script; add one if this number is to be cited in the final paper) is a simple, not weighted, measure; confirm this is how you want it reported.]*

## 2.7 Statistical analysis

*Analytical unit and measures.* The unit was a chemical-gene-relationship observation (relationship = binding or activity), with a shared chemical-gene pair identifier. The ToxCast measure was the family-balanced activity proportion A, the unweighted mean over represented assay families of the proportion of evaluable endpoints that were active; the number of evaluable endpoints (N) and assay families (F) were retained. The CTD outcome was 1 if a curated human record of the same relationship type existed for the chemical and gene, otherwise 0. A value of 0 means that no compatible record was identified, not that no effect exists. Records with the right chemical and gene but a different relationship type were counted as identifier-only and reported separately.

*Pre-specification.* The plan, its amendments (A to L) and the dates they were written are in docs/decision_log.md. The primary analysis was specified at the strict level (Primary classes only). An association-blind feasibility assessment, run before any activity-by-CTD comparison, found too little outcome variation at the strict level (6 CTD-positive observations, 3 chemicals with both outcomes) for a mixed model, so, following the pre-specified decision rule, the primary analysis was narrowed to a descriptive evidence-coverage analysis. Analyses that include Related classes are reported as exploratory.

*Descriptive analysis.* We report 2x2 tables of ToxCast activity (A > 0) against CTD representation, the risk of a CTD record among active and not-active observations with exact (Clopper-Pearson) 95% confidence intervals, the risk difference, Cohen's kappa and raw agreement with 95% bootstrap intervals that resample chemicals (2,000 resamples, seed 20261125), and a restricted permutation test in which CTD labels were shuffled across observations within each chemical (10,000 permutations, seed 20261124; a companion analysis shuffled within chemical and relationship). Because observations from one chemical are not independent, Fisher exact p-values (provided in the supplementary tables) are not used for inference. Family-level tests used observations built from a single assay family with Benjamini-Hochberg adjustment at 5% false discovery rate. Sensitivity analyses varied the activity definition, restricted to chemicals with any curated human gene record (S1) and to identifier-confirmed links (S2), required at least two evaluable endpoints, and excluded compound CTD interactions.

*Exploratory models.* At the Primary + Related level we fitted logistic models with chemical and gene random intercepts (lme4), with within-chemical activity (the observation's A minus the chemical's mean A), between-chemical activity (the chemical's mean A), log endpoint count and relationship; Model B added literature volume (standardized log of 1 + unique PubMed IDs) and Model C added the number of curated human genes. Each model was also fitted as a logistic regression with chemical-clustered standard errors. Odds ratios for activity are per 0.10 increase in A. All analyses used Python 3.11 and R 4.4; code, seeds and intermediate tables are in the project repository. *[DISCLOSE: state how AI assistance was used in analysis code, drafting and review, in line with docs/competition_rules.md's disclosure standard — NCISC has no published AI-assistance policy, so this should describe, in Vivek's and Chloe's own words, exactly which steps had AI drafting/review and which decisions were the student's.]*

*Post-hoc extension.* A secondary, hypothesis-generating extension (Amendment L, docs/decision_log.md) — a two-part "studied vs. confirmed-given-studied" model and a descriptive evidence-gap priority table — was proposed after the above results were known, motivated by the literature-volume finding in §3.5. As of this draft it is written and twice independently code-reviewed but has not been run on real data, is not yet reviewed by Vivek, and is not included in the results below. If completed and approved in time, it belongs in a separate subsection, clearly labelled post-hoc.

---

# 3. Results

## 3.1 Initial data coverage

The initial FDA FoodSubstances dataset contained 3,970 records. Of these, 3,276 had a valid CAS Registry Number (format and check-digit validated), 691 carried FDA placeholder identifiers (beginning with 977), 2 had no identifier, and 1 failed check-digit validation. Of the 3,276 chemicals with valid CAS numbers, 3,038 (92.7%) mapped to a DSSTox substance identifier through the EPA FDAFOODSUBS list, 914 (27.9%) were represented anywhere in the ToxCast MC5–6 hit-call file, and 1,117 (34.1%) matched the CTD chemical catalog by CAS or DTXSID. A total of 508 (15.5%) were represented in both. These are raw coverage checks before chemical-identity tiering; the analysis population is defined by the narrower, tiered funnel below.

After excluding complex materials (UVCBs), unresolved identities, and FDA regulatory-status flags, 2,720 chemicals were retained as Tier 1. *[A pending FDA regulatory-status-flag decision (23 Tier 1 chemicals flagged PROHIBITED/NLFG/DELISTED) is marked "decision needed" in results/funnel.csv and is one of the two still-unapproved DRAFT amendments in docs/decision_log.md — confirm whether this is resolved before finalizing this count.]* Of the 2,720 Tier 1 chemicals, 786 (28.9%) had at least one evaluable ToxCast Category A result, and 705 (25.9%) had an accepted CTD chemical link, including the 97 accepted via name-only rescue (§2.3; Amendment E). The analysis population — chemicals meeting both the ToxCast and CTD criteria, with no identity exclusion — is 523 chemicals, of which 250 (47.8%) had at least one curated human gene interaction in CTD (results/funnel_ctd_link_v2.csv).

## 3.2 Chemical identity validation

The identity audit of 60 randomly selected linked chemicals found no errors (0/60; exact 95% CI 0% to 6.0%). Three rows (anisyl formate, 2,6-dimethyl-5-heptenal, sclareolide) received an initial "unsure" label from both independent reviewers and were resolved to "ok" using identifier chains (UNII/MeSH/CAS cross-reference); no row's final label disagreed with its resolution. Name-only rescue links (97 of the 523 population chemicals, 18.5%) are analysed separately in sensitivity analysis S2, which excludes them.

## 3.3 ToxCast assay coverage and bioactivity

The analysis used 292 Category A endpoints on 198 genes, classified into 19 assay classes. After cytotoxicity classification, Category A results across all chemicals comprised 2,126 active, 11,292 inactive-evaluable, and 6,309 inconclusive calls, with no unavailable results (results/endpoint_state_counts.csv). At the observation level, 454 strict-level observations (123 chemicals) and 6,115 Primary + Related observations (523 chemicals, 183 genes) had at least one evaluable endpoint. Activity was uncommon: 23% of strict-level observations (104 of 454) and 3.6% of Primary + Related observations (222 of 6,115) were active (results/step13_2x2.csv). The median observation rested on a single evaluable endpoint from a single assay family, so the family-balanced measure behaved as a simple active/not-active indicator.

## 3.4 CTD curated interaction coverage

Among the 523 chemicals, 250 have at least one curated human gene interaction in CTD. CTD records of the same relationship were rare at the observation level: 6 of 454 strict-level observations (1.3%) and 76 of 6,115 Primary + Related observations (1.2%). Some further observations had identifier-only correspondence (17 at the strict level, 88 Primary + Related; results/step13_identifier_only.csv). Figure 1 shows coverage by activity status. Among ToxCast-active strict-level observations, 6 of 104 (5.8%) had a compatible CTD record, 10 (9.6%) had only a record of another relationship type, and 88 (84.6%) had no CTD record for the chemical-gene pair. At the Primary + Related level the corresponding counts were 17 of 222 (7.7%), 14 (6.3%) and 191 (86.0%).

## 3.5 Association between ToxCast activity and CTD evidence

*Feasibility.* At the strict level only 3 chemicals and 3 genes showed both CTD outcomes, so no mixed model was estimated and the strict-level analysis is descriptive. The Primary + Related level had 47 chemicals and 15 genes with both outcomes.

*Descriptive agreement.* At the strict level, a CTD record was present for 6 of 104 active observations (5.8%; exact 95% CI 2.1%-12.1%) and for 0 of 350 not-active observations (exact 95% CI 0.0%-1.0%); risk difference 0.058 (95% bootstrap CI 0.000 to 0.127); kappa 0.086 (0.000 to 0.203); raw agreement 78.4% (62.1% to 92.0%). The within-chemical permutation test did not distinguish this from chance (p = 0.26, 3 informative chemicals; the chemical-x-relationship companion gives p = 0.21). At the Primary + Related level, 17 of 222 active observations (7.7%) had a compatible record, compared with 59 of 5,893 not-active observations (1.0%): risk difference 0.067 (0.033 to 0.115), kappa 0.097 (0.049 to 0.154). Restricting the permutation to within-chemical shuffling gave a permutation p = 0.14 (47 informative chemicals), falling to 0.074 when also stratified by relationship (52 informative strata), indicating that much of the marginal difference reflects differences between chemicals rather than between genes within a chemical (Figure 2).

*Relationship and sensitivity.* The difference was present for the activity relationship (risk difference 0.085; 0.030 to 0.132; n = 5,773) and absent for binding (-0.009; -0.057 to 0.084; n = 342). Broader activity definitions reduced it (lenient 0.023, 0.010 to 0.036, n = 6,867; unfiltered 0.027, 0.013 to 0.042, n = 7,213). The estimate was similar when restricted to chemicals with any curated gene record (S1: 0.066, 0.032 to 0.132, n = 3,151), to identifier-confirmed links (S2: 0.055, 0.024 to 0.094, n = 5,034), and using y_simple instead of y (0.064, 0.032 to 0.115, n = 6,115). Requiring at least two evaluable endpoints gave a larger but very imprecise estimate (0.114; -0.015 to 0.282; n = 545). Among assay families, only the ATG inducible-reporter family remained significant after Benjamini-Hochberg adjustment; *[VERIFY the exact family-level 2x2 counts and adjusted p from results/step13_family_tests.csv before citing a specific number here — not independently re-pulled in this pass]* this rests on a small number of CTD-positive observations within that one family.

*Exploratory models.* The within-chemical association between activity and CTD representation was not clearly different from no association (odds ratio per 0.10 increase in A: 1.10, 95% CI 0.97 to 1.23 in the mixed model; 1.04, 0.91 to 1.18 with clustered standard errors) and did not change meaningfully when literature volume was added (Model B: 1.10, 0.98 to 1.24 mixed; same clustered estimate). The between-chemical association was positive without literature volume (mixed 1.87, 1.48 to 2.37; clustered 1.32, 1.20 to 1.45) but weakened with it (Model B mixed 1.39, 1.12 to 1.74). Literature volume was strongly associated with CTD representation (Model D, binary active flag: odds ratio per SD 3.52, 2.44 to 5.08 in the mixed model; 2.02, 1.73 to 2.36 clustered), whereas the number of curated genes added little (Model C clustered: 0.90, 0.51 to 1.56). The two model types disagreed most on the binary active indicator (Model D mixed: active OR 3.64, 1.28 to 10.36; clustered: 1.08, 0.30 to 3.85); the mixed models' gene random-effect variance is very large relative to the chemical random effect across all four model specifications (a separation-like pattern — see Amendment L's motivation for the post-hoc extension), so these estimates are treated as unstable (Figure 3). All model results are exploratory.

---

# 4. Discussion

## 4.1 Principal findings

*[SKELETON — Vivek to write. Guiding questions, with the specific numbers from §3.5 to interpret:*
- *What does it mean that the strict-level association (risk difference 0.058, CI crossing zero territory, permutation p=0.26) could not be distinguished from chance, while the broader Primary+Related level showed a real but modest difference (0.067, 0.033-0.115)? Is this a sample-size story, a compatibility-definition story, or both?*
- *The within-chemical model (OR 1.10, CI 0.97-1.23) found essentially no evidence that a gene with higher relative activity within the same chemical is more likely to have a CTD record — but the between-chemical model found a real effect (OR 1.87) that weakened sharply once literature volume was added (1.39). State plainly what you think this means: does ToxCast activity track CTD representation mainly through "chemicals that get studied more get both more activity hits and more CTD records," rather than through gene-specific biological signal? This is the paper's central interpretive claim — it should be stated directly, not hedged into vagueness.*
- *Does this support, qualify, or undercut the original hypothesis in §1?]*

## 4.2 Interpretation of evidence gaps

*[SKELETON — Vivek to write. Specific numbers to anchor this:*
- *88 of 104 strict-level active observations (84.6%) and 191 of 222 Primary+Related active observations (86.0%) had NO CTD record at all for an active chemical-gene pair. What should a reader take from a ToxCast hit with zero curated literature footprint — evidence of a real, understudied effect, evidence of assay-specific noise, or genuinely indeterminate? Say what you think and why, citing the assay-coverage and publication-volume findings from §3.5 as the basis.*
- *The identifier-only observations (10 at strict level, 14 at Primary+Related) — CTD has a record for the pair, just not of the matching relationship type. Is that closer to "confirmed" or closer to "not confirmed"? State your reasoning.*
- *If Amendment L's evidence-gap priority table is finished in time, this is where its top candidates go — named chemical-gene pairs worth flagging for future curation, not just an aggregate percentage.]*

## 4.3 Limitations

*[SKELETON — Vivek to write, one paragraph per bullet. Specific, paper-grounded limitations (not generic boilerplate):*
- *Assay coverage: 58% of the 198 genes (115 of 198) are measured by only one ToxCast endpoint, so activity for most genes cannot be separated from assay-specific artifact — stated already as a pre-registered limitation in the decision log.*
- *Gene random-effect variance in the mixed models was very large relative to the chemical random effect across all four step 14 models — a separation-like pattern that makes several odds ratios (especially the binary-active Model D) unstable; say this plainly rather than reporting the number without caveat.*
- *Chemical identity: 97 of 523 chemicals (18.5%) entered the population via name-only CTD rescue rather than identifier match; S2 (identifier-confirmed only) gave a similar but not identical estimate (0.055 vs. 0.067) — note the direction and size of that difference.*
- *Literature/publication bias: literature volume is confounded with CTD representation almost by construction — a chemical with no PubMed-indexed research cannot have a curated CTD record regardless of its true biology. This is the paper's most important caveat on interpreting "no CTD record" as biologically meaningful.*
- *The regulatory-status flag for 23 Tier 1 chemicals was still an open decision as of this draft — confirm it's resolved and reflect the final population count here before submission.*
- *In vitro-to-literature translation generally: ToxCast measures in vitro bioactivity, not toxicity or human-relevant exposure; CTD curates published findings, which lag and under-represent food-use chemicals relative to pharmaceuticals.]*

## 4.4 Implications and future directions

*[SKELETON — Vivek to write. Starting points:*
- *What would it mean for FDA food-chemical oversight if experimental bioactivity and curated literature evidence are this disconnected — not "ToxCast is wrong" or "CTD is wrong," but what follows for how either source should be used alone?*
- *If Amendment L's two-part model is finished: does separating "never studied" from "studied but not confirmed" change the practical recommendation from what the single-outcome model alone would suggest?*
- *Concrete next step: the evidence-gap priority list (Amendment L, if completed) as a template other researchers or FDA reviewers could apply to flag specific understudied, bioactive chemical-gene pairs.]*

---

# 5. References

Bibliographic records are maintained in the accompanying `references.bib` file. The final formatted reference list will be inserted during manuscript preparation.

---

**Research interpretation statement:** This study evaluates agreement between experimental screening evidence and curated literature evidence. Neither a ToxCast hit nor the absence of a CTD interaction record independently establishes human toxicity or safety.