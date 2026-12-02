---
title: "A Missing Record Is Not Evidence of Absence"
subtitle: "An Attention-Adjusted Comparison of EPA ToxCast Activity and Curated Records for FDA-Listed Food-Use Chemicals"
---

Chloe Li and Vivek Mav

Green Level High School, Cary, North Carolina, USA

Mentor: Dr. Jayasundara

Code and derived data: https://github.com/chloeli8350/signal-vs-record (release v1.0; Zenodo DOI 10.5281/zenodo.24667058)

*Abstract*---Curated databases such as the Comparative Toxicogenomics Database (CTD) signal whether a chemical's effect on a gene is "known," yet for many chemicals on U.S. Food and Drug Administration (FDA) food-use inventories research is sparse, so a missing record may reflect missing literature rather than absence of effect. We compared U.S. Environmental Protection Agency (EPA) ToxCast screening with CTD chemical--gene--relationship observations and examined whether the association persisted after adjustment for research attention measured independently of CTD. Of 3,885 CAS-bearing FDA records, 523 chemicals were in both ToxCast and CTD (6,115 observations); agreement required a CTD record of the same relationship type. The plan was pre-specified; attention analyses were post hoc. Agreement was low (Cohen's κ 0.09--0.10, conventionally "slight"). At the strict level, 6 of 104 active observations had a compatible record versus 0 of 350 not-active (risk difference 0.058, 95% confidence interval [CI] 0.000--0.127; descriptive: the lower limit is fixed at zero because no not-active observation had a record, and the six records come from three chemicals). At the broader level, 17 of 222 versus 59 of 5,893 did (0.067, 0.033--0.115). Within chemicals, activity was unassociated with a record (odds ratio [OR] 1.10 per 0.10 activity, 0.97--1.23); between chemicals it was (OR 1.30--1.32 in clustered logistic and 1.84--1.90 in mixed models, which estimate different quantities, in the models of Table 4 without CTD-derived literature volume; persisting with independent attention). In chemical-held-out cross-validation, area under the receiver operating characteristic curve (AUC) was 0.710 for activity alone, 0.687 for attention alone, and 0.730 for both (gain 0.043, 0.009--0.077; 0.037, −0.003 to 0.078 after use-class adjustment; post hoc, exploratory). Of 222 active observations, 205 (92%) lacked a compatible record; 75% of these lacked an identifiable PubMed co-mention. A missing CTD record is not evidence of no effect: for most screening-active observations without a compatible record we found no title-or-abstract co-mention, which is compatible with missing literature, although some screening hits may be assay artifacts. The 191 active observations with no CTD record (88 strict) are candidates for follow-up.

*Keywords*---toxicology; ToxCast; Comparative Toxicogenomics Database; evidence coverage; research attention; food chemicals; curation; reproducibility

# 1 Introduction

## 1.1 Background and knowledge gap

Food-use chemicals listed by the U.S. Food and Drug Administration (FDA) are judged against two kinds of evidence that are rarely compared directly. The U.S. Environmental Protection Agency's (EPA) ToxCast program screens a large chemical library in high-throughput in vitro assays (Richard et al., 2016), with the data normalized and dose-response modeled in the tcpl pipeline (Filer et al., 2017). The Comparative Toxicogenomics Database (CTD) provides curated chemical--gene interaction records extracted from the published literature (Davis et al., 2025, 2026). ToxCast activity informs chemical prioritization and the development of new approach methods, and CTD records feed prioritization, predictive-model training, and judgments about whether a chemical's effect on a target is "known."

That last use motivates this study. Many food chemicals have had limited toxicological evaluation (Karmaus et al., 2016), and for these chemicals a missing database record can easily be read as reassurance. Research attention may be uneven: it can concentrate on a small number of well-known molecules and mechanisms and leave many chemically sensitive genes underexplored (Arowolo and Suvorov, 2024). If the absence of a curated record mostly tracks the absence of published research, it is a poor proxy for safety, and screening data may show where evidence is most needed. A rigorous comparison therefore needs to model research attention rather than only note it as a limitation.

Prior work has combined these resources for other purposes. Hu et al. (2015) related ToxCast chemicals to CTD disease annotations; Oki and Edwards (2016) mined ToxCast assay targets against CTD disease data; Kosnik et al. (2019) integrated Tox21/ToxCast screening data with CTD curated data, describing overlap and coverage for 3,237 shared chemicals and 285 genes; and Kosnik and Reif (2019) and Doktorova et al. (2020) built downstream risk and pathway-hypothesis applications on such integrations. Karmaus et al. (2016, 2017) identified and curated food-relevant chemicals in ToxCast. None of these studies asked, relationship by relationship, whether a ToxCast-active chemical--gene pair is more likely to carry a compatible curated CTD record (one describing the same kind of relationship, binding or activity), or how much of any agreement is explained by how much has been published about each chemical.

## 1.2 Innovation, concept, research question, and contributions

Earlier studies integrated ToxCast and CTD to describe overlap, coverage, or disease links (Hu et al., 2015; Kosnik et al., 2019). We ask a narrower question for FDA-listed food-use chemicals: is screening activity associated with a same-relationship curated record once research attention is considered? Our attention measures come from PubMed and are not derived from CTD, which avoids using the database to predict itself. We did not identify an earlier comparison of this kind (PubMed and web searches, 27 November 2026), though the search was limited. The findings are largely descriptive; the strict-level comparison, the within-chemical test, and the predictive gain are weak or exploratory.

The study rests on concordance with attention adjustment. If a chemical acts on a gene, two independent processes should register the effect: an in vitro assay for that gene should detect activity (an indirect and imperfect readout), and researchers studying the chemical should report the interaction, which CTD curators then record. Curation, however, cannot record what has not been published. Research attention (the volume of literature about a chemical, a gene, and the pair) is therefore a confounder that must be measured and adjusted for before disagreement between the two evidence types can be interpreted as biological rather than a coverage artifact. We operationalized this by comparing activity-stratified curation rates, decomposing associations into within-chemical and between-chemical components, and replacing CTD-derived attention measures with independent PubMed-based measures to avoid the circularity of using a database to predict itself.

Our research question was: to what extent is ToxCast bioactivity associated with the presence of a compatible curated CTD chemical--gene record for FDA-listed food-use chemicals, within and between chemicals, after accounting for research attention, and, among screening-active observations that lack a compatible record, how much of the gap is accompanied by identifiable missing literature?

**Hypothesis.** Chemical--gene pairs exhibiting stronger ToxCast bioactivity will have a higher probability of a compatible curated CTD interaction record, after accounting for differences in chemical and gene coverage. Because coverage affects curation whatever the true activity, the analysis adjusts for research attention measured independently of CTD. The study is hypothesis-generating: ToxCast activity is not interpreted as proof of human toxicity, and the absence of a CTD record is not interpreted as evidence of safety.

This study makes three contributions. (1) *Relationship-level compatibility:* a CTD record counts as agreeing with a ToxCast hit only if it describes the same kind of relationship (binding or activity) as the assay, as mapped by two reviewers, not merely the same chemical and gene. (2) *Attention adjustment:* we estimate within-chemical and between-chemical associations separately and re-estimate them with PubMed-based attention measures that are not derived from CTD; these analyses are exploratory or post hoc. (3) *A rerunnable gap list:* a scripted, checksum-logged workflow lists screening-active observations without a compatible CTD record and sorts them by whether a PubMed co-mention was found; it shows where evidence is thin, not which chemicals are hazardous.

# 2 Methods

Analyses are labelled pre-specified (recorded in the decision log before the corresponding results), exploratory, or post hoc (hierarchy in Section 2.4).

## 2.1 Study design and data sources

This computational observational study integrated public data from four main sources (Fig. 1), plus PubMed counts for the attention analysis (Section 2.6). Chemical lists came from three U.S. FDA inventories: Substances Added to Food (formerly Everything Added to Food in the United States, EAFUS; U.S. Food and Drug Administration, 2026), the Select Committee on GRAS Substances (SCOGS) inventory, and the Color Additives inventory (files obtained in November 2026). Chemical identifiers came from EPA DSSTox (Distributed Structure-Searchable Toxicity database) via the FDAFOODSUBS list export (21 November 2026; Grulke et al., 2019). Bioactivity came from EPA ToxCast invitroDB v4.3 multiple-concentration activity calls (MC5--6; U.S. Environmental Protection Agency, 2025). Curated human chemical--gene interactions came from a single dated CTD release (generation date 29 October 2026; Davis et al., 2025, 2026). We logged each raw file's name, date (source-reported or date added to the log), and SHA-256 checksum (repository files docs/data_versions.csv for the ToxCast, CTD and PubMed files, and docs/data_log_raw.txt for the FDA and DSSTox files). Assay identifiers (1,583 assay endpoint identifiers, aeids) were verified as consistent between the activity file and the annotation and target-mapping workbooks before integration.

![Fig. 1. Study workflow. (A) The chemical population narrows from 3,885 FDA records to the 523 chemicals analyzed. (B) For each chemical--gene pair, ToxCast activity (active or not) is compared with whether CTD holds a record of the same relationship type, binding or activity. (C) The comparison is followed by permutation, bootstrap, sensitivity and validation checks, and a post hoc analysis with independent literature counts.](media/fig1_workflow.png){width="5.8in"}

## 2.2 Chemical identity

We linked FDA records to DSSTox substances by exact CAS Registry Number (CAS) match. Only unique, check-digit-valid matches free of material flags were retained in the primary identity tier (Tier 1; 2,720 chemicals). Records with provisional support (Tier 2; 221) or that were named oils or complex materials, were unresolved, or lacked a unique DSSTox match (Tier 3) were excluded from the primary analysis and handled as sensitivity sets. Tier 1 substances were linked to CTD chemical identifiers (Medical Subject Headings [MeSH] identifiers) by exact CAS match. Unmatched chemicals were rescued by exact, case-normalized name or synonym match under rules fixed in advance (97 accepted of 133 candidates, 95 of them by name only and 2 confirmed by identifier; no fuzzy matching). An AI assistant screened candidate name links; humans verified all flagged rows and random samples of unflagged rows (Section 7).

Identity was checked in three ways. First, a dual-reviewer audit of 60 linked chemicals found 0 errors (exact 95% CI 0--6.0%). Second, one author checked 50 chemicals against the live EPA CompTox Chemicals Dashboard (48 matched, 2 unsure polymers); the sample was drawn before a clean-up of the identity list, so it is a supporting check rather than an accuracy estimate. Third, automated lookups covered 80 chemicals: the Dashboard CAS number agreed for all 80 (names were not judged), and PubChem confirmed 70, using a second matching rule that was added after a first run confirmed 67. All unconfirmed cases were polymers, resins, oils, or mixtures, and all 15 chemicals in the analysis population were confirmed. The analysis population (523 chemicals with an accepted CTD link, at least one eligible ToxCast result, and no identity exclusion) was fixed before any activity--CTD comparison.

## 2.3 ToxCast activity, compatible relationships, and measures

*Activity.* We classified endpoints before examining any CTD data. Category A endpoints were those measuring a specific, mapped human gene target (292 endpoints covering 198 genes, after a review of a 65-endpoint sample of flagged endpoints by two reviewers with adjudication; the reviewers' categorical calls agreed on 43 of 65 endpoints, Cohen's kappa [κ] = 0.49); broader or ambiguous endpoints were excluded. Each chemical--endpoint result was assigned active, inactive-evaluable, or inconclusive; missing results were never treated as inactive. The primary (strict) activity definition excluded actives near or above the chemical's cytotoxicity-burst region; it retained 342 of 2,126 Category A active results, because results with no informative cytotoxicity lower bound were classed inconclusive and counted only in the lenient definition. Lenient and unfiltered activity definitions were pre-specified sensitivity analyses.

*Compatible relationships (the outcome).* Each Category A assay was assigned to one of 19 assay classes. Two reviewers independently mapped each class to a CTD relationship category (binding or activity) as Primary (strictly compatible), Related, or excluded (agreement 18/19 classes, κ = 0.88); the one disagreement was adjudicated against endpoint documentation, and one reviewer's labels were made blind to the other's. A CTD record counted as the same relationship only if its type matched the assay class's relationship category. The strict compatibility level restricts analyses to Primary classes; the broader (Primary + Related) level also includes Related classes and was secondary and exploratory. The strict compatibility level and the strict activity definition are distinct; we name both explicitly wherever they appear.

*Unit and measures.* The unit of analysis was a chemical--gene--relationship observation; a pair denotes a distinct chemical--gene combination, so one pair can appear in more than one observation. The activity measure was the family-balanced active proportion A: the unweighted mean, over assay families, of the proportion of evaluable endpoints that were active. For 2×2 comparisons, an observation was classed as active when A > 0. The outcome was 1 if a curated human CTD record of the same relationship type existed for the pair and 0 otherwise; a 0 therefore means that no compatible record was identified, not that no effect exists. Records with the right chemical and gene but a different relationship type were classed as identifier-only and reported separately.

## 2.4 Pre-specification and statistical analysis

We recorded the analysis plan and every later change, with dates, in a public decision log. The analysis hierarchy follows the dated amendments: (1) the strict-level descriptive comparison was the primary analysis; (2) the broader Primary + Related comparison was secondary; (3) mixed models were exploratory; and (4) attention and use-class analyses were post hoc. A pre-specified, association-blind feasibility rule stated that if there was too little outcome variation for a model, the strict-level analysis would be descriptive (outcome in Section 3.2). The primary comparison, the permutation null, and the sensitivity analyses listed as pre-specified in Section 2.5 were recorded in the dated, version-controlled decision log before the corresponding results were generated (several freeze tags were applied together afterwards); later additions are labelled post hoc. Further exploratory analyses that gave no clear effect are not reported here but are in the repository: hurdle models of whether a chemical was studied, four additional exploratory analyses (29 tests, none significant), and a power simulation.

*Descriptive analysis.* All not-active observations served as the concurrent comparison group for active observations. We reported 2×2 tables of activity (A > 0) against curation, risk differences with chemical-clustered bootstrap 95% confidence intervals (CI), and Cohen's κ.

*Permutation null.* A restricted permutation null shuffled CTD labels across observations within each chemical (10,000 permutations; a companion test also stratified by relationship type). This removes gene-level agreement while preserving chemical-level structure and so serves as the randomization control for the gene-level hypothesis. We report permutation p values for the main comparisons and did not use Fisher exact p values for them, because observations within a chemical are not independent; Fisher exact tests, which treat observations as independent, were used only for the descriptive family-level comparisons (Section 2.5).

*Bootstrap.* A chemical-clustered bootstrap (2,000 resamples, fixed seed) provided the confidence intervals for risk differences and kappa. Proportions used exact intervals, odds-ratio intervals were Wald intervals from the models, and AUC intervals used 1,000 chemical-cluster resamples (Section 2.6).

*Exploratory models.* At the Primary + Related level, we fitted logistic models with chemical and gene random intercepts using the glmer function of the lme4 package (Bates et al., 2015) in R (R Core Team, 2024; version 4.3.3 for the attention and cross-validation models and the statistician's re-run, and R 4.4 for the Table 3 models, patch version not recorded), and each model also as a logistic regression with chemical-clustered standard errors. Activity was decomposed into within-chemical (observation A minus chemical mean A) and between-chemical (chemical mean A) components, with log endpoint count and relationship type as covariates. Extended models added CTD-derived literature volume and curated-gene counts. Odds ratios (OR) are per 0.10 increase in A.

## 2.5 Sensitivity analyses, replication, and validation

As an observational computational study, this work has no bench controls; the roles of controls and repeated trials were played by the internal comparisons, resampling, and checks described here and in Section 2.4.

*Sensitivity analyses.* We repeated the primary comparison under perturbed definitions. Pre-specified: three activity definitions (strict, lenient, unfiltered); chemicals with any curated record (S1); identifier-confirmed links only (S2); at least 2 evaluable endpoints; and exclusion of compound CTD interactions. Added post hoc, after the main results had been seen: exclusion of FDA-regulatory-flagged chemicals, inclusion of the Tier 2 sensitivity set, repeated cross-validation fold assignments, and a bootstrap that refitted the cross-validation inside each resample (Section 2.6).

*Family-level comparison.* We compared curation rates between active and not-active observations within each assay family (Fisher exact test), with Benjamini--Hochberg (BH) adjustment for multiple testing.

*Validation checks (post hoc).* We ran 11 internal computational checks, and separately rebuilt all endpoint states and observations from the raw files with zero mismatches (133,662 Tier 1 endpoint-state rows; 12,151 observation rows, of which 6,115 were analyzable at the broader level). A graduate statistician independently re-ran the mixed-model and cross-validation code on a different R installation and reproduced the reported estimates, including both AUC gains. This confirms that the computations reproduce, not that the model choices are adequate.

*Blinding and independence.* One reviewer's assay-class compatibility labels were made blind to the other's; endpoint reviews were independent; and CTD data were not examined before endpoint classification and identity tiering were frozen.

## 2.6 Independent attention measures and predictive analysis (post hoc)

CTD-derived literature volume is partly circular (a chemical with no record scores zero). We therefore added a post hoc analysis that was time-stamped in the decision log before any counts were retrieved. Attention was measured independently of CTD from PubMed: chemical-name counts (title and abstract), gene-linked counts (PubMed records linked to each NCBI Gene record, from the gene2pubmed file; Maglott et al., 2011, describe the database), and pair-level co-mention counts, retrieved on 27 November 2026 using the National Center for Biotechnology Information (NCBI) Entrez Programming Utilities (E-utilities; National Center for Biotechnology Information, 2010). Attention terms entered models as standardized log(1 + count).

We compared discrimination using grouped 10-fold cross-validation with folds assigned by chemical (generalization to new chemicals within the 183-gene panel, not to unseen genes), repeated across fold assignments; key quantities were also re-estimated with the cross-validation refitted inside each bootstrap resample. Chemical-cluster bootstrap intervals (1,000 resamples, without refitting) were used, and the key quantity was the gain in the area under the receiver operating characteristic curve (AUC) from adding activity to attention.

A further time-stamped post hoc analysis added a three-level use class derived from FDA technical-effect text. A rule written after the unadjusted AUC gain was known but before the use-class models were run (tag amendmentQ_prereg_v1) required, for robustness, that the mixed-model between-chemical OR exclude 1 and that the AUC-gain interval exclude 0. Finally, we searched PubMed titles and abstracts directly for each active-but-uncurated observation, to split the evidence gap into "no identifiable co-mention" and "co-mentioned but not curated as this relationship."

# 3 Results

## 3.1 Study population

Of 3,885 CAS-bearing records across the three FDA inventories (3,495 unique CAS numbers), 2,720 chemicals formed the Tier 1 identity set; 786 of these had at least one eligible Category A ToxCast result and 705 had an accepted CTD link (523 had both). The analysis population comprised 523 chemicals, 13.5% of the 3,885 CAS-bearing records (15.0% of the 3,495 unique CAS numbers), limited by design to chemicals represented in both datasets. Of these, 250 (47.8%) had at least one curated human gene interaction in CTD (Table 1; Fig. 1A). These chemicals are better characterized than the inventory as a whole, so findings should not be generalized to the full FDA food-use inventory (Section 5).

**Table 1. Chemical identity and data-representation funnel from FDA source records to the analysis population.**

| Stage | In | Retained | Excluded |
|---|---|---|---|
| FDA source records carrying a CAS number | 3,885 | 3,885 | 0 |
| Collapse to unique CAS numbers | 3,885 | 3,495 | 390 |
| Match to a single DSSTox record (exact CAS) | 3,495 | 3,441 | 54 |
| Exclude unresolved / source-qualifier identities | 3,441 | 3,373 | 68 |
| Exclude complex materials (UVCBs: oils, extracts, gums, polymers, proteins) | 3,373 | 2,941 | 432 |
| Split into identity tiers (Tier 1 primary; Tier 2 kept for sensitivity analysis) | 2,941 | 2,720 | 221 to Tier 2 |
| FDA regulatory-status flag (23 flagged chemicals kept in primary analysis) | 2,720 | 2,720 | 0 |
| Tier 1 chemicals with ToxCast invitroDB v4.3 hit-call data (MC5--6) | 2,720 | 831 | 1,889 |
| Tier 1 chemicals with ≥1 eligible gene-specific (Category A) endpoint | 831 | 786 | 45 |
| Analysis population: eligible ToxCast result + accepted CTD link + no identity exclusion | 786 | 523 | 263 |

*The final analysis population (523 chemicals) is the set represented in both ToxCast and CTD after all identity safeguards; Tier 2 chemicals were analyzed separately as a sensitivity set. UVCB = substances of unknown or variable composition, complex reaction products, or biological materials.*

## 3.2 Agreement between screening activity and curated records

The pre-specified feasibility rule was triggered at the strict compatibility level: only 6 observations were CTD-positive, and only 3 chemicals and 3 genes exhibited both outcome values. No model was therefore estimated, and the strict level is descriptive by design. A compatible CTD record existed for 6 of 104 active observations (5.8%; exact 95% CI 2.1--12.1%) and for 0 of 350 not-active observations (exact 95% CI 0--1.0%); the risk difference was 0.058 (bootstrap 95% CI 0.000--0.127) and κ = 0.09 (Table 2; Fig. 2). The within-chemical permutation test could not distinguish this from chance (p = 0.26; 3 informative chemicals), a result that reflects sample size as much as biology.

At the Primary + Related level (6,115 observations, 523 chemicals, 183 genes), a compatible record existed for 17 of 222 active observations (7.7%) versus 59 of 5,893 not-active observations (1.0%); the risk difference was 0.067 (0.033--0.115) and κ = 0.10 (Table 2). The within-chemical permutation p was 0.14 (0.074 when also stratified by relationship type), which suggests that much of the marginal difference reflects differences between chemicals rather than between genes within a chemical.

The difference was present for activity-type relationships (0.085, 0.030--0.132) but absent for binding (−0.009, −0.057 to 0.084), and, at the Primary + Related level, stayed positive in every sensitivity analysis except binding-only (−0.009). It shrank to 0.023--0.027 under the lenient and unfiltered activity definitions, and its interval included zero when restricted to observations with at least two evaluable endpoints (n = 545) and for binding relationships (Fig. 3). Among assay families, only the Attagene inducible-reporter family remained significant after BH adjustment (17.4% vs 1.0%; BH-adjusted p = 0.0016); this result rests on small counts within one family.

**Table 2. Agreement between ToxCast activity and a compatible CTD record, by compatibility level and activity definition. Cells show observations with a compatible CTD record over all observations in the group; CI = chemical-clustered bootstrap confidence interval; κ = Cohen's kappa (agreement beyond chance: 0 = none, 1 = perfect).**

| Level | Activity definition | Obs. | CTD record, active | CTD record, not active | Risk difference (95% CI) | Cohen's κ |
|---|---|---|---|---|---|---|
| Strict | strict | 454 | 6 / 104 | 0 / 350 | 0.058 (0.000--0.127) | 0.09 |
| Strict | lenient | 533 | 7 / 183 | 0 / 350 | 0.038 (0.007--0.068) | 0.05 |
| Strict | unfiltered | 605 | 9 / 255 | 0 / 350 | 0.035 (0.004--0.071) | 0.04 |
| Primary + Related | strict | 6,115 | 17 / 222 | 59 / 5,893 | 0.067 (0.033--0.115) | 0.10 |
| Primary + Related | lenient | 6,867 | 33 / 1,001 | 59 / 5,866 | 0.023 (0.010--0.036) | 0.04 |
| Primary + Related | unfiltered | 7,213 | 50 / 1,360 | 58 / 5,853 | 0.027 (0.013--0.042) | 0.04 |

*The strict row is the primary, pre-specified analysis and is descriptive by the pre-specified feasibility rule; broader rows are secondary/exploratory.*

![Fig. 2. Most ToxCast-active chemical--gene observations have no compatible CTD record. Share of observations with a CTD record for the same relationship (blue), a CTD record for the pair but a different relationship only (orange), or no CTD record for the pair (grey), for active and not-active observations at the strict level (n = 104 and 350) and the Primary + Related level (n = 222 and 5,893).](input/media/media/image2.png){width="5.8in"}

![Fig. 3. Risk difference (active minus not-active) in having a compatible CTD record, with sensitivity analyses. Points are risk differences with 95% chemical-clustered bootstrap confidence intervals at the strict level (top, descriptive) and the Primary + Related level (bottom, exploratory), under variations in relationship type, chemical subset, identity confirmation, and cytotoxicity filtering.](input/media/media/image3.png){width="5.2in"}

## 3.3 Between-chemical and within-chemical associations

Decomposition indicated that the broader-level association was carried by between-chemical variation (Table 3; Fig. 4). Within a chemical, a gene with higher relative activity was not more likely to have a CTD record (OR 1.10 per 0.10 increase in A, 95% CI 0.97--1.23, mixed model; 1.04, 0.91--1.18, clustered logistic). Between chemicals, mean activity was positively associated with a record (OR 1.87, 1.48--2.37, mixed; 1.32, 1.20--1.45, clustered). CTD-derived literature volume was strongly associated with curation (OR 3.52 per standard deviation [SD] in the binary-active model) and partly absorbed the between-chemical activity association (OR 1.39 with volume vs 1.87 without in the mixed model; 0.96 vs 1.32 in the clustered model), but this measure is circular by construction. Model estimates showed separation-like instability (very large gene random-effect variance; for example, in the binary-active model the OR was 3.64 in the mixed model vs 1.08 in the clustered model), so all model results are exploratory and the directions of effects are more trustworthy than their magnitudes.

**Table 3. Exploratory models of CTD representation at the Primary + Related level (odds ratios of a compatible CTD record). Model A: activity only; B adds CTD literature volume; C adds literature volume and curated gene count; D uses binary activity. OR = odds ratio; CI = confidence interval; SD = standard deviation. Estimates are unstable; see Section 5.**

| Model | Term | Mixed model OR (95% CI) | Clustered logistic OR (95% CI) |
|---|---|---|---|
| A: activity only | Within-chemical activity (per 0.10) | 1.10 (0.97--1.23) | 1.04 (0.91--1.18) |
| A: activity only | Between-chemical activity (per 0.10) | 1.87 (1.48--2.37) | 1.32 (1.20--1.45) |
| B: + literature volume | Within-chemical activity (per 0.10) | 1.10 (0.98--1.24) | 1.05 (0.91--1.22) |
| B: + literature volume | Between-chemical activity (per 0.10) | 1.39 (1.12--1.74) | 0.96 (0.82--1.11) |
| B: + literature volume | Literature volume (per SD) | 3.19 (2.21--4.60) | 2.15 (1.75--2.64) |
| C: + volume and gene count | Within-chemical activity (per 0.10) | 1.10 (0.98--1.24) | 1.06 (0.91--1.22) |
| C: + volume and gene count | Between-chemical activity (per 0.10) | 1.39 (1.11--1.73) | 0.95 (0.79--1.14) |
| C: + volume and gene count | Literature volume (per SD) | 3.78 (1.81--7.90) | 2.38 (1.26--4.47) |
| C: + volume and gene count | Curated gene count (per SD) | 0.82 (0.39--1.71) | 0.90 (0.51--1.56) |
| D: binary activity + volume | ToxCast-active (binary) | 3.64 (1.28--10.36) | 1.08 (0.30--3.85) |
| D: binary activity + volume | Literature volume (per SD) | 3.52 (2.44--5.08) | 2.02 (1.73--2.36) |

*Source: results/step14_models.csv in the archived repository (release v1.0). Model D's literature-volume OR (3.52) is the value quoted in the text.*

![Fig. 4. Exploratory models of CTD representation. Odds ratios (95% CI, log scale) from mixed models (blue) and logistic models with chemical-clustered standard errors (orange). Within-chemical activity shows no clear association; the between-chemical association weakens once literature volume is included; literature volume has the strongest association. Model D uses binary activity; its estimates are unstable.](input/media/media/image4.png){width="5.6in"}

## 3.4 Independent attention and predictive contribution

We replaced the circular CTD-derived measure with independent PubMed attention measures (6,115 observations, 6,069 distinct pairs, with complete data; Table 4). Three results emerged. First, attention was strongly associated with curation: record rates rose from 1.0% with no gene-linked paper mentioning the chemical to 7.2% with 1--4 such papers and 14.3% with ≥5 (Fig. 5A). Second, the between-chemical activity association persisted essentially unchanged with attention in the model (OR 1.84--1.90 vs 1.87 without), unlike with the circular measure, and the within-chemical OR stayed near 1 throughout (1.08, 0.96--1.21; Table 4). Third, in chemical-held-out cross-validation, activity plus attention reached an AUC of 0.730 versus 0.687 for attention alone (gain 0.043, 0.009--0.077; activity alone 0.710; Fig. 5B). After adjustment for use class, the gain was similar in size (0.037) but its interval included zero (−0.003 to 0.078). By the pre-stated robustness rule, this chemical-level predictive contribution is therefore suggestive and exploratory, not firm. A bootstrap that accounted for refitting gave a wider interval (0.007--0.135) that still excluded zero, and across 100 fold assignments the gain ranged from 0.024 to 0.061 (mean 0.041) and was positive in all of them (the interval was not recomputed for each fold assignment).

**Table 4. Models with attention measured independently of CTD (Primary + Related level; post hoc). Attention terms are log(1 + PubMed count), standardized: chemical (papers mentioning the chemical name), gene (papers linked to the gene), and pair (papers in both). OR = odds ratio; CI = confidence interval.**

| Model | Term | Mixed model OR (95% CI) | Clustered logistic OR (95% CI) |
|---|---|---|---|
| M0: activity only | Within-chemical activity (per 0.10) | 1.10 (0.97--1.23) | 1.04 (0.91--1.18) |
| M0: activity only | Between-chemical activity (per 0.10) | 1.87 (1.48--2.37) | 1.32 (1.20--1.45) |
| M1: + chemical attention | Between-chemical activity (per 0.10) | 1.90 (1.48--2.45) | 1.30 (1.15--1.46) |
| M1: + chemical attention | Chemical attention (per SD) | 1.62 (1.09--2.40) | 1.08 (0.74--1.57) |
| M3: + gene and pair attention | Within-chemical activity (per 0.10) | 1.08 (0.96--1.21) | 1.03 (0.91--1.17) |
| M3: + gene and pair attention | Between-chemical activity (per 0.10) | 1.84 (1.42--2.38) | 1.32 (1.17--1.48) |
| M3: + gene and pair attention | Gene attention (per SD) | 1.19 (0.35--4.03) | 1.87 (1.33--2.65) |
| M3: + gene and pair attention | Pair attention (per SD) | 1.34 (1.11--1.61) | 1.25 (1.13--1.37) |

*Unlike the CTD-derived volume measure (Table 3), independent attention did not shrink the between-chemical activity association. This is consistent with the association not being purely a literature-availability artifact, although attention was measured with error (Section 5).*

![Fig. 5. Independent literature attention and CTD records. (A) Share of Primary + Related observations with a compatible CTD record by the number of PubMed papers that are about the gene and mention the chemical (none, 1--4, ≥5). (B) Cross-validated AUC (folds assigned by chemical; 95% chemical-cluster bootstrap intervals) for predicting a CTD record from activity alone, independent attention alone, and both; adding activity to attention raised AUC by 0.043 (0.009--0.077).](input/media/media/image5.png){width="5.8in"}

## 3.5 The evidence-coverage gap and curation candidates

The central descriptive finding is the evidence-coverage gap among active observations. Of 222 ToxCast-active Primary + Related observations (220 distinct chemical--gene pairs), 17 (7.7%) had a compatible CTD record, 14 (6.3%) had a record of only another relationship type, and 191 (86.0%) had no CTD record for the pair at all; 205 (92.3%) therefore lacked a compatible record (Fig. 6A). The 104 strict-level active observations are a subset of these 222. Of the 205, a direct PubMed title-and-abstract search found no chemical--gene co-mention for 154 (75%), 1--4 co-mentioning papers for 33 (16%), and ≥5 for 18 (9%) (Fig. 6B). Because name-and-symbol searches miss synonyms, alternative gene names, and other terminology, the 75% may over- or under-estimate the share with truly no literature (synonyms and full text are missed; generic names and symbols can create spurious co-mentions). Conversely, about a quarter of the 205 were co-mentioned in the literature yet not curated as that relationship (11 of these 51 already had a CTD record of another relationship type), which is directly actionable for curators.

We provide a ranked candidate list of the 191 active observations (189 distinct chemical--gene pairs) with no CTD record of any kind, of which 88 are at the strict level; the 88 are a subset of the 191. By the Table 6 count, the chemicals with the most active genes lacking a compatible record were curcumin (64), octyl gallate (18), and sodium lauryl sulfate (11) (Tables 5 and 6). The list shows where evidence is thinnest; it is not a ranking of hazard.

![Fig. 6. The evidence-coverage gap for ToxCast-active chemical--gene observations among FDA-listed food-use chemicals. (A) Disposition of all 222 active Primary + Related observations: compatible CTD record, record of another relationship type only, or no CTD record for the pair. (B) PubMed title-and-abstract co-mention status of the 205 active observations with no compatible CTD record (14 with a record of another relationship type plus 191 with no record at all).](media/fig6_evidence_gap.png){width="5.8in"}

**Table 5. Highest-ranked evidence-gap observations at the strict level: ToxCast-active chemical--gene observations with no CTD record of any kind, ranked by activity, number of endpoints, and (for ties) little CTD literature. "PubMed papers mentioning both" counts titles and abstracts containing both the chemical name and the gene symbol (0 = none found).**

| Rank | Chemical | Gene | Relationship | Activity A | Endpoints | PubMed papers mentioning both |
|---|---|---|---|---|---|---|
| 1 | Curcumin | CYP2C19 | activity | 1.0 | 2 | 8 |
| 2 | D&C Orange No. 4 | TTR | binding | 1.0 | 1 | 0 |
| 3 | Nonanoyl 4-hydroxy-3-methoxybenzylamide | CYP2C19 | activity | 1.0 | 1 | 0 |
| 4 | Nonanoyl 4-hydroxy-3-methoxybenzylamide | CYP2C9 | activity | 1.0 | 1 | 0 |
| 5 | Nonanoyl 4-hydroxy-3-methoxybenzylamide | CYP2D6 | activity | 1.0 | 1 | 0 |
| 6 | Isopropenyl acetate | MMP9 | activity | 1.0 | 1 | 0 |
| 7 | 3,7-dimethyl-1-octanol | MMP9 | activity | 1.0 | 1 | 0 |
| 8 | Benzenethiol | SERPINA7 | binding | 1.0 | 1 | 0 |
| 9 | Furfural | PTPN13 | activity | 1.0 | 1 | 0 |
| 10 | Octyl gallate | CYP1A2 | activity | 1.0 | 1 | 0 |

*The full ranked list (all 88 strict-level observations) is in the repository (release v1.0).*

**Table 6. Chemicals with the most ToxCast-active genes that have no compatible CTD record (unlike Table 5, the counts include observations with a CTD record of only another relationship type). Counts are gene targets within the 183-gene analysis panel; "no PubMed paper mentioning both" uses the direct title-and-abstract search.**

| Chemical | Active genes with no CTD record | Of these, no PubMed paper mentioning both | FDA use class | FDA status flag |
|---|---|---|---|---|
| Curcumin | 64 | 31 | unknown | none |
| Octyl gallate | 18 | 18 | other known use | none |
| Sodium lauryl sulfate | 11 | 11 | other known use | none |
| Nordihydroguaiaretic acid | 7 | 5 | other known use | prohibited with exceptions |
| Heptylparaben | 6 | 6 | other known use | none |
| Ethoxyquin | 6 | 6 | other known use | none |
| Farnesol | 6 | 4 | flavoring | none |
| Butyl p-hydroxybenzoate | 5 | 5 | flavoring | none |
| 4-methyl-7-diethylaminocoumarin | 5 | 5 | unknown | none |
| Ext. D&C Blue No. 1 | 4 | 4 | unknown | none |

*This is a list of where evidence is thinnest, not a ranking of hazard: broadly active chemicals such as curcumin may partly reflect assay interference, and activity is in vitro screening activity.*

# 4 Discussion

## 4.1 Principal findings

We found three principal results. First, there is a coverage gap. For FDA-listed food chemicals represented in both datasets, high-throughput screening activity and curated literature evidence overlapped weakly: 92% of screening-active observations (205 of 222) had no compatible CTD record, and three-quarters of those 205 showed no identifiable chemical--gene co-mention in PubMed titles and abstracts (an upper bound, given the search limitations). A missing CTD record therefore is not evidence of no effect: most screening-active observations without a record had no co-mention that could have been curated, which is compatible with missing literature. Some screening hits may instead be assay artifacts, and we had no co-mention baseline for not-active observations. This is an observational statement about evidence, not about biology, but it bears on how curated databases are used in prioritization. The remaining quarter, co-mentioned but not curated as that relationship, represents a secondary curation gap.

Second, the association was detected between chemicals but not within chemicals. Chemicals with more overall ToxCast activity tended to have more curated evidence, and this association survived adjustment for independent literature attention; within a chemical, however, the specific genes showing activity were no more likely to be curated. The within-chemical null is the least certain estimate in the study, and the design (58% of genes were measured by a single endpoint) limits what could be detected; it should not be read as proof that no gene-level relationship exists.

Third, attention was strongly associated with curation, but the activity association persisted after adjusting for it. A higher count of gene-linked papers mentioning the chemical was associated with an about 15-fold higher record rate (1.0% vs 14.3%), making attention a strong correlate of which observations were curated. The between-chemical activity association nevertheless persisted with independent attention measures, and activity added a small, suggestive cross-validated contribution beyond attention that was exploratory and model-dependent, and that did not meet the pre-stated use-class robustness rule (gain 0.037 after adjustment vs 0.043 before). Overall screening activity may therefore flag chemicals worth a closer look, but this study could not detect whether it indicates which target to study.

Against the research question, the data thus give a graded answer. At the gene level, within chemicals, we found no detectable association (strict-level interval reaching zero with only three informative chemicals; within-chemical OR 1.10, 95% CI 0.97--1.23). At the chemical level, we found a modest association in observational data (between-chemical OR 1.30--1.32 in clustered and 1.84--1.90 in mixed models in Table 4, without CTD-derived literature volume; 1.84--1.90 in mixed models under independent attention adjustment, but 0.95--0.96 in clustered models once CTD-derived volume is added, so residual confounding cannot be excluded). The hypothesis as stated was therefore not confirmed at the gene level and was supported only exploratorily at the chemical level. On the title-and-abstract measure, the gap is compatible with literature availability more than curation, with a substantial secondary curation gap. Several limitations qualify these findings (Section 5).

## 4.2 Implications and future directions

Curated databases are widely used to prioritize chemicals and to judge whether an effect is known. Our results indicate that the absence of a curated record should not be interpreted as evidence of no effect or of safety: for most active observations without a compatible record, we found no title-or-abstract co-mention that could be curated. The ranked candidate list (191 observations, 88 at the strict level) offers a concrete, reusable work queue for follow-up. Curators could treat "no identifiable literature co-mention" and "literature co-mention without a matching curated record" as separate triage categories: the first calls for primary research, the second for curation. The comparison can be rerun as new ToxCast and CTD releases appear (the pipeline is scripted, and its Python dependencies are pinned). Adding assays per gene would strengthen the gene-level test, and the co-mentioned-but-uncurated quarter of the gap list offers a near-term, tractable target. Future work could also apply the same attention-adjusted concordance framework to other curated resources (for example, drug-target databases) and to disease annotations.

# 5 Limitations

1. **Assay coverage and classification.** Endpoint-level reviewer agreement was moderate (κ = 0.49). Because 115 of 198 genes are measured by a single endpoint, gene-level activity cannot be separated from assay-specific artifact for most genes, and the gene-level null is correspondingly weak evidence.
2. **Model stability.** Exploratory mixed models showed separation-like behavior (large gene random-effect variance), and some estimates diverged between model classes. All inferential results beyond the strict-level description are exploratory or post hoc, and the within-chemical OR (about 1.1, interval including 1) is the least certain estimate.
3. **Attention measurement.** PubMed name queries miss synonyms and match generic terms, so attention was measured with error. The resulting residual confounding could make activity look more informative than it is. CTD curates from the same literature, so an association between attention and a record is expected, and only the activity increment is informative.
4. **AUC uncertainty.** The main intervals come from bootstrapping pooled out-of-fold predictions without refitting variation. The gain varied between 0.024 and 0.061 across 100 fold assignments, the headline gain was chosen after earlier results had been seen, and the outcome is rare (about 1%). The 0.043 gain should be treated as suggestive.
5. **Population selection.** The 523 analyzed chemicals (13.5% of CAS-bearing FDA records) are the better-characterized subset present in both datasets, and results should not be generalized to the full food-use inventory.
6. **Confounding.** The chemical-level association may reflect unmeasured properties (promiscuity, chemical class, exposure, or toxicity that attracts both screening and research). A crude use-class adjustment left it essentially unchanged but is not a strong test.
7. **Scope.** ToxCast measures in vitro bioactivity, not human toxicity or exposure, and the PubMed co-mention search is limited to titles, abstracts, chemical names, and gene symbols.
8. **Multiplicity.** Many exploratory analyses were run, and the number of tests reported here undercounts them; only the strict-level descriptive analysis was pre-specified as primary.
9. **Evidence-gap measure.** The co-mention search has no baseline for not-active observations, covers titles and abstracts only, and misses synonyms, aliases, and full-text evidence; the 75% is an upper bound on the share of observations with no literature. Two different co-mention measures are used (gene-linked papers in Section 3.4; the direct search in Section 3.5). Several chemicals contribute many active observations (curcumin accounts for 64 genes in Table 6), so observations are not independent.
10. **Reliability of reviews.** Both assay reviewers are authors, one of whom adjudicated the disagreements; the 50-chemical identity check was single-reviewer; and the Dashboard and PubChem checks compare identifiers by script rather than by expert judgment.
11. **Power and unperformed checks.** With 76 compatible-record observations at the broader level and 6 at the strict level, the design could reliably detect only large differences, so the within-chemical null is not evidence of no effect. A restricted-assay-universe sensitivity analysis and an independent statistical review of the model specification and the AUC intervals have not been done.
12. **ToxCast activity and CTD scope.** ToxCast hits can reflect assay interference (broadly active chemicals such as curcumin), and the cytotoxicity filter strongly affects the effect size (risk difference 0.067 vs 0.023--0.027). CTD curates a subset of the literature, with a time lag, and its binding and activity categories are a coarse mapping of ToxCast assay classes.

# 6 Conclusion

For FDA-listed food-use chemicals represented in both datasets, screening evidence and curated literature evidence overlapped only weakly. The overlap that did exist was associated with chemical-level screening activity and with literature availability, and no gene-specific agreement was detected. Because three-quarters of the active observations without a compatible record lacked even an identifiable chemical--gene co-mention, a missing curated record is more plausibly missing evidence than evidence of absence. We provide a relationship-matched comparison, an attention-adjusted analysis, and a rerunnable workflow and ranked list of screening-active observations for curation and follow-up. These results indicate where to look next; they are not evidence of harm.

# 7 Use of AI Assistance and Human Verification

The authors designed the study, conducted all manual reviews and adjudications, and finalized the manuscript. An AI assistant (Claude, Anthropic) drafted and ran analysis scripts, screened candidate identity links, drafted initial text, and helped edit and format the manuscript. All AI-assisted steps are logged in the repository's decision log (summary in docs/AI_USAGE.md), and the authors take full responsibility for the final content.

Human verification comprised: dual independent reviews of all 65 sampled endpoints and all 19 assay-class labels (one blinded, with adjudication); an independent dual review of a 60-chemical identity audit; human verification of every AI-flagged identity row plus random samples of unflagged rows; and an independent re-run of model and cross-validation code by a graduate statistician.

# 8 Data and Code Availability

Raw data are public (U.S. FDA; U.S. EPA ToxCast/DSSTox; CTD) and are not redistributed; every file's version and SHA-256 checksum are recorded (repository docs/data_versions.csv for ToxCast, CTD, and PubMed files; docs/data_log_raw.txt for FDA and DSSTox files). Analysis code (Python and R), derived tables, the dated decision log, and rebuild instructions are public at https://github.com/chloeli8350/signal-vs-record; results correspond to release v1.0 (Zenodo DOI 10.5281/zenodo.24667058). Python dependencies are pinned in requirements.txt; R package versions are recorded in the decision log but are not pinned in renv.lock. Every estimate traces to saved results in the repository, except the 100-fold-assignment and refit-bootstrap AUC checks, which are printed by scripts/35_auc_replication_check.py and recorded in the decision log. Rebuilding the observation table (step 12b) requires re-deriving the CTD interaction table from the raw CTD file, which is not distributed. Figs. 1 and 6 can be regenerated with paper/ncisc_revision/make_fig1.py and make_fig6.py.

# 9 Author Contributions

C.L. led the study's execution: she acquired the ToxCast and CTD data, directed and ran the analysis pipeline, performed assay and identity reviews, and contributed to the interpretation of results. V.M. contributed to study development, performed assay review and adjudicated reviewer disagreements, and contributed to interpretation and to drafting and revising the manuscript. Both authors designed the study, reviewed the findings, and approved the final manuscript. An AI assistant (Claude, Anthropic) drafted and ran the analysis scripts, screened candidate identity links, and drafted initial text under the authors' direction (Section 7). Dr. Jayasundara provided mentorship, and a graduate student in statistics independently re-ran the model code (Section 2.5).

# 10 Acknowledgments

We thank Dr. Jayasundara for mentorship and a graduate student in statistics at the University of North Carolina at Chapel Hill for independently re-running the model and cross-validation code. We used only publicly available data from the U.S. FDA, U.S. EPA (ToxCast and DSSTox), NCBI, and the Comparative Toxicogenomics Database.

# 11 Research Interpretation Statement

This study evaluates agreement between experimental screening evidence and curated literature evidence. Neither a ToxCast hit nor the absence of a CTD interaction record independently establishes human toxicity or safety.

# References {-}

Arowolo, O., and A. Suvorov. 2024. "Underexplored Molecular Mechanisms of Toxicity." *Journal of Xenobiotics* 14 (3): 939--949. https://doi.org/10.3390/jox14030052.

Bates, D., M. Mächler, B. Bolker, and S. Walker. 2015. "Fitting Linear Mixed-Effects Models Using lme4." *Journal of Statistical Software* 67 (1): 1--48. https://doi.org/10.18637/jss.v067.i01.

Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, M. Strong, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. J. Mattingly. 2025. "Comparative Toxicogenomics Database's 20th Anniversary: Update 2025." *Nucleic Acids Research* 53 (D1): D1328--D1334. https://doi.org/10.1093/nar/gkae883.

Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. J. Mattingly. 2026. "Comparative Toxicogenomics Database: Update 2027." *Nucleic Acids Research*. Advance online publication, 23 October 2026. https://doi.org/10.1093/nar/gkag1041.

Doktorova, T. Y., N. O. Oki, T. Mohorič, T. E. Exner, and B. Hardy. 2020. "A Semi-Automated Workflow for Adverse Outcome Pathway Hypothesis Generation: The Use Case of Non-Genotoxic Induced Hepatocellular Carcinoma." *Regulatory Toxicology and Pharmacology* 114: 104652. https://doi.org/10.1016/j.yrtph.2020.104652.

Filer, D. L., P. Kothiya, R. W. Setzer, R. S. Judson, and M. T. Martin. 2017. "tcpl: The ToxCast Pipeline for High-Throughput Screening Data." *Bioinformatics* 33 (4): 618--620. https://doi.org/10.1093/bioinformatics/btw680.

Grulke, C. M., A. J. Williams, I. Thillanadarajah, and A. M. Richard. 2019. "EPA's DSSTox Database: History of Development of a Curated Chemistry Resource Supporting Computational Toxicology Research." *Computational Toxicology* 12: 100096. https://doi.org/10.1016/j.comtox.2019.100096.

Hu, B., E. Gifford, H. Wang, W. Bailey, and T. Johnson. 2015. "Analysis of the ToxCast Chemical-Assay Space Using the Comparative Toxicogenomics Database." *Chemical Research in Toxicology* 28 (11): 2210--2223. https://doi.org/10.1021/acs.chemrestox.5b00369.

Karmaus, A. L., D. L. Filer, M. T. Martin, and K. A. Houck. 2016. "Evaluation of Food-Relevant Chemicals in the ToxCast High-Throughput Screening Program." *Food and Chemical Toxicology* 92: 188--196. https://doi.org/10.1016/j.fct.2016.04.012.

Karmaus, A. L., T. D. Trautman, M. Krishan, D. L. Filer, and L. A. Fix. 2017. "Curation of Food-Relevant Chemicals in ToxCast." *Food and Chemical Toxicology* 103: 174--182. https://doi.org/10.1016/j.fct.2017.03.006.

Kosnik, M. B., A. Planchart, S. W. Marvel, D. M. Reif, and C. J. Mattingly. 2019. "Integration of Curated and High-Throughput Screening Data to Elucidate Environmental Influences on Disease Pathways." *Computational Toxicology* 12: 100094. https://doi.org/10.1016/j.comtox.2019.100094.

Kosnik, M. B., and D. M. Reif. 2019. "Determination of Chemical-Disease Risk Values to Prioritize Connections Between Environmental Factors, Genetic Variants, and Human Diseases." *Toxicology and Applied Pharmacology* 379: 114674. https://doi.org/10.1016/j.taap.2019.114674.

Maglott, D., J. Ostell, K. D. Pruitt, and T. Tatusova. 2011. "Entrez Gene: Gene-Centered Information at NCBI." *Nucleic Acids Research* 39 (Database issue): D52--D57. https://doi.org/10.1093/nar/gkq1237.

National Center for Biotechnology Information. 2010. *Entrez Programming Utilities Help*. Bethesda, MD: National Center for Biotechnology Information. https://www.ncbi.nlm.nih.gov/books/NBK25501/.

Oki, N. O., and S. W. Edwards. 2016. "An Integrative Data Mining Approach to Identifying Adverse Outcome Pathway Signatures." *Toxicology* 350--352: 49--61. https://doi.org/10.1016/j.tox.2016.04.004.

R Core Team. 2024. *R: A Language and Environment for Statistical Computing*. Vienna, Austria: R Foundation for Statistical Computing. https://www.R-project.org/.

Richard, A. M., R. S. Judson, K. A. Houck, C. M. Grulke, P. Volarath, I. Thillainadarajah, C. Yang, et al. 2016. "ToxCast Chemical Landscape: Paving the Road to 21st Century Toxicology." *Chemical Research in Toxicology* 29 (8): 1225--1251. https://doi.org/10.1021/acs.chemrestox.6b00135.

U.S. Environmental Protection Agency. 2025. *ToxCast Database (invitroDB)*. Version 14 (invitroDB v4.3 release), 3 September 2025. Figshare dataset. https://doi.org/10.23645/epacomptox.6062623.v14.

U.S. Food and Drug Administration. 2026. "Substances Added to Food (Formerly EAFUS)." Accessed November 2026. https://www.hfpappexternal.fda.gov/scripts/fdcc/index.cfm?set=FoodSubstances.
