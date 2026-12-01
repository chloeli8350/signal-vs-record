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

**Results.** Agreement was weak. At the strict compatibility level, 6 of 104 active observations had a compatible CTD record versus 0 of 350 not-active (risk difference 0.058, 95% confidence interval [CI] 0.000--0.127); with three informative chemicals, this level was descriptive. At the broader level, 17 of 222 active versus 59 of 5,893 not-active observations had a record (risk difference 0.067, 0.033--0.115). The association was chemical-level, not gene-specific: within-chemical activity was not associated with a record (odds ratio [OR] 1.10 per 0.10 activity, 0.97--1.23), but between-chemical activity was (OR 1.32--1.87), including with independent attention measures. Adding activity to attention raised cross-validated area under the receiver operating characteristic curve (AUC) from 0.687 to 0.730 (gain 0.043, 0.009--0.077; suggestive, exploratory). Of active pairs, 87% had no CTD record, and 75% of those lacked any identifiable chemical--gene co-mention in PubMed titles and abstracts.

**Conclusions.** Database silence appears to track missing literature more than demonstrated absence of effect. We provide a ranked list of 88 strict and 191 broader screening-active, uncurated pairs as curation candidates.

# 1. Introduction

## 1.1 Background and knowledge gap

Food-use chemicals are judged against two kinds of evidence that are rarely compared directly. The U.S. Environmental Protection Agency's (EPA) ToxCast program uses high-throughput in vitro assays to characterize chemical interactions with biological targets (Richard et al., 2016; Filer et al., 2017). The Comparative Toxicogenomics Database (CTD) provides curated chemical--gene interaction records extracted from the published literature (Davis et al., 2025, 2026). Both resources are widely used: ToxCast activity informs chemical prioritization and the development of new approach methods, and CTD records feed prioritization, predictive-model training, and judgments about whether a chemical's effect on a target is "known."

That last use motivates this study. Many food chemicals have had limited toxicological evaluation (Karmaus et al., 2016), and for these chemicals a missing database record can easily be read as reassurance. Research attention, however, is highly concentrated: a small set of well-studied genes accounts for a large share of the chemical--gene literature (Arowolo and Suvorov, 2024). If the absence of a curated record mostly tracks the absence of published research, it is a poor proxy for safety, and screening data may show where evidence is most needed. A rigorous comparison of screening and curation therefore needs to model research attention rather than only note it as a limitation.

Prior work has combined these resources for other purposes. Hu et al. (2015) related ToxCast chemicals to CTD disease annotations; Oki and Edwards (2016) mined ToxCast assay targets against CTD disease data; Kosnik et al. (2019) integrated Tox21/ToxCast screening data with CTD curated data, describing overlap and coverage for 3,237 shared chemicals and 285 genes; and Kosnik and Reif (2019) and Doktorova et al. (2020) built downstream risk and pathway-hypothesis applications on such integrations. Karmaus et al. (2016, 2017) identified and curated food-relevant chemicals in ToxCast. None of these studies asked, relationship by relationship, whether a ToxCast-active chemical--gene pair is more likely to carry a compatible curated CTD record (one describing the same kind of relationship, binding or activity), or how much of any agreement is explained by how much has been published about each chemical. To our knowledge, this is the first such comparison for FDA-listed food-use chemicals (PubMed and web searches, 27 November 2026). <!-- FLAG: priority claim ("first") rests on a single dated search; authors should confirm the search strategy is documented in the repository. --> Two things are therefore missing: a quantitative benchmark of relationship-level agreement between screening and curation, and an estimate of how much of any agreement reflects literature availability.

## 1.2 Conceptual framework

The study rests on the concept of concordance with attention adjustment. If a chemical acts on a gene, two independent processes should register the effect: an in vitro assay for that gene should detect activity (a direct, though imperfect, measurement of the interaction), and researchers studying the chemical should report the interaction, which CTD curators then record. Where both processes observe the same real effect, a ToxCast-active pair should carry a compatible CTD record more often than a not-active pair.

Curation, however, cannot record what has not been published: a chemical with little published research can have few curated records regardless of its true activity. Research attention (the volume of literature about a chemical, a gene, and the pair) is therefore a confounder that must be measured and adjusted for before disagreement between the two evidence types can be interpreted as biological disagreement rather than a coverage artifact. We operationalized this concept by comparing activity-stratified curation rates, decomposing associations into within-chemical and between-chemical components, and replacing CTD-derived attention measures with independent PubMed-based measures to avoid the circularity of using a database to predict itself.

## 1.3 Research question, hypothesis, and contributions

Our research question was: to what extent is ToxCast bioactivity associated with the presence of a compatible curated CTD chemical--gene record for FDA-listed food-use chemicals, within and between chemicals, after accounting for research attention, and, among screening-active pairs that lack a compatible record, how much of the gap is attributable to identifiable missing literature? <!-- FLAG: the gap analysis in Section 3.5 covers the 205 pairs with no CTD record of any kind, not all 219 active pairs lacking a *compatible* record (236 - 17). The research question as worded is broader than the analysis performed. -->

**Hypothesis.** Chemical--gene pairs exhibiting stronger ToxCast bioactivity will have a higher probability of a compatible curated CTD interaction record, after accounting for differences in chemical and gene coverage. Because coverage affects curation whatever the true activity (Section 1.2), the analysis adjusts for research attention measured independently of CTD.

The study is explicitly hypothesis-generating: ToxCast activity is not interpreted as proof of human toxicity, and the absence of a CTD record is not interpreted as evidence of safety.

The study makes three methodological contributions. First, it uses a relationship-level compatibility criterion that requires the CTD record to describe the same relationship type (binding or activity) as the assay, defined by dual human review (one reviewer blinded to the other's labels) with adjudication, rather than treating any chemical--gene co-occurrence as agreement. Second, the full analysis plan, including an association-blind feasibility rule with a descriptive fallback, was pre-specified in a dated, public decision log. Third, it provides a ranked list of screening-active but uncurated chemical--gene pairs for curators, and a scripted, checksum-verified pipeline that can be rerun as ToxCast and CTD evolve.

# 2. Methods

The methods follow the logic of the hypothesis: reliable chemical identity (Section 2.2), a valid gene-specific activity measure (2.3), a valid compatible-record outcome (2.4), and inference suited to the clustered, observational structure of the data (2.6--2.9). Analyses are labelled pre-specified, exploratory, or post hoc; the hierarchy is given in Section 2.6.

## 2.1 Study design and data sources

This was a computational observational study that integrated public data from four sources (Figure 1). Chemical lists came from three U.S. FDA inventories: Substances Added to Food (formerly EAFUS), the SCOGS inventory, and the Color Additives inventory (files downloaded 5 November 2026). Chemical identifiers came from EPA DSSTox via the FDAFOODSUBS list export (21 November 2026; Grulke et al., 2019). Bioactivity came from EPA ToxCast invitroDB v4.3 multiple-concentration activity calls (MC5--6; U.S. EPA, 2025). Curated human chemical--gene interactions came from a single dated CTD release (generation date 29 October 2026; Davis et al., 2025, 2026). Before any analysis, we logged each raw file's name, source-reported date, download date, and SHA-256 checksum (repository file docs/data_versions.csv). Assay identifiers (1,583 assay endpoint identifiers, aeids) were verified as consistent between the activity file and the annotation and target-mapping workbooks before integration.

![Figure 1. Study workflow. (A) The chemical population narrows from 3,885 FDA records to the 523 chemicals analyzed. (B) For each chemical--gene pair, ToxCast activity (active or not) is compared with whether CTD holds a record of the same relationship type, binding or activity. (C) The comparison is followed by permutation, bootstrap, sensitivity and validation checks, and a post hoc analysis with independent literature counts.](input/media/media/image1.png){width="5.8in"}

## 2.2 Chemical identity

We linked FDA records to DSSTox substances by exact CAS Registry Number (CAS) match. Only unique, check-digit-valid matches free of material flags were retained in the primary identity tier (Tier 1; 2,720 chemicals). Records with provisional support (Tier 2; 221) or that were named oils or complex materials (Tier 3) were excluded from the primary analysis and handled as sensitivity sets. Tier 1 substances were linked to CTD chemical identifiers (Medical Subject Headings [MeSH] identifiers) by exact CAS match. Unmatched chemicals were rescued by exact, case-normalized name or synonym match under rules fixed in advance (97 accepted of 133 candidates; no fuzzy matching). An AI assistant screened candidate name links; humans verified all flagged rows and random samples of unflagged rows (see Use of AI assistance and human verification).

Identity quality was verified by four converging checks: a dual-reviewer audit of 60 linked chemicals (0 errors; exact 95% CI 0--6.0%); a 50-chemical review against the live EPA CompTox Chemicals Dashboard; and automated PubChem and Dashboard lookups for 80 chemicals (70 confirmed; all unmatched cases were polymers, resins, oils, or mixtures, none mis-matched to a wrong compound; all 15 in the analysis population confirmed). <!-- FLAG: "four" checks are announced but three are listed (PubChem and Dashboard lookups may be counted separately). Authors to reconcile. --> The analysis population (523 chemicals with an accepted CTD link, at least one eligible ToxCast result, and no identity exclusion) was fixed before any activity--CTD comparison.

## 2.3 ToxCast activity

We classified endpoints before examining any CTD data. Category A endpoints were those measuring a specific, mapped human gene target (292 endpoints covering 198 genes, after a two-reviewer adjudicated review; reviewer agreement on 65 sampled endpoints 43/65, Cohen's κ = 0.49); broader or ambiguous endpoints were excluded. Each chemical--endpoint result was assigned active, inactive-evaluable, or inconclusive; missing results were never treated as inactive. The primary (strict) activity definition excluded actives near or above the chemical's cytotoxicity-burst region. Lenient and unfiltered activity definitions were pre-specified sensitivity analyses.

## 2.4 Compatible relationships (the outcome)

Each Category A assay was assigned to one of 19 assay classes. Two reviewers independently mapped each class to a CTD relationship category (binding or activity) as Primary (strictly compatible), Related, or excluded (agreement 18/19 classes, κ = 0.88); the one disagreement was adjudicated against endpoint documentation, and one reviewer's labels were made blind to the other's. A CTD record counted as the same relationship only if its type matched the assay class's relationship category. We refer to analyses restricted to Primary classes as the strict compatibility level, and to analyses that also include Related classes as the broader (Primary + Related) level, which was secondary and exploratory. The strict compatibility level and the strict activity definition (Section 2.3) are distinct; we name both explicitly wherever they appear.

## 2.5 Unit of analysis and measures

The unit of analysis was a chemical--gene--relationship observation. The activity measure was the family-balanced active proportion A: the unweighted mean, over assay families, of the proportion of evaluable endpoints that were active. For 2×2 comparisons, an observation was classed as active when A > 0. The outcome was 1 if a curated human CTD record of the same relationship type existed for the pair and 0 otherwise; a 0 therefore means that no compatible record was identified, not that no effect exists. Records with the right chemical and gene but a different relationship type were classed as identifier-only and reported separately.

## 2.6 Pre-specification and analysis hierarchy

We recorded the analysis plan and every later change, with dates, in a public decision log. A hierarchy of evidence was fixed in advance: (1) the strict-level descriptive comparison was the primary analysis; (2) the broader Primary + Related comparison was secondary; (3) mixed models were exploratory; and (4) attention and use-class analyses were post hoc. A pre-specified, association-blind feasibility rule stated that if there was too little outcome variation for a model, the strict-level analysis would be descriptive; the outcome of this rule is reported in Section 3.2. The comparisons, permutation null, sensitivity analyses, and validation checks described in Sections 2.7 and 2.8 were designed before any activity--CTD comparison was run. <!-- FLAG: "pre-specified" rests on dated decision-log entries; the project's own freeze tags were created after the fact in batches (per repository notes). Authors should state in the manuscript what evidence (commit dates) supports the timing claims. -->

## 2.7 Statistical analysis

*Comparison group and descriptive analysis.* All not-active observations served as the concurrent comparison group for active observations. We reported 2×2 tables of activity (A > 0) against curation, risk differences with chemical-clustered bootstrap 95% confidence intervals (CI), and Cohen's κ.

*Permutation null.* A restricted permutation null shuffled CTD labels across observations within each chemical (10,000 permutations; a companion test also stratified by relationship type). This removes gene-level agreement while preserving chemical-level structure and so serves as the randomization control for the gene-level hypothesis. We report permutation p values; we did not use Fisher exact p values because observations within a chemical are not independent.

*Bootstrap.* A chemical-clustered bootstrap (2,000 resamples, fixed seed) provided the confidence intervals for risk differences and AUC gains. <!-- FLAG: the draft says the bootstrap provided "all confidence intervals", but exact binomial CIs (Section 3.2, identity audit) and model-based CIs for odds ratios are also reported. Wording narrowed here; authors to confirm. -->

*Exploratory models.* At the Primary + Related level, we fitted logistic models with chemical and gene random intercepts (lme4; Bates et al., 2015), and each model also as a logistic regression with chemical-clustered standard errors. Activity was decomposed into within-chemical (observation A minus chemical mean A) and between-chemical (chemical mean A) components, with log endpoint count and relationship type as covariates. Extended models added CTD-derived literature volume and curated-gene counts. Odds ratios (OR) are per 0.10 increase in A.

## 2.8 Sensitivity analyses, replication, and validation

As an observational computational study, this work has no bench controls; the roles of controls and repeated trials were played by the internal comparisons, resampling, and checks described here and in Section 2.7, all designed before any activity--CTD comparison was run.

*Sensitivity analyses (pre-specified).* We repeated the primary comparison under perturbed definitions: three activity definitions (strict, lenient, unfiltered); chemicals with any curated record (S1); identifier-confirmed links only (S2); at least 2 evaluable endpoints; exclusion of compound CTD interactions; exclusion of FDA-regulatory-flagged chemicals; and inclusion of the Tier 2 sensitivity set.

*Family-level replication.* We re-estimated agreement within each assay family, with Benjamini--Hochberg (BH) adjustment for multiple testing.

*Validation checks.* We ran 11 internal computational checks, including a full rebuild of all endpoint states and observations from the raw files with zero mismatches (133,662 Tier 1 endpoint states; 12,151 observations). A graduate statistician independently re-ran the mixed-model and cross-validation code on a different R installation and reproduced the reported estimates, including both AUC gains.

*Blinding and independence.* One reviewer's assay-class compatibility labels were made blind to the other's; endpoint reviews were independent; and CTD data were not examined before endpoint classification and identity tiering were frozen.

## 2.9 Independent attention measures and predictive analysis (post hoc)

CTD-derived literature volume is partly circular (a chemical with no record scores zero). We therefore added a post hoc analysis that was time-stamped in the decision log before any counts were retrieved. Attention was measured independently of CTD from PubMed: chemical-name counts (title and abstract), gene-linked counts (NCBI gene2pubmed; Maglott et al., 2011), and pair-level co-mention counts, retrieved with the National Center for Biotechnology Information (NCBI) Entrez Programming Utilities (E-utilities) on 27 November 2026. Attention terms entered models as standardized log(1 + count).

We compared discrimination using grouped 10-fold cross-validation with folds assigned by chemical (generalization to new chemicals within the 183-gene panel, not to unseen genes), repeated across fold assignments; key quantities were also re-estimated with the cross-validation refitted inside each bootstrap resample. Chemical-cluster bootstrap intervals were used, and the key quantity was the gain in the area under the receiver operating characteristic curve (AUC) from adding activity to attention.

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
| Tier 1 chemicals with ToxCast invitroDB v4.3 hit-call data (MC5--6, Aug 2024) | 2,720 | 831 | 1,889 |
| Tier 1 chemicals with ≥1 eligible gene-specific (Category A) endpoint | 831 | 786 | 45 |
| Analysis population: eligible ToxCast result + accepted CTD link + no identity exclusion | 786 | 523 | 263 |

*The final analysis population (523 chemicals) is the set represented in both ToxCast and CTD after all identity safeguards; Tier 2 chemicals were analyzed separately as a sensitivity set. UVCB = substances of unknown or variable composition, complex reaction products, or biological materials.*

## 3.2 Agreement between screening activity and curated records

The pre-specified feasibility rule was triggered at the strict compatibility level: only 6 observations were CTD-positive, and only 3 chemicals and 3 genes exhibited both outcome values. No model was therefore estimated, and the strict level is descriptive by design. A compatible CTD record existed for 6 of 104 active observations (5.8%; exact 95% CI 2.1--12.1%) and for 0 of 350 not-active observations (exact 95% CI 0--1.0%); the risk difference was 0.058 (bootstrap 95% CI 0.000--0.127) and κ = 0.086 (Table 2; Figure 2). The within-chemical permutation test could not distinguish this from chance (p = 0.26; 3 informative chemicals), a result that reflects sample size as much as biology.

At the Primary + Related level (6,115 observations, 523 chemicals, 183 genes), a compatible record existed for 17 of 222 active observations (7.7%) versus 59 of 5,893 not-active observations (1.0%); the risk difference was 0.067 (0.033--0.115) and κ = 0.097 (Table 2). The within-chemical permutation p was 0.14 (0.074 when also stratified by relationship type), which suggests that much of the marginal difference reflects differences between chemicals rather than between genes within a chemical.

The difference was present for activity-type relationships (0.085, 0.030--0.132) but absent for binding (−0.009, −0.057 to 0.084), and was robust to all sensitivity analyses (Figure 3). <!-- FLAG: "robust to all sensitivity analyses" is stronger than the data support: at the strict level the primary interval touches zero (0.000--0.127), the binding-only and (in Figure 3) the >=2-endpoint estimates have intervals spanning zero, and the Primary + Related risk difference falls from 0.067 to 0.023 under the lenient definition (Table 2). --> Among assay families, only the Attagene inducible-reporter family remained significant after BH adjustment (17.4% vs 1.0%; BH-adjusted p = 0.0016); this result rests on small counts within one family.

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

Decomposition indicated that the broader-level association was carried by between-chemical variation (Table 3; Figure 4). Within a chemical, a gene with higher relative activity was not more likely to have a CTD record (OR 1.10 per 0.10 increase in A, 95% CI 0.97--1.23, mixed model; 1.04, 0.91--1.18, clustered logistic). Between chemicals, mean activity was positively associated with a record (OR 1.87, 1.48--2.37, mixed; 1.32, 1.20--1.45, clustered). CTD-derived literature volume was strongly associated with curation (OR 3.52 per SD in the binary-active model) and partly absorbed the between-chemical activity association (OR 1.39 with volume vs 1.87 without, mixed model), but this measure is circular by construction. <!-- FLAG: in the clustered logistic model the between-chemical OR falls from 1.32 to 0.96 (0.82--1.11) once CTD literature volume is added (Table 3, Model B), i.e., it is fully absorbed rather than "partly" absorbed. The text describes only the mixed-model change. --> Model estimates showed separation-like instability (very large gene random-effect variance; for example, in the binary-active model the OR was 3.64 in the mixed model vs 1.08 in the clustered model), so all model results are exploratory and the directions of effects are more trustworthy than their magnitudes.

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
| D: binary activity + volume | ToxCast-active (binary) | 3.64 (1.28--10.36) | 1.08 (0.30--3.85) |
| D: binary activity + volume | Literature volume (per SD) | 3.52 (2.44--5.08) | 2.02 (1.73--2.36) |

*The same table appears in the archived repository (release v1.0); the literature-volume OR of 3.19 (Model B) supersedes earlier internal drafts that cited 3.52 in this context.* <!-- FLAG: this note refers to "earlier internal drafts" and is not reader-facing; consider removing from the manuscript and keeping it in the repository changelog. -->

![Figure 4. Exploratory models of CTD representation. Odds ratios (95% CI, log scale) from mixed models (blue) and logistic models with chemical-clustered standard errors (orange). Within-chemical activity shows no clear association; the between-chemical association weakens once literature volume is included; literature volume has the strongest association. Model D uses binary activity; its estimates are unstable.](input/media/media/image4.png){width="5.6in"}

## 3.4 Independent attention and predictive contribution

We replaced the circular CTD-derived measure with independent PubMed attention measures (6,069 pairs with complete data; Table 4). Three results emerged. First, attention was strongly associated with curation: record rates rose from 1.0% with no co-mention to 7.2% with 1--4 papers and 14.3% with ≥5 papers (Figure 5A). Second, the between-chemical activity association persisted essentially unchanged with attention in the model (OR 1.84--1.90 vs 1.87 without), unlike with the circular measure, and the within-chemical OR stayed near 1 throughout (1.08, 0.96--1.21; Table 4). Third, in chemical-held-out cross-validation, activity plus attention reached an AUC of 0.730 versus 0.687 for attention alone (gain 0.043, 0.009--0.077; activity alone 0.710; Figure 5B). After adjustment for use class, the gain was similar in size (0.037) but its interval included zero (−0.003 to 0.078). By the pre-stated robustness rule, this chemical-level predictive contribution is therefore suggestive and exploratory, not firm. A bootstrap that accounted for refitting gave a wider interval (0.007--0.135) that still excluded zero, and a replication across 100 fold assignments showed that the point estimate, but not the interval, was stable.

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

*Unlike the CTD-derived volume measure (Table 3), independent attention did not shrink the between-chemical activity association. This is the key evidence that the association is not purely a literature-availability artifact.* <!-- FLAG: "key evidence" / "not purely an artifact" is strong given the acknowledged measurement error in the attention variables and residual confounding (Section 5, items 3 and 6). Consider "is consistent with". -->

![Figure 5. Independent literature attention and CTD records. (A) Share of Primary + Related observations with a compatible CTD record by the number of PubMed papers that are about the gene and mention the chemical (none, 1--4, ≥5). (B) Cross-validated AUC (folds assigned by chemical; 95% chemical-cluster bootstrap intervals) for predicting a CTD record from activity alone, independent attention alone, and both; adding activity to attention raised AUC by 0.043 (0.009--0.077).](input/media/media/image5.png){width="5.8in"}

## 3.5 The evidence-coverage gap and curation candidates

The central descriptive finding concerns the 87% of active pairs that had no CTD record for the pair. Of 236 ToxCast-active chemical--gene pairs (222 Primary + Related observations plus 14 additional strict-level pairs), 17 (7.2%) had a compatible CTD record, 14 (5.9%) had a record of only another relationship type, and 205 (86.9%) had no CTD record for the pair at all (Figure 6A). Of those 205, a direct PubMed title-and-abstract search found no chemical--gene co-mention for 154 (75%), 1--4 co-mentioning papers for 33 (16%), and ≥5 for 18 (9%) (Figure 6B). Because name-and-symbol searches miss synonyms, alternative gene names, and other terminology, the 75% is best read as an upper bound on the share with truly no literature. Conversely, about a quarter of uncurated active pairs were co-mentioned in the literature yet not curated as that relationship, which is directly actionable for curators.

We provide a ranked candidate list of 88 strict-level and 191 broader active pairs without any CTD record, led by curcumin (64 active genes without a CTD record), octyl gallate (18), and sodium lauryl sulfate (11) (Tables 5 and 6). The two counts overlap partly and are not additive. <!-- FLAG: sentence "not additive" is inferred by the writing agent from 222 - 17 - 14 = 191 and 191 + 14 = 205; authors to confirm. --> The list shows where evidence is thinnest; it is not a ranking of hazard.

![Figure 6. The evidence-coverage gap for ToxCast-active chemical--gene pairs among FDA-listed food-use chemicals. (A) Disposition of all 236 active pairs: compatible CTD record, record of another relationship type only, or no CTD record. (B) PubMed title-and-abstract co-mention status of the 205 pairs with no compatible CTD record.](input/media/media/image6.png){width="5.8in"}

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

**Table 6. Chemicals with the most ToxCast-active genes that have no CTD record. Counts are gene targets within this study's 198-gene panel; "no PubMed paper mentioning both" uses the direct title-and-abstract search.** <!-- FLAG: "198-gene panel" here vs "183-gene panel" in Section 2.9 and 183 genes in Section 3.2 (Primary + Related level). Authors to reconcile. -->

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

We found three principal results. First, there is a coverage gap. For FDA-listed food chemicals represented in both datasets, high-throughput screening activity and curated literature evidence overlapped weakly: 87% of screening-active chemical--gene pairs had no CTD record for the pair, and three-quarters of those showed no identifiable chemical--gene co-mention in PubMed titles and abstracts. Database silence therefore appears to track missing literature more than demonstrated absence of effect. <!-- FLAG: the draft's "Most database silence therefore tracks missing literature" is hedged here, but the 75% figure is itself described as an upper bound on "truly no literature" and is based on titles/abstracts only; "most ... tracks missing literature" is not directly supported. Also, the draft stated that 87% lacked a "compatible" record; 87% is the share with no record of any kind (about 93% lacked a compatible record). --> This is an observational statement about evidence, not about biology, but it bears directly on how curated databases are used in prioritization and risk communication.

Second, the association was at the chemical level, not gene-specific. Chemicals with more overall ToxCast activity tended to have more curated evidence, and this association survived adjustment for independent literature attention; within a chemical, however, the specific genes showing activity were no more likely to be curated. The within-chemical null is the least certain estimate in the study, and the design (58% of genes were measured by a single endpoint) limits what could be detected; it should not be read as proof that no gene-level relationship exists.

Third, attention was strongly associated with curation but did not account for the whole association. Pair-level co-mention was associated with a 14-fold higher record rate (1.0% vs 14.3%), making attention a strong correlate of which pairs were curated. <!-- FLAG: the draft called attention "the dominant driver" of curation, yet in Section 3.4 activity alone (AUC 0.710) outperformed attention alone (AUC 0.687). "Dominant" and causal "driver"/"explains" wording replaced with "strong correlate"; authors to check. --> The between-chemical activity association nevertheless persisted with independent attention measures, and activity added a small, suggestive cross-validated contribution beyond attention that was exploratory, model-dependent, and not robust by the pre-stated use-class rule. Overall screening activity may therefore flag chemicals worth a closer look, but it does not indicate which target to study.

Several limitations qualify these findings; they are set out in Section 5.

## 4.2 Relation to the research question

Against the research question (is ToxCast bioactivity associated with compatible CTD records, within and between chemicals, after accounting for attention?), the data give a graded answer. At the gene level, within chemicals, we found no detectable association (within-chemical OR 1.10, 95% CI 0.97--1.23; strict-level risk difference 0.058 with an interval reaching zero and only three informative chemicals). At the chemical level, we found a modest association in observational data (between-chemical OR 1.32--1.87). This association persisted under independent attention adjustment (OR 1.84--1.90), and activity added a small cross-validated AUC gain (0.043, 0.009--0.077) that did not meet the pre-stated robustness rule after use-class adjustment. The hypothesis as stated was therefore not confirmed at the gene level and was supported only exploratorily at the chemical level. This graded result localizes where the two evidence types do and do not inform each other.

For the second part of the research question (how much of the coverage gap is attributable to identifiable missing literature), 75% of uncurated active pairs had no identifiable co-mention (an upper bound, given the search limitations) and 25% were co-mentioned but not curated as that relationship. The gap therefore appears to be largely a literature-availability gap, with a substantial secondary curation gap for the co-mentioned quarter. <!-- FLAG: "largely/primarily a literature-availability gap" is difficult to reconcile with describing 75% as an upper bound on the no-literature share (a title/abstract name search can only overstate it). Authors to consider a more cautious statement. -->

## 4.3 Implications

Curated databases are widely used to prioritize chemicals and to judge whether an effect is known. Our results indicate that the absence of a curated record should not be interpreted as evidence of no effect or of safety: for most uncurated active pairs, we identified no literature that could be curated. The ranked candidate list (88 strict, 191 broader pairs) offers curators and researchers a concrete, reusable work queue, and the pipeline provides a documented way to repeat the comparison as ToxCast and CTD evolve. Curators could treat "no identifiable literature co-mention" and "literature co-mention without a matching curated record" as separate triage categories: the first calls for primary research, the second for curation.

## 4.4 Future directions

The comparison can be rerun as new ToxCast and CTD releases appear (the pipeline is scripted and version-pinned). Adding assays per gene would strengthen the gene-level test, and the co-mentioned-but-uncurated quarter of the gap list offers curators a near-term, tractable target. Future work could also apply the same attention-adjusted concordance framework to other curated resources (for example, drug-target databases) and to disease annotations.

# 5. Limitations

Several limitations qualify the findings.

1. **Assay coverage and classification.** Endpoint-level reviewer agreement was moderate (κ = 0.49). Because 115 of 198 genes are measured by a single endpoint, gene-level activity cannot be separated from assay-specific artifact for most genes, and the gene-level null is correspondingly weak evidence.
2. **Model stability.** Exploratory mixed models showed separation-like behavior (large gene random-effect variance), and some estimates diverged between model classes. All inferential results beyond the strict-level description are exploratory or post hoc, and the within-chemical OR (about 1.1, interval including 1) is the least certain estimate.
3. **Attention measurement.** PubMed name queries miss synonyms and match generic terms, so attention was measured with error. The resulting residual confounding could make activity look more informative than it is. CTD curates from the same literature, so an association between attention and a record is expected, and only the activity increment is informative.
4. **AUC uncertainty.** The intervals come from bootstrapping pooled out-of-fold predictions without refitting variation, and they were sensitive to fold assignment in one check. The 0.043 gain should be treated as suggestive.
5. **Population selection.** The 523 analyzed chemicals (13.5% of CAS-bearing FDA records) are the better-characterized subset present in both datasets, and results should not be generalized to the full food-use inventory.
6. **Confounding.** The chemical-level association may reflect unmeasured properties (promiscuity, chemical class, exposure, or toxicity that attracts both screening and research). A crude use-class adjustment left it essentially unchanged but is not a strong test.
7. **Scope.** ToxCast measures in vitro bioactivity, not human toxicity or exposure, and the PubMed co-mention search is limited to titles, abstracts, chemical names, and gene symbols.
8. **Multiplicity.** Many exploratory analyses were run; only the strict-level descriptive analysis was pre-specified as primary.

# 6. Conclusion

For FDA-listed food-use chemicals represented in both datasets, screening evidence and curated literature evidence overlapped only weakly. The overlap that did exist was associated with chemical-level screening activity and with literature availability, not with gene-specific agreement. Because three-quarters of uncurated active pairs lacked even an identifiable chemical--gene co-mention in titles and abstracts, a missing curated record is best understood as missing evidence, not as evidence of absence. We provide a reproducible benchmark, an attention-adjusted analysis, and a ranked list of screening-active pairs for curation and follow-up. These results indicate where to look next; they are not evidence of harm.

# Research interpretation statement

This study evaluates agreement between experimental screening evidence and curated literature evidence. Neither a ToxCast hit nor the absence of a CTD interaction record independently establishes human toxicity or safety.

# Data and code availability

Raw data are public (U.S. FDA; U.S. EPA ToxCast/DSSTox; CTD) and are not redistributed; every file's version, download date, and SHA-256 checksum are recorded (repository docs/data_versions.csv). Analysis code (Python and R), derived tables, the dated decision log, pinned dependencies, and rebuild instructions are public at https://github.com/chloeli8350/signal-vs-record; results correspond to release v1.0 (Zenodo DOI 10.5281/zenodo.24667058). Every estimate in this paper traces to saved results and the archived code release.

# Use of AI assistance and human verification

We used an AI assistant to help draft and run analysis scripts, figures, and tables; to screen identity-link candidates under human verification protocols; to run automated lookup scripts; and to draft initial text. The research question, hypothesis, reviews, adjudications, and final content decisions were ours. Every AI-assisted step is logged with dates in the repository (docs/AI_USAGE.md). <!-- FLAG: draft says steps are logged "in the repository decision log (docs/AI_USAGE.md)"; docs/AI_USAGE.md and docs/decision_log.md are different files. Authors to confirm where the log lives. Also: the AI tool and version are not named, and the disclosure does not say whether AI was used in preparing this manuscript revision. --> Human verification comprised: dual independent reviews of all 65 sampled endpoints and all 19 assay-class labels (one blinded, with adjudication); an independent dual review of a 60-chemical identity audit; human verification of every AI-flagged identity row plus random samples of unflagged rows; and an independent re-run of model and cross-validation code by a graduate statistician.

# Author contributions

The study was designed and executed by the two authors, with mentorship from Dr. Jayasundara and without laboratory or institutional data-science support beyond the independent statistical replication described in Section 2.8. [AUTHORS TO COMPLETE: individual contribution of each author, for example as CRediT roles.]

# Acknowledgments

We thank Dr. Jayasundara for mentorship and a graduate student in statistics at the University of North Carolina at Chapel Hill for independently re-running the model and cross-validation code. We used only publicly available data from the U.S. FDA, U.S. EPA (ToxCast and DSSTox), NCBI, and the Comparative Toxicogenomics Database.

# References

Arowolo, O., and A. Suvorov. 2024. "Underexplored Molecular Mechanisms of Toxicity." Journal of Xenobiotics 14(3): 939--949. https://doi.org/10.3390/jox14030052.

Bates, D., M. Mächler, B. Bolker, and S. Walker. 2015. "Fitting Linear Mixed-Effects Models Using lme4." Journal of Statistical Software 67(1): 1--48. https://doi.org/10.18637/jss.v067.i01.

Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, M. Strong, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. Mattingly. 2025. "Comparative Toxicogenomics Database's 20th Anniversary: Update 2025." Nucleic Acids Research 53(D1): D1328--D1334. https://doi.org/10.1093/nar/gkae883.

Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. Mattingly. 2026. "Comparative Toxicogenomics Database: Update 2027." Nucleic Acids Research. https://doi.org/10.1093/nar/gkag1041.

Doktorova, T. Y., N. O. Oki, T. Mohorič, T. E. Exner, and B. Hardy. 2020. "A Semi-Automated Workflow for Adverse Outcome Pathway Hypothesis Generation." Regulatory Toxicology and Pharmacology 114: 104652. https://doi.org/10.1016/j.yrtph.2020.104652.

Filer, D. L., P. Kothiya, R. W. Setzer, R. S. Judson, and M. T. Martin. 2017. "Tcpl: The ToxCast Pipeline for High-Throughput Screening Data." Bioinformatics 33(4): 618--620. https://doi.org/10.1093/bioinformatics/btw680.

Grulke, C. M., A. J. Williams, I. Thillanadarajah, and A. M. Richard. 2019. "EPA's DSSTox Database: History of Development of a Curated Chemistry Resource Supporting Computational Toxicology Research." Computational Toxicology 12: 100096. https://doi.org/10.1016/j.comtox.2019.100096.

Hu, B., E. Gifford, H. Wang, W. Bailey, and T. Johnson. 2015. "Analysis of the ToxCast Chemical-Assay Space Using the Comparative Toxicogenomics Database." Chemical Research in Toxicology 28(11): 2210--2223. https://doi.org/10.1021/acs.chemrestox.5b00369.

Karmaus, A. L., D. L. Filer, M. T. Martin, and K. A. Houck. 2016. "Evaluation of Food-Relevant Chemicals in the ToxCast High-Throughput Screening Program." Food and Chemical Toxicology 92: 188--196. https://doi.org/10.1016/j.fct.2016.04.012.

Karmaus, A. L., T. D. Trautman, M. Krishan, D. L. Filer, and L. A. Fix. 2017. "Curation of Food-Relevant Chemicals in ToxCast." Food and Chemical Toxicology 103: 174--182. https://doi.org/10.1016/j.fct.2017.03.006.

Kosnik, M. B., A. Planchart, S. W. Marvel, D. M. Reif, and C. J. Mattingly. 2019. "Integration of Curated and High-Throughput Screening Data to Elucidate Environmental Influences on Disease Pathways." Computational Toxicology 12: 100094. https://doi.org/10.1016/j.comtox.2019.100094.

Kosnik, M. B., and D. M. Reif. 2019. "Determination of Chemical-Disease Risk Values to Prioritize Connections Between Environmental Factors, Genetic Variants, and Human Diseases." Toxicology and Applied Pharmacology 379: 114674. https://doi.org/10.1016/j.taap.2019.114674.

Maglott, D., J. Ostell, K. D. Pruitt, and T. Tatusova. 2011. "Entrez Gene: Gene-Centered Information at NCBI." Nucleic Acids Research 39(suppl_1): D52--D57. https://doi.org/10.1093/nar/gkq1237.

National Center for Biotechnology Information. 2010. Entrez Programming Utilities Help. https://www.ncbi.nlm.nih.gov/books/NBK25501/.

Oki, N. O., and S. W. Edwards. 2016. "An Integrative Data Mining Approach to Identifying Adverse Outcome Pathway Signatures." Toxicology 350--352: 49--61. https://doi.org/10.1016/j.tox.2016.04.004.

R Core Team. 2024. R: A Language and Environment for Statistical Computing. Vienna: R Foundation for Statistical Computing. https://www.R-project.org/.

Richard, A. M., R. S. Judson, K. A. Houck, et al. 2016. "ToxCast Chemical Landscape: Paving the Road to 21st Century Toxicology." Chemical Research in Toxicology 29(8): 1225--1251. https://doi.org/10.1021/acs.chemrestox.6b00135.

U.S. Environmental Protection Agency. 2025. "ToxCast Invitrodb Version 4.3." https://doi.org/10.23645/epacomptox.6062623.v14.

U.S. Food and Drug Administration. 2026. "Substances Added to Food (Formerly EAFUS)." https://www.hfpappexternal.fda.gov/scripts/fdcc/index.cfm?set=FoodSubstances.
