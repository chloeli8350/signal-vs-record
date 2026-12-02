---
title: "Do High-Throughput Screening Hits Agree With Curated Literature?"
subtitle: "A coverage-aware comparison of EPA ToxCast bioactivity and the Comparative Toxicogenomics Database for FDA-listed food-use chemicals"
---

Chloe Li (presenting author) and Vivek Mav

Green Level High School, Cary, North Carolina, USA

Mentor: Dr. Jayasundara

Corresponding analysis repository: https://github.com/chloeli8350/signal-vs-record (release v1.0, archived at Zenodo, DOI 10.5281/zenodo.24667058)

# Abstract

**Background.** Curated databases such as the Comparative Toxicogenomics Database (CTD) are widely used to judge whether a chemical's effect on a gene is "known." For many food-use chemicals listed by the U.S. Food and Drug Administration (FDA), published research is sparse, so a missing record may reflect missing literature rather than absence of effect. We compared U.S. Environmental Protection Agency (EPA) ToxCast high-throughput screening with CTD at the chemical--gene--relationship level and estimated how much of the agreement research attention accounts for.

**Methods.** From three FDA inventories (3,885 records with CAS Registry Numbers), 523 chemicals appeared in both ToxCast (invitroDB v4.3) and CTD (October 2026 release), giving 6,115 chemical--gene--relationship observations. Activity came from single-gene human assays filtered for cytotoxicity; agreement required a CTD record of the same relationship type (binding or activity). Permutation and chemical-clustered bootstrap inference followed a pre-specified plan with a descriptive fallback; attention analyses were post hoc.

**Results.** Agreement was weak (Cohen's κ 0.09--0.10). At the strict compatibility level, 6 of 104 active observations had a compatible CTD record versus 0 of 350 not-active (risk difference 0.058, 95% confidence interval [CI] 0.000--0.127); with three informative chemicals, this level was descriptive. At the broader level, 17 of 222 active versus 59 of 5,893 not-active observations had a record (risk difference 0.067, 0.033--0.115). The association was chemical-level, not gene-specific: within-chemical activity was not associated with a record (odds ratio [OR] 1.10 per 0.10 activity, 0.97--1.23), but between-chemical activity was (OR 1.30--1.90 in models without CTD-derived literature volume), including with independent attention measures. Adding activity to attention raised cross-validated area under the receiver operating characteristic curve (AUC) from 0.687 to 0.730 (gain 0.043, 0.009--0.077; suggestive, exploratory). Of 222 active observations, 205 (92%) lacked a compatible CTD record, and 75% of those 205 lacked any identifiable chemical--gene co-mention in PubMed titles and abstracts.

**Conclusions.** Database silence appears to track missing literature more than demonstrated absence of effect. We provide a ranked list of 191 screening-active observations with no CTD record (88 at the strict level) as curation candidates.

# 1. Introduction

## 1.1 Background and knowledge gap

Food-use chemicals are judged against two kinds of evidence that are rarely compared directly. The U.S. Environmental Protection Agency's (EPA) ToxCast program uses high-throughput in vitro assays to characterize chemical interactions with biological targets (Richard et al., 2016; Filer et al., 2017). The Comparative Toxicogenomics Database (CTD) provides curated chemical--gene interaction records extracted from the published literature (Davis et al., 2025, 2026). Both resources are widely used: ToxCast activity informs chemical prioritization and the development of new approach methods, and CTD records feed prioritization, predictive-model training, and judgments about whether a chemical's effect on a target is "known."

That last use motivates this study. Many food chemicals have had limited toxicological evaluation (Karmaus et al., 2016), and for these chemicals a missing database record can easily be read as reassurance. Research attention, however, is uneven: it can concentrate on a small number of well-known molecules and mechanisms and leave many chemically sensitive genes underexplored (Arowolo and Suvorov, 2024). If the absence of a curated record mostly tracks the absence of published research, it is a poor proxy for safety, and screening data may show where evidence is most needed. A rigorous comparison of screening and curation therefore needs to model research attention rather than only note it as a limitation.

Prior work has combined these resources for other purposes. Hu et al. (2015) related ToxCast chemicals to CTD disease annotations; Oki and Edwards (2016) mined ToxCast assay targets against CTD disease data; Kosnik et al. (2019) integrated Tox21/ToxCast screening data with CTD curated data, describing overlap and coverage for 3,237 shared chemicals and 285 genes; and Kosnik and Reif (2019) and Doktorova et al. (2020) built downstream risk and pathway-hypothesis applications on such integrations. Karmaus et al. (2016, 2017) identified and curated food-relevant chemicals in ToxCast. None of these studies asked, relationship by relationship, whether a ToxCast-active chemical--gene pair is more likely to carry a compatible curated CTD record (one describing the same kind of relationship, binding or activity), or how much of any agreement is explained by how much has been published about each chemical. To our knowledge, this is the first such comparison for FDA-listed food-use chemicals (PubMed and web searches, 27 November 2026). Two things are therefore missing: a quantitative benchmark of relationship-level agreement between screening and curation, and an estimate of how much of any agreement reflects literature availability.

## 1.2 Conceptual framework

The study rests on the concept of concordance with attention adjustment. If a chemical acts on a gene, two independent processes should register the effect: an in vitro assay for that gene should detect activity (a direct, though imperfect, measurement of the interaction), and researchers studying the chemical should report the interaction, which CTD curators then record. Where both processes observe the same real effect, a ToxCast-active pair should carry a compatible CTD record more often than a not-active pair.

Curation, however, cannot record what has not been published: a chemical with little published research can have few curated records regardless of its true activity. Research attention (the volume of literature about a chemical, a gene, and the pair) is therefore a confounder that must be measured and adjusted for before disagreement between the two evidence types can be interpreted as biological disagreement rather than a coverage artifact. We operationalized this concept by comparing activity-stratified curation rates, decomposing associations into within-chemical and between-chemical components, and replacing CTD-derived attention measures with independent PubMed-based measures to avoid the circularity of using a database to predict itself.

## 1.3 Research question, hypothesis, and contributions

Our research question was: to what extent is ToxCast bioactivity associated with the presence of a compatible curated CTD chemical--gene record for FDA-listed food-use chemicals, within and between chemicals, after accounting for research attention, and, among screening-active pairs that lack a compatible record, how much of the gap is attributable to identifiable missing literature?

**Hypothesis.** Chemical--gene pairs exhibiting stronger ToxCast bioactivity will have a higher probability of a compatible curated CTD interaction record, after accounting for differences in chemical and gene coverage. Because coverage affects curation whatever the true activity (Section 1.2), the analysis adjusts for research attention measured independently of CTD.

The study is explicitly hypothesis-generating: ToxCast activity is not interpreted as proof of human toxicity, and the absence of a CTD record is not interpreted as evidence of safety.

The study makes three methodological contributions. First, it uses a relationship-level compatibility criterion that requires the CTD record to describe the same relationship type (binding or activity) as the assay, defined by dual human review (one reviewer blinded to the other's labels) with adjudication, rather than treating any chemical--gene co-occurrence as agreement. Second, the primary analysis plan, including an association-blind feasibility rule with a descriptive fallback, was pre-specified in a dated, public decision log, and every later addition is labelled post hoc. Third, it provides a ranked list of screening-active but uncurated chemical--gene pairs for curators, and a scripted, checksum-verified pipeline that can be rerun as ToxCast and CTD evolve.

# 2. Methods

The methods follow the logic of the hypothesis: reliable chemical identity (Section 2.2), a valid gene-specific activity measure (2.3), a valid compatible-record outcome (2.4), and inference suited to the clustered, observational structure of the data (2.6--2.9). Analyses are labelled pre-specified, exploratory, or post hoc; the hierarchy is given in Section 2.6.

## 2.1 Study design and data sources

This was a computational observational study that integrated public data from four sources (Figure 1). Chemical lists came from three U.S. FDA inventories: Substances Added to Food (formerly EAFUS; U.S. Food and Drug Administration, 2026), the SCOGS inventory, and the Color Additives inventory (files obtained in November 2026). Chemical identifiers came from EPA DSSTox via the FDAFOODSUBS list export (21 November 2026; Grulke et al., 2019). Bioactivity came from EPA ToxCast invitroDB v4.3 multiple-concentration activity calls (MC5--6; U.S. EPA, 2025). Curated human chemical--gene interactions came from a single dated CTD release (generation date 29 October 2026; Davis et al., 2025, 2026). We logged each raw file's name, date (source-reported or date added to the log), and SHA-256 checksum (repository files docs/data_versions.csv for the ToxCast, CTD and PubMed files, and docs/data_log_raw.txt for the FDA and DSSTox files). Assay identifiers (1,583 assay endpoint identifiers, aeids) were verified as consistent between the activity file and the annotation and target-mapping workbooks before integration.

![Figure 1. Study workflow. (A) The chemical population narrows from 3,885 FDA records to the 523 chemicals analyzed. (B) For each chemical--gene pair, ToxCast activity (active or not) is compared with whether CTD holds a record of the same relationship type, binding or activity. (C) The comparison is followed by permutation, bootstrap, sensitivity and validation checks, and a post hoc analysis with independent literature counts.](media/fig1_workflow.png){width="5.8in"}

## 2.2 Chemical identity

We linked FDA records to DSSTox substances by exact CAS Registry Number (CAS) match. Only unique, check-digit-valid matches free of material flags were retained in the primary identity tier (Tier 1; 2,720 chemicals). Records with provisional support (Tier 2; 221) or that were named oils or complex materials, were unresolved, or lacked a unique DSSTox match (Tier 3) were excluded from the primary analysis and handled as sensitivity sets. Tier 1 substances were linked to CTD chemical identifiers (Medical Subject Headings [MeSH] identifiers) by exact CAS match. Unmatched chemicals were rescued by exact, case-normalized name or synonym match under rules fixed in advance (97 accepted of 133 candidates, 95 of them by name only and 2 confirmed by identifier; no fuzzy matching). An AI assistant screened candidate name links; humans verified all flagged rows and random samples of unflagged rows (see Use of AI assistance and human verification).

Identity was checked in three ways. First, a dual-reviewer audit of 60 linked chemicals found 0 errors (exact 95% CI 0--6.0%). Second, one author checked 50 chemicals against the live EPA CompTox Chemicals Dashboard (48 matched, 2 unsure polymers); the sample was drawn before a clean-up of the identity list, so it is a supporting check rather than an accuracy estimate. Third, automated lookups covered 80 chemicals: the Dashboard CAS number agreed for all 80 (names were not judged), and PubChem confirmed 70, using a second matching rule that was added after a first run confirmed 67. All unconfirmed cases were polymers, resins, oils, or mixtures, and all 15 chemicals in the analysis population were confirmed. The analysis population (523 chemicals with an accepted CTD link, at least one eligible ToxCast result, and no identity exclusion) was fixed before any activity--CTD comparison.

## 2.3 ToxCast activity

We classified endpoints before examining any CTD data. Category A endpoints were those measuring a specific, mapped human gene target (292 endpoints covering 198 genes, after a review of a 65-endpoint sample of flagged endpoints by two reviewers with adjudication; the reviewers' categorical calls agreed on 43 of 65 endpoints, Cohen's κ = 0.49); broader or ambiguous endpoints were excluded. Each chemical--endpoint result was assigned active, inactive-evaluable, or inconclusive; missing results were never treated as inactive. The primary (strict) activity definition excluded actives near or above the chemical's cytotoxicity-burst region; it retained 342 of 2,126 Category A active results, because results with no informative cytotoxicity lower bound were classed inconclusive and counted only in the lenient definition. Lenient and unfiltered activity definitions were pre-specified sensitivity analyses.

## 2.4 Compatible relationships (the outcome)

Each Category A assay was assigned to one of 19 assay classes. Two reviewers independently mapped each class to a CTD relationship category (binding or activity) as Primary (strictly compatible), Related, or excluded (agreement 18/19 classes, κ = 0.88); the one disagreement was adjudicated against endpoint documentation, and one reviewer's labels were made blind to the other's. A CTD record counted as the same relationship only if its type matched the assay class's relationship category. We refer to analyses restricted to Primary classes as the strict compatibility level, and to analyses that also include Related classes as the broader (Primary + Related) level, which was secondary and exploratory. The strict compatibility level and the strict activity definition (Section 2.3) are distinct; we name both explicitly wherever they appear.

## 2.5 Unit of analysis and measures

The unit of analysis was a chemical--gene--relationship observation. The activity measure was the family-balanced active proportion A: the unweighted mean, over assay families, of the proportion of evaluable endpoints that were active. For 2×2 comparisons, an observation was classed as active when A > 0. The outcome was 1 if a curated human CTD record of the same relationship type existed for the pair and 0 otherwise; a 0 therefore means that no compatible record was identified, not that no effect exists. Records with the right chemical and gene but a different relationship type were classed as identifier-only and reported separately.

## 2.6 Pre-specification and analysis hierarchy

We recorded the analysis plan and every later change, with dates, in a public decision log. The analysis hierarchy follows the dated amendments: (1) the strict-level descriptive comparison was the primary analysis; (2) the broader Primary + Related comparison was secondary; (3) mixed models were exploratory; and (4) attention and use-class analyses were post hoc. A pre-specified, association-blind feasibility rule stated that if there was too little outcome variation for a model, the strict-level analysis would be descriptive; the outcome of this rule is reported in Section 3.2. The primary comparison, the permutation null, and the sensitivity analyses listed as pre-specified in Section 2.8 were specified in the decision log before any activity--CTD comparison was run; later additions are labelled post hoc. Further exploratory analyses that gave no clear effect are not reported here but are in the repository: hurdle models of whether a chemical was studied, four additional exploratory analyses (29 tests, none significant), and a power simulation.

## 2.7 Statistical analysis

*Comparison group and descriptive analysis.* All not-active observations served as the concurrent comparison group for active observations. We reported 2×2 tables of activity (A > 0) against curation, risk differences with chemical-clustered bootstrap 95% confidence intervals (CI), and Cohen's κ.

*Permutation null.* A restricted permutation null shuffled CTD labels across observations within each chemical (10,000 permutations; a companion test also stratified by relationship type). This removes gene-level agreement while preserving chemical-level structure and so serves as the randomization control for the gene-level hypothesis. We report permutation p values for the main comparisons and did not use Fisher exact p values for them, because observations within a chemical are not independent; Fisher exact tests were used only for the family-level comparisons (Section 2.8).

*Bootstrap.* A chemical-clustered bootstrap (2,000 resamples, fixed seed) provided the confidence intervals for risk differences and kappa. Proportions used exact intervals, odds-ratio intervals were Wald intervals from the models, and AUC intervals used 1,000 chemical-cluster resamples (Section 2.9).

*Exploratory models.* At the Primary + Related level, we fitted logistic models with chemical and gene random intercepts (lme4; Bates et al., 2015) in R (R Core Team, 2024), and each model also as a logistic regression with chemical-clustered standard errors. Activity was decomposed into within-chemical (observation A minus chemical mean A) and between-chemical (chemical mean A) components, with log endpoint count and relationship type as covariates. Extended models added CTD-derived literature volume and curated-gene counts. Odds ratios (OR) are per 0.10 increase in A.

## 2.8 Sensitivity analyses, replication, and validation

As an observational computational study, this work has no bench controls; the roles of controls and repeated trials were played by the internal comparisons, resampling, and checks described here and in Section 2.7.

*Sensitivity analyses.* We repeated the primary comparison under perturbed definitions. Pre-specified: three activity definitions (strict, lenient, unfiltered); chemicals with any curated record (S1); identifier-confirmed links only (S2); at least 2 evaluable endpoints; and exclusion of compound CTD interactions. Added post hoc, after the main results had been seen: exclusion of FDA-regulatory-flagged chemicals, inclusion of the Tier 2 sensitivity set, repeated cross-validation fold assignments, and a bootstrap that refitted the cross-validation inside each resample (Section 2.9).

*Family-level comparison.* We compared curation rates between active and not-active observations within each assay family (Fisher exact test), with Benjamini--Hochberg (BH) adjustment for multiple testing.

*Validation checks (post hoc).* We ran 11 internal computational checks, and separately rebuilt all endpoint states and observations from the raw files with zero mismatches (133,662 Tier 1 endpoint-state rows; 12,151 observation rows, of which 6,115 were analyzable at the broader level). A graduate statistician independently re-ran the mixed-model and cross-validation code on a different R installation and reproduced the reported estimates, including both AUC gains. This confirms that the computations reproduce, not that the model choices are adequate.

*Blinding and independence.* One reviewer's assay-class compatibility labels were made blind to the other's; endpoint reviews were independent; and CTD data were not examined before endpoint classification and identity tiering were frozen.

## 2.9 Independent attention measures and predictive analysis (post hoc)

CTD-derived literature volume is partly circular (a chemical with no record scores zero). We therefore added a post hoc analysis that was time-stamped in the decision log before any counts were retrieved. Attention was measured independently of CTD from PubMed: chemical-name counts (title and abstract), gene-linked counts (NCBI gene2pubmed; Maglott et al., 2011), and pair-level co-mention counts, retrieved with the National Center for Biotechnology Information (NCBI) Entrez Programming Utilities (E-utilities; National Center for Biotechnology Information, 2010) on 27 November 2026. Attention terms entered models as standardized log(1 + count).

We compared discrimination using grouped 10-fold cross-validation with folds assigned by chemical (generalization to new chemicals within the 183-gene panel, not to unseen genes), repeated across fold assignments; key quantities were also re-estimated with the cross-validation refitted inside each bootstrap resample. Chemical-cluster bootstrap intervals (1,000 resamples, without refitting) were used, and the key quantity was the gain in the area under the receiver operating characteristic curve (AUC) from adding activity to attention.

A further time-stamped post hoc analysis added a three-level use class derived from FDA technical-effect text. A rule written in advance required, for robustness, that the mixed-model between-chemical OR exclude 1 and that the AUC-gain interval exclude 0. Finally, we searched PubMed titles and abstracts directly for each active-but-uncurated pair, to split the evidence gap into "no identifiable co-mention" and "co-mentioned but not curated as this relationship."

# 3. Results

We present results in the order in which they address the hypothesis: the study population (3.1), agreement between activity and curation at both compatibility levels (3.2), where the association lies (3.3), the independent-attention and predictive analyses (3.4), and the evidence-coverage gap and curation candidates (3.5).

## 3.1 Study population

Of 3,885 CAS-bearing records across the three FDA inventories (3,495 unique CAS numbers), 2,720 chemicals formed the Tier 1 identity set; 786 of these had at least one eligible Category A ToxCast result and 705 had an accepted CTD link. The analysis population comprised 523 chemicals, 13.5% of the CAS-bearing FDA records, limited by design to chemicals represented in both datasets. Of these, 250 (47.8%) had at least one curated human gene interaction in CTD (Table 1; Figure 1A). These chemicals are better characterized than the inventory as a whole, so findings should not be generalized to the full FDA food-use inventory (Section 5).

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

The pre-specified feasibility rule was triggered at the strict compatibility level: only 6 observations were CTD-positive, and only 3 chemicals and 3 genes exhibited both outcome values. No model was therefore estimated, and the strict level is descriptive by design. A compatible CTD record existed for 6 of 104 active observations (5.8%; exact 95% CI 2.1--12.1%) and for 0 of 350 not-active observations (exact 95% CI 0--1.0%); the risk difference was 0.058 (bootstrap 95% CI 0.000--0.127) and κ = 0.09 (Table 2; Figure 2). The within-chemical permutation test could not distinguish this from chance (p = 0.26; 3 informative chemicals), a result that reflects sample size as much as biology.

At the Primary + Related level (6,115 observations, 523 chemicals, 183 genes), a compatible record existed for 17 of 222 active observations (7.7%) versus 59 of 5,893 not-active observations (1.0%); the risk difference was 0.067 (0.033--0.115) and κ = 0.10 (Table 2). The within-chemical permutation p was 0.14 (0.074 when also stratified by relationship type), which suggests that much of the marginal difference reflects differences between chemicals rather than between genes within a chemical.

The difference was present for activity-type relationships (0.085, 0.030--0.132) but absent for binding (−0.009, −0.057 to 0.084), and stayed positive in every sensitivity analysis except binding-only (−0.009). It shrank to 0.023--0.027 under the lenient and unfiltered activity definitions, and its interval included zero when restricted to observations with at least two evaluable endpoints (n = 545) and for binding relationships (Figure 3). Among assay families, only the Attagene inducible-reporter family remained significant after BH adjustment (17.4% vs 1.0%; BH-adjusted p = 0.0016); this result rests on small counts within one family.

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

![Figure 2. Most ToxCast-active chemical--gene observations have no compatible CTD record. Share of observations with a CTD record for the same relationship (blue), a CTD record for the pair but a different relationship only (orange), or no CTD record for the pair (grey), for active and not-active observations at the strict level (n = 104 and 350) and the Primary + Related level (n = 222 and 5,893).](input/media/media/image2.png){width="5.8in"}

![Figure 3. Risk difference (active minus not-active) in having a compatible CTD record, with sensitivity analyses. Points are risk differences with 95% chemical-clustered bootstrap confidence intervals at the strict level (top, descriptive) and the Primary + Related level (bottom, exploratory), under variations in relationship type, chemical subset, identity confirmation, and cytotoxicity filtering.](input/media/media/image3.png){width="5.2in"}

## 3.3 Where the association lies: chemical-level, not gene-specific

Decomposition indicated that the broader-level association was carried by between-chemical variation (Table 3; Figure 4). Within a chemical, a gene with higher relative activity was not more likely to have a CTD record (OR 1.10 per 0.10 increase in A, 95% CI 0.97--1.23, mixed model; 1.04, 0.91--1.18, clustered logistic). Between chemicals, mean activity was positively associated with a record (OR 1.87, 1.48--2.37, mixed; 1.32, 1.20--1.45, clustered). CTD-derived literature volume was strongly associated with curation (OR 3.52 per SD in the binary-active model) and partly absorbed the between-chemical activity association (OR 1.39 with volume vs 1.87 without in the mixed model; 0.96 vs 1.32 in the clustered model), but this measure is circular by construction. Model estimates showed separation-like instability (very large gene random-effect variance; for example, in the binary-active model the OR was 3.64 in the mixed model vs 1.08 in the clustered model), so all model results are exploratory and the directions of effects are more trustworthy than their magnitudes.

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

![Figure 4. Exploratory models of CTD representation. Odds ratios (95% CI, log scale) from mixed models (blue) and logistic models with chemical-clustered standard errors (orange). Within-chemical activity shows no clear association; the between-chemical association weakens once literature volume is included; literature volume has the strongest association. Model D uses binary activity; its estimates are unstable.](input/media/media/image4.png){width="5.6in"}

## 3.4 Independent attention and predictive contribution

We replaced the circular CTD-derived measure with independent PubMed attention measures (6,115 observations, 6,069 distinct pairs, with complete data; Table 4). Three results emerged. First, attention was strongly associated with curation: record rates rose from 1.0% with no gene-linked paper mentioning the chemical to 7.2% with 1--4 such papers and 14.3% with ≥5 (Figure 5A). Second, the between-chemical activity association persisted essentially unchanged with attention in the model (OR 1.84--1.90 vs 1.87 without), unlike with the circular measure, and the within-chemical OR stayed near 1 throughout (1.08, 0.96--1.21; Table 4). Third, in chemical-held-out cross-validation, activity plus attention reached an AUC of 0.730 versus 0.687 for attention alone (gain 0.043, 0.009--0.077; activity alone 0.710; Figure 5B). After adjustment for use class, the gain was similar in size (0.037) but its interval included zero (−0.003 to 0.078). By the pre-stated robustness rule, this chemical-level predictive contribution is therefore suggestive and exploratory, not firm. A bootstrap that accounted for refitting gave a wider interval (0.007--0.135) that still excluded zero, and across 100 fold assignments the gain ranged from 0.024 to 0.061 (mean 0.041) and was positive in all of them (the interval was not recomputed for each fold assignment).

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

![Figure 5. Independent literature attention and CTD records. (A) Share of Primary + Related observations with a compatible CTD record by the number of PubMed papers that are about the gene and mention the chemical (none, 1--4, ≥5). (B) Cross-validated AUC (folds assigned by chemical; 95% chemical-cluster bootstrap intervals) for predicting a CTD record from activity alone, independent attention alone, and both; adding activity to attention raised AUC by 0.043 (0.009--0.077).](input/media/media/image5.png){width="5.8in"}

## 3.5 The evidence-coverage gap and curation candidates

The central descriptive finding is the evidence-coverage gap among active observations. Of 222 ToxCast-active Primary + Related observations (220 distinct chemical--gene pairs), 17 (7.7%) had a compatible CTD record, 14 (6.3%) had a record of only another relationship type, and 191 (86.0%) had no CTD record for the pair at all; 205 (92.3%) therefore lacked a compatible record (Figure 6A). The 104 strict-level active observations are a subset of these 222. Of the 205, a direct PubMed title-and-abstract search found no chemical--gene co-mention for 154 (75%), 1--4 co-mentioning papers for 33 (16%), and ≥5 for 18 (9%) (Figure 6B). Because name-and-symbol searches miss synonyms, alternative gene names, and other terminology, the 75% is best read as an upper bound on the share with truly no literature. Conversely, about a quarter of the 205 were co-mentioned in the literature yet not curated as that relationship (11 of these already had a CTD record of another relationship type), which is directly actionable for curators.

We provide a ranked candidate list of the 191 active observations (189 distinct chemical--gene pairs) with no CTD record of any kind, of which 88 are at the strict level; the 88 are a subset of the 191. By the Table 6 count, the chemicals with the most active genes lacking a compatible record were curcumin (64), octyl gallate (18), and sodium lauryl sulfate (11) (Tables 5 and 6). The list shows where evidence is thinnest; it is not a ranking of hazard.

![Figure 6. The evidence-coverage gap for ToxCast-active chemical--gene pairs among FDA-listed food-use chemicals. (A) Disposition of all 222 active Primary + Related observations: compatible CTD record, record of another relationship type only, or no CTD record for the pair. (B) PubMed title-and-abstract co-mention status of the 205 active observations with no compatible CTD record (14 with a record of another relationship type plus 191 with no record at all).](media/fig6_evidence_gap.png){width="5.8in"}

**Table 5. Highest-ranked evidence-gap pairs at the strict level: ToxCast-active chemical--gene observations with no CTD record of any kind, ranked by activity, number of endpoints, and (for ties) little CTD literature. "PubMed papers mentioning both" counts titles and abstracts containing both the chemical name and the gene symbol (0 = none found).**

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

*The full ranked list (all 88 strict-level pairs) is in the repository (release v1.0).*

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

# 4. Discussion

## 4.1 Principal findings

We found three principal results. First, there is a coverage gap. For FDA-listed food chemicals represented in both datasets, high-throughput screening activity and curated literature evidence overlapped weakly: 92% of screening-active observations (205 of 222) had no compatible CTD record, and three-quarters of those 205 showed no identifiable chemical--gene co-mention in PubMed titles and abstracts. Database silence therefore appears to track missing literature more than demonstrated absence of effect. This is an observational statement about evidence, not about biology, but it bears directly on how curated databases are used in prioritization and risk communication.

Second, the association was at the chemical level, not gene-specific. Chemicals with more overall ToxCast activity tended to have more curated evidence, and this association survived adjustment for independent literature attention; within a chemical, however, the specific genes showing activity were no more likely to be curated. The within-chemical null is the least certain estimate in the study, and the design (58% of genes were measured by a single endpoint) limits what could be detected; it should not be read as proof that no gene-level relationship exists.

Third, attention was strongly associated with curation but did not account for the whole association. Pair-level co-mention was associated with an about 15-fold higher record rate (1.0% vs 14.3%), making attention a strong correlate of which pairs were curated. The between-chemical activity association nevertheless persisted with independent attention measures, and activity added a small, suggestive cross-validated contribution beyond attention that was exploratory and model-dependent, and that did not meet the pre-stated use-class robustness rule (gain 0.037 after adjustment vs 0.043 before). Overall screening activity may therefore flag chemicals worth a closer look, but it does not indicate which target to study.

Several limitations qualify these findings; they are set out in Section 5.

## 4.2 Relation to the research question

Against the research question (is ToxCast bioactivity associated with compatible CTD records, within and between chemicals, after accounting for attention?), the data give a graded answer. At the gene level, within chemicals, we found no detectable association (within-chemical OR 1.10, 95% CI 0.97--1.23; strict-level risk difference 0.058 with an interval reaching zero and only three informative chemicals). At the chemical level, we found a modest association in observational data (between-chemical OR 1.30--1.90 in models without CTD-derived literature volume). This association persisted under independent attention adjustment (OR 1.84--1.90), and activity added a small cross-validated AUC gain (0.043, 0.009--0.077) that did not meet the pre-stated robustness rule after use-class adjustment. The hypothesis as stated was therefore not confirmed at the gene level and was supported only exploratorily at the chemical level. This graded result localizes where the two evidence types do and do not inform each other.

For the second part of the research question (how much of the coverage gap is attributable to identifiable missing literature), 75% of the 205 active observations without a compatible record had no identifiable co-mention (an upper bound, given the search limitations) and 25% were co-mentioned but not curated as that relationship. On this title-and-abstract measure, the gap therefore appears to reflect literature availability more than curation, with a substantial secondary curation gap for the co-mentioned quarter.

## 4.3 Implications

Curated databases are widely used to prioritize chemicals and to judge whether an effect is known. Our results indicate that the absence of a curated record should not be interpreted as evidence of no effect or of safety: for most active observations without a compatible record, we found no title-or-abstract co-mention that could be curated. The ranked candidate list (191 observations, 88 at the strict level) offers curators and researchers a concrete, reusable work queue, and the pipeline provides a documented way to repeat the comparison as ToxCast and CTD evolve. Curators could treat "no identifiable literature co-mention" and "literature co-mention without a matching curated record" as separate triage categories: the first calls for primary research, the second for curation.

## 4.4 Future directions

The comparison can be rerun as new ToxCast and CTD releases appear (the pipeline is scripted, and its Python dependencies are pinned). Adding assays per gene would strengthen the gene-level test, and the co-mentioned-but-uncurated quarter of the gap list offers curators a near-term, tractable target. Future work could also apply the same attention-adjusted concordance framework to other curated resources (for example, drug-target databases) and to disease annotations.

# 5. Limitations

Several limitations qualify the findings.

1. **Assay coverage and classification.** Endpoint-level reviewer agreement was moderate (κ = 0.49). Because 115 of 198 genes are measured by a single endpoint, gene-level activity cannot be separated from assay-specific artifact for most genes, and the gene-level null is correspondingly weak evidence.
2. **Model stability.** Exploratory mixed models showed separation-like behavior (large gene random-effect variance), and some estimates diverged between model classes. All inferential results beyond the strict-level description are exploratory or post hoc, and the within-chemical OR (about 1.1, interval including 1) is the least certain estimate.
3. **Attention measurement.** PubMed name queries miss synonyms and match generic terms, so attention was measured with error. The resulting residual confounding could make activity look more informative than it is. CTD curates from the same literature, so an association between attention and a record is expected, and only the activity increment is informative.
4. **AUC uncertainty.** The main intervals come from bootstrapping pooled out-of-fold predictions without refitting variation. The gain varied between 0.024 and 0.061 across 100 fold assignments, the headline gain was chosen after earlier results had been seen, and the outcome is rare (about 1%). The 0.043 gain should be treated as suggestive.
5. **Population selection.** The 523 analyzed chemicals (13.5% of CAS-bearing FDA records) are the better-characterized subset present in both datasets, and results should not be generalized to the full food-use inventory.
6. **Confounding.** The chemical-level association may reflect unmeasured properties (promiscuity, chemical class, exposure, or toxicity that attracts both screening and research). A crude use-class adjustment left it essentially unchanged but is not a strong test.
7. **Scope.** ToxCast measures in vitro bioactivity, not human toxicity or exposure, and the PubMed co-mention search is limited to titles, abstracts, chemical names, and gene symbols.
8. **Multiplicity.** Many exploratory analyses were run, and the number of tests reported here undercounts them; only the strict-level descriptive analysis was pre-specified as primary.
9. **Evidence-gap measure.** The co-mention search has no baseline for not-active pairs, covers titles and abstracts only, and misses synonyms, aliases, and full-text evidence; the 75% is an upper bound on the share of pairs with no literature. Two different co-mention measures are used (gene-linked papers in Section 3.4; the direct search in Section 3.5). Several chemicals contribute many active observations (curcumin accounts for 64 genes in Table 6), so observations are not independent.
10. **Reliability of reviews.** Both assay reviewers are authors, one of whom adjudicated the disagreements; the 50-chemical identity check was single-reviewer; and the Dashboard and PubChem checks compare identifiers by script rather than by expert judgment.
11. **Power and unperformed checks.** With 76 compatible-record observations at the broader level and 6 at the strict level, the design could reliably detect only large differences, so the within-chemical null is not evidence of no effect. A restricted-assay-universe sensitivity analysis and an independent statistical review of the model specification and the AUC intervals have not been done.
12. **ToxCast activity and CTD scope.** ToxCast hits can reflect assay interference (broadly active chemicals such as curcumin), and the cytotoxicity filter strongly affects the effect size (risk difference 0.067 vs 0.023--0.027). CTD curates a subset of the literature, with a time lag, and its binding and activity categories are a coarse mapping of ToxCast assay classes.

# 6. Conclusion

For FDA-listed food-use chemicals represented in both datasets, screening evidence and curated literature evidence overlapped only weakly. The overlap that did exist was associated with chemical-level screening activity and with literature availability, not with gene-specific agreement. Because three-quarters of the active observations without a compatible record lacked even an identifiable chemical--gene co-mention in titles and abstracts, a missing curated record is best understood as missing evidence, not as evidence of absence. We provide a reproducible benchmark, an attention-adjusted analysis, and a ranked list of screening-active pairs for curation and follow-up. These results indicate where to look next; they are not evidence of harm.

# Research interpretation statement

This study evaluates agreement between experimental screening evidence and curated literature evidence. Neither a ToxCast hit nor the absence of a CTD interaction record independently establishes human toxicity or safety.

# Data and code availability

Raw data are public (U.S. FDA; U.S. EPA ToxCast/DSSTox; CTD) and are not redistributed; every file's version and SHA-256 checksum are recorded (repository docs/data_versions.csv for ToxCast, CTD, and PubMed files; docs/data_log_raw.txt for FDA and DSSTox files). Analysis code (Python and R), derived tables, the dated decision log, and rebuild instructions are public at https://github.com/chloeli8350/signal-vs-record; results correspond to release v1.0 (Zenodo DOI 10.5281/zenodo.24667058). Python dependencies are pinned in requirements.txt; R package versions are recorded in the decision log but are not pinned in renv.lock. Every estimate traces to saved results in the repository, except the 100-fold-assignment and refit-bootstrap AUC checks, which are printed by scripts/35_auc_replication_check.py and recorded in the decision log. Rebuilding the observation table (step 12b) requires re-deriving the CTD interaction table from the raw CTD file, which is not distributed. Figures 1 and 6 can be regenerated with paper/ncisc_revision/make_fig1.py and make_fig6.py.

# Use of AI assistance and human verification

We used an AI assistant to help draft and run analysis scripts, figures, and tables; to screen identity-link candidates under human verification protocols; to run automated lookup scripts; and to draft initial text. The research question, hypothesis, reviews, adjudications, and final content decisions were ours. Every AI-assisted step is logged with dates in the repository decision log (docs/decision_log.md; summary in docs/AI_USAGE.md). An AI assistant was also used to restructure and copy-edit this version of the manuscript. [AUTHORS: confirm after your review.] Human verification comprised: dual independent reviews of all 65 sampled endpoints and all 19 assay-class labels (one blinded, with adjudication); an independent dual review of a 60-chemical identity audit; human verification of every AI-flagged identity row plus random samples of unflagged rows; and an independent re-run of model and cross-validation code by a graduate statistician.

# Author contributions

The two authors designed the study, set the research question and hypothesis, carried out the assay and compatibility reviews and adjudications, and decided which analyses to keep; an AI assistant drafted and ran analysis code and drafted text under their direction (see Use of AI assistance and human verification). The study had mentorship from Dr. Jayasundara and no laboratory or institutional data-science support beyond the independent statistical replication described in Section 2.8. [AUTHORS TO COMPLETE: individual contribution of each author, for example as CRediT roles.]

# Acknowledgments

We thank Dr. Jayasundara for mentorship and a graduate student in statistics at the University of North Carolina at Chapel Hill for independently re-running the model and cross-validation code. We used only publicly available data from the U.S. FDA, U.S. EPA (ToxCast and DSSTox), NCBI, and the Comparative Toxicogenomics Database.

# References

Arowolo, O., and A. Suvorov. 2024. "Underexplored Molecular Mechanisms of Toxicity." Journal of Xenobiotics 14(3): 939--949. https://doi.org/10.3390/jox14030052.

Bates, D., M. Mächler, B. Bolker, and S. Walker. 2015. "Fitting Linear Mixed-Effects Models Using lme4." Journal of Statistical Software 67(1): 1--48. https://doi.org/10.18637/jss.v067.i01.

Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, M. Strong, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. J. Mattingly. 2025. "Comparative Toxicogenomics Database's 20th Anniversary: Update 2025." Nucleic Acids Research 53(D1): D1328--D1334. https://doi.org/10.1093/nar/gkae883.

Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. J. Mattingly. 2026. "Comparative Toxicogenomics Database: Update 2027." Nucleic Acids Research. Advance online publication, 23 October 2026. https://doi.org/10.1093/nar/gkag1041.

Doktorova, T. Y., N. O. Oki, T. Mohorič, T. E. Exner, and B. Hardy. 2020. "A Semi-Automated Workflow for Adverse Outcome Pathway Hypothesis Generation: The Use Case of Non-Genotoxic Induced Hepatocellular Carcinoma." Regulatory Toxicology and Pharmacology 114: 104652. https://doi.org/10.1016/j.yrtph.2020.104652.

Filer, D. L., P. Kothiya, R. W. Setzer, R. S. Judson, and M. T. Martin. 2017. "tcpl: The ToxCast Pipeline for High-Throughput Screening Data." Bioinformatics 33(4): 618--620. https://doi.org/10.1093/bioinformatics/btw680.

Grulke, C. M., A. J. Williams, I. Thillanadarajah, and A. M. Richard. 2019. "EPA's DSSTox Database: History of Development of a Curated Chemistry Resource Supporting Computational Toxicology Research." Computational Toxicology 12: 100096. https://doi.org/10.1016/j.comtox.2019.100096.

Hu, B., E. Gifford, H. Wang, W. Bailey, and T. Johnson. 2015. "Analysis of the ToxCast Chemical-Assay Space Using the Comparative Toxicogenomics Database." Chemical Research in Toxicology 28(11): 2210--2223. https://doi.org/10.1021/acs.chemrestox.5b00369.

Karmaus, A. L., D. L. Filer, M. T. Martin, and K. A. Houck. 2016. "Evaluation of Food-Relevant Chemicals in the ToxCast High-Throughput Screening Program." Food and Chemical Toxicology 92: 188--196. https://doi.org/10.1016/j.fct.2016.04.012.

Karmaus, A. L., T. D. Trautman, M. Krishan, D. L. Filer, and L. A. Fix. 2017. "Curation of Food-Relevant Chemicals in ToxCast." Food and Chemical Toxicology 103: 174--182. https://doi.org/10.1016/j.fct.2017.03.006.

Kosnik, M. B., A. Planchart, S. W. Marvel, D. M. Reif, and C. J. Mattingly. 2019. "Integration of Curated and High-Throughput Screening Data to Elucidate Environmental Influences on Disease Pathways." Computational Toxicology 12: 100094. https://doi.org/10.1016/j.comtox.2019.100094.

Kosnik, M. B., and D. M. Reif. 2019. "Determination of Chemical-Disease Risk Values to Prioritize Connections Between Environmental Factors, Genetic Variants, and Human Diseases." Toxicology and Applied Pharmacology 379: 114674. https://doi.org/10.1016/j.taap.2019.114674.

Maglott, D., J. Ostell, K. D. Pruitt, and T. Tatusova. 2011. "Entrez Gene: Gene-Centered Information at NCBI." Nucleic Acids Research 39(suppl_1): D52--D57. https://doi.org/10.1093/nar/gkq1237.

National Center for Biotechnology Information. 2010. *Entrez Programming Utilities Help* [Internet]. Bethesda (MD): National Center for Biotechnology Information (US). https://www.ncbi.nlm.nih.gov/books/NBK25501/.

Oki, N. O., and S. W. Edwards. 2016. "An Integrative Data Mining Approach to Identifying Adverse Outcome Pathway Signatures." Toxicology 350--352: 49--61. https://doi.org/10.1016/j.tox.2016.04.004.

R Core Team. 2024. R: A Language and Environment for Statistical Computing. Vienna: R Foundation for Statistical Computing. https://www.R-project.org/.

Richard, A. M., R. S. Judson, K. A. Houck, C. M. Grulke, P. Volarath, I. Thillainadarajah, C. Yang, et al. 2016. "ToxCast Chemical Landscape: Paving the Road to 21st Century Toxicology." Chemical Research in Toxicology 29(8): 1225--1251. https://doi.org/10.1021/acs.chemrestox.6b00135.

U.S. Environmental Protection Agency. 2025. "ToxCast Database (invitroDB)." Figshare dataset, version 14 (updated 3 September 2025); invitroDB v4.3 was released in August 2025. https://doi.org/10.23645/epacomptox.6062623.v14.

U.S. Food and Drug Administration. 2026. "Substances Added to Food (Formerly EAFUS)." Accessed November 2026. https://www.hfpappexternal.fda.gov/scripts/fdcc/index.cfm?set=FoodSubstances.
