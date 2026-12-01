**Do High-Throughput Screening Hits Agree With Curated Literature?**

***A coverage-aware comparison of EPA ToxCast bioactivity and the Comparative Toxicogenomics Database for FDA-listed food-use chemicals***

Chloe Li (presenting author) and Vivek Mav

Green Level High School, Cary, North Carolina, USA

Mentor: Dr. Jayasundara

Corresponding analysis repository: https://github.com/chloeli8350/signal-vs-record (release v1.0, archived at Zenodo, DOI 10.5281/zenodo.24667058)

# **Abstract**

Regulators, researchers, and the public increasingly rely on curated databases such as the Comparative Toxicogenomics Database (CTD) to decide whether a chemical\'s effect on a gene is "known." For many food-use chemicals listed by the U.S. Food and Drug Administration (FDA), published research is sparse, so a missing curated record may reflect missing literature rather than absence of effect. We conducted the first relationship-level benchmark of agreement between two widely used evidence types --- high-throughput in vitro screening (U.S. Environmental Protection Agency (EPA) ToxCast) and curated literature (CTD) --- for FDA-listed food-use chemicals, and quantified how much of the agreement is explained by research attention. From three FDA inventories (3,885 CAS Registry Number-bearing records), 523 chemicals were represented in both ToxCast (invitroDB v4.3) and CTD (October 2026 release), yielding 6,115 chemical--gene--relationship observations. Activity was restricted to assays measuring a single mapped human gene and filtered for cytotoxicity; agreement required a CTD record of the same relationship type (binding or activity). Inference used within-chemical permutation and chemical-clustered bootstrap under a pre-specified analysis plan with a pre-specified descriptive fallback.

Agreement was weak. At the strictest compatibility level, 6 of 104 active observations had a compatible CTD record versus 0 of 350 not-active (risk difference 0.058, 95% CI 0.000--0.127); only three chemicals were informative, so this level is descriptive. At the broader level, active observations were more likely to be curated (17/222 vs 59/5,893; risk difference 0.067, 0.033--0.115). The association was chemical-level, not gene-specific: within-chemical activity was not associated with a record (OR 1.10 per 0.10 activity, 0.97--1.23), while between-chemical activity was (OR 1.32--1.87 across models) and persisted with independent attention measures. Adding activity to attention improved chemical-held-out cross-validated AUC from 0.687 to 0.730 (gain 0.043, 0.009--0.077), a suggestive exploratory result. The central finding is an evidence-coverage gap: 87% of active pairs lacked a compatible CTD record, and 75% of those had no identifiable chemical--gene co-mention in PubMed titles and abstracts --- indicating that database silence tracks missing literature, not demonstrated absence of effect. We provide a ranked list of 88 strict and 191 broader screening-active pairs as concrete candidates for curation, with a fully reproducible, decision-logged pipeline.

# **1. Introduction**

## **1.1 The present situation and the missing knowledge**

Food-use chemicals are judged by two very different kinds of evidence that are rarely compared directly. The U.S. Environmental Protection Agency\'s (EPA) ToxCast program uses high-throughput in vitro assays to characterize chemical interactions with biological targets (Richard et al., 2016; Filer et al., 2017). The Comparative Toxicogenomics Database (CTD) provides curated chemical--gene interaction records extracted from the published literature (Davis et al., 2025, 2026). Both resources are heavily used: ToxCast activity informs chemical prioritization and the development of new approach methods, and CTD records feed prioritization, predictive model training, and judgments about whether a chemical\'s effect on a target is "known."

That final use is the motivation for this study. Many food chemicals have had limited toxicological evaluation (Karmaus et al., 2016), and for them a missing database record is easily --- and dangerously --- read as reassurance. Yet prior work shows that research attention is highly concentrated: a small set of well-studied genes accounts for a large share of chemical--gene literature (Arowolo and Suvorov, 2024). If the absence of a curated record mostly tracks the absence of published research, it is a poor proxy for safety, and screening data may actually show where evidence is most needed. Any rigorous comparison of screening and curation must therefore model research attention rather than merely note it as a limitation.

Prior work has combined these resources for other purposes. Hu et al. (2015) related ToxCast chemicals to CTD disease annotations; Oki and Edwards (2016) mined ToxCast assay targets against CTD disease data; Kosnik et al. (2019) integrated Tox21/ToxCast screening data with CTD curated data, describing overlap and coverage for 3,237 shared chemicals and 285 genes; and Kosnik and Reif (2019) and Doktorova et al. (2020) built downstream risk and pathway-hypothesis applications on such integrations. Karmaus et al. (2016, 2017) identified and curated food-relevant chemicals in ToxCast. What none of these studies did is ask, relationship by relationship, whether a ToxCast-active chemical--gene pair is more likely to carry a compatible curated CTD record --- one describing the same kind of relationship (binding or activity) --- and how much of any agreement is explained by how much has been published about each chemical. To our knowledge this is the first such comparison for FDA-listed food-use chemicals (PubMed and web searches, 27 November 2026). The missing knowledge is thus twofold: a quantitative benchmark of relationship-level agreement between screening and curation, and a quantified estimate of how much of any agreement is an artifact of literature availability.

## **1.2 The scientific concept of the research**

The scientific concept is concordance with attention adjustment. If a chemical genuinely acts on a gene, two independent processes should register it: an in vitro assay for that gene should detect activity, and researchers studying the chemical should report the interaction, which CTD curators then record. Where both processes observe the same real effect, a ToxCast-active pair should carry a compatible CTD record more often than a not-active pair. However, curation cannot record what has never been published: a chemical with little published research can have few curated records regardless of its true activity. Research attention --- the volume of literature about a chemical, a gene, and the pair --- is therefore a confounder that must be measured and adjusted for before any disagreement between the two evidence types can be interpreted as biological disagreement rather than a coverage artifact. This study operationalizes that concept by comparing activity-stratified curation rates, decomposing associations into within-chemical and between-chemical components, and replacing CTD-derived attention measures with independent PubMed-based measures to break the circularity of using a database to predict itself.

## **1.3 Innovation and independence**

This study was designed and executed independently by two high-school researchers, with mentorship but without any laboratory or institutional data-science support beyond an independent statistical replication. Its innovation is threefold. First, it introduces a relationship-level compatibility criterion --- requiring the CTD record to describe the same relationship type (binding or activity) as the assay --- defined by blinded dual human review with adjudication, rather than treating any co-occurrence of chemical and gene as agreement. Second, it pre-specified the full analysis plan, including an association-blind feasibility rule with a descriptive fallback, in a dated public decision log, an unusual level of inferential discipline for a study of this kind. Third, it delivers an applied, reusable product: a ranked list of screening-active but uncurated chemical--gene pairs that curators can act on directly, together with a fully scripted, checksum-verified pipeline that any group can rerun as ToxCast and CTD evolve. All raw data are public; every estimate in this paper traces to saved results and an archived code release.

## **1.4 Research question, hypothesis, and rationale**

Research question: to what extent is ToxCast bioactivity associated with the presence of a compatible curated CTD chemical--gene record for FDA-listed food-use chemicals, within and between chemicals, after accounting for research attention --- and among screening-active pairs that lack a compatible record, how much of the gap is attributable to identifiable missing literature?

**Hypothesis: chemical--gene pairs exhibiting stronger ToxCast bioactivity will have a higher probability of a compatible curated CTD interaction record, after accounting for differences in chemical and gene coverage.**

Logical rationale: if a chemical truly acts on a gene, a screening assay for that gene is more likely to detect it (the assay is a direct, though imperfect, measurement of the interaction), and researchers who study the chemical are more likely to report it, which CTD curators then record. Agreement is therefore expected when both sources observe the same real effect. Agreement should also depend on how much each chemical has been studied, because a chemical with little published research cannot have many curated records whatever its true activity; the hypothesis therefore conditions on coverage and the analysis adjusts for research attention measured independently of CTD.

The study is explicitly hypothesis-generating: ToxCast activity is not interpreted as proof of human toxicity, and the absence of a CTD record is never interpreted as evidence of safety.

# **2. Methodology**

Every methodological choice below maps directly onto one element of the hypothesis: reliable chemical identity (2.2), a valid gene-specific activity measure (2.3), a valid compatible-record outcome (2.4), and inference designed for the clustered, observational structure of the data (2.5--2.8).

## **2.1 Study design and data sources**

The study uses a computational observational design integrating four public resources: three U.S. FDA inventories --- Substances Added to Food (formerly EAFUS), the SCOGS inventory, and the Color Additives inventory (files downloaded 5 November 2026) --- EPA DSSTox identifiers via the FDAFOODSUBS list export (21 November 2026; Grulke et al., 2019), EPA ToxCast invitroDB v4.3 multiple-concentration activity calls (MC5--6; U.S. EPA, 2025), and curated human chemical--gene interactions from a single dated CTD release (generation date 29 October 2026; Davis et al., 2025, 2026). Provenance was recorded at checksum level: every raw file\'s name, source-reported date, download date, and SHA-256 checksum was logged before any analysis (repository file docs/data_versions.csv). Assay identifiers (1,583 aeids) were verified consistent between the activity file and the annotation and target-mapping workbooks before integration. Figure 1 summarizes the workflow.

![](media/media/image1.png){width="5.8in" height="3.5099136045494315in"}

*Figure 1. Study workflow. (A) The chemical population narrows from 3,885 FDA records to the 523 chemicals analyzed. (B) For each chemical--gene pair, ToxCast activity (active or not) is compared with whether CTD holds a record of the same relationship type, binding or activity. (C) The comparison is followed by permutation, bootstrap, sensitivity and validation checks, and a post hoc analysis with independent literature counts.*

## **2.2 Chemical identity**

FDA records were linked to DSSTox substances by exact CAS Registry Number match; only unique, check-digit-valid matches free of material flags were retained as the primary identity tier (Tier 1; 2,720 chemicals). Records with provisional support (Tier 2, 221) or that were named oils/complex materials (Tier 3) were excluded from the primary analysis and handled as sensitivity sets. Tier 1 substances were linked to CTD chemical identifiers (Medical Subject Headings, MeSH, identifiers) by exact CAS match; unmatched chemicals were rescued by exact, case-normalized name or synonym match under rules fixed in advance (97 accepted of 133 candidates; no fuzzy matching). Identity quality was verified by four converging checks: a dual-reviewer audit of 60 linked chemicals (0 errors; exact 95% CI 0--6.0%); a 50-chemical review against the live EPA CompTox Chemicals Dashboard; and automated PubChem and Dashboard lookups for 80 chemicals (70 confirmed; all unmatched cases were polymers, resins, oils, or mixtures, none mis-matched to a wrong compound; all 15 in the analysis population confirmed). An AI assistant screened candidate name links with human verification of all flagged rows and random samples of unflagged rows, as detailed in Section 5. The analysis population --- 523 chemicals with an accepted CTD link, at least one eligible ToxCast result, and no identity exclusion --- was fixed before any activity--CTD comparison.

## **2.3 Measuring ToxCast activity**

Endpoints were classified before any CTD data were examined. Category A endpoints measure a specific, mapped human gene target (292 endpoints covering 198 genes after a two-reviewer adjudicated review, agreement 43/65, Cohen\'s κ = 0.49); broader or ambiguous endpoints were excluded. Each chemical--endpoint result was assigned active, inactive-evaluable, or inconclusive; missing was never treated as inactive. A primary (strict) activity definition excluded actives near or above the chemical\'s cytotoxicity-burst region, with lenient and unfiltered definitions as pre-specified sensitivity analyses.

## **2.4 Defining compatible relationships (the outcome)**

Each Category A assay was assigned to one of 19 assay classes, which two reviewers independently mapped to CTD relationship categories (binding or activity) as Primary (strictly compatible), Related, or excluded (18/19 agreement, κ = 0.88; the one disagreement adjudicated against endpoint documentation, with one reviewer labeling blind). A CTD record counted as the same relationship only if its type matched the assay class\'s relationship category. Analyses at Primary-only compatibility are strict; adding Related classes gives the broader Primary + Related level, which is secondary/exploratory.

## **2.5 Analytical unit and measures**

The unit was a chemical--gene--relationship observation. The activity measure was the family-balanced active proportion A (unweighted mean over assay families of the proportion of evaluable endpoints active). The outcome was 1 if a curated human CTD record of the same relationship type existed for the pair, else 0; a 0 means no compatible record identified, not no effect. Records with the right chemical and gene but a different relationship type were counted as identifier-only and reported separately.

## **2.6 Controls and repeated trials**

As an observational computational study, this experiment has no bench controls; their roles are played by a pre-specified system of internal comparisons and repeated resampling, designed before any activity--CTD comparison was run:

\(i\) Comparison group: all not-active observations serve as the concurrent control group for active observations.

\(ii\) Randomization control: a restricted permutation null shuffled CTD labels across observations within each chemical (10,000 permutations; a companion test also stratified by relationship type), destroying gene-level agreement while preserving chemical-level structure --- the analog of a randomized control for the gene-level hypothesis.

\(iii\) Repeated trials: a chemical-clustered bootstrap (2,000 resamples, fixed seed) provided all confidence intervals, and grouped 10-fold cross-validation with folds assigned by chemical (repeated across fold assignments; key quantities also re-estimated with the cross-validation refitted inside each bootstrap resample) provided repeated out-of-sample trials for predictive analyses.

\(iv\) Pre-specified sensitivity analyses (repeated runs under perturbed definitions): three activity definitions (strict, lenient, unfiltered); chemicals with any curated record (S1); identifier-confirmed links only (S2); ≥2 evaluable endpoints; exclusion of compound CTD interactions; exclusion of FDA-regulatory-flagged chemicals; inclusion of the Tier 2 sensitivity set.

\(v\) Family-level replication: agreement was re-estimated within each assay family with Benjamini--Hochberg adjustment.

\(vi\) Validation checks: 11 internal computational checks, including a full rebuild of all endpoint states and observations from the raw files with zero mismatches (133,662 Tier 1 endpoint states; 12,151 observations); and an independent re-run of the mixed-model and cross-validation code by a graduate statistician on a different R installation, which reproduced the reported estimates including both AUC gains.

\(vii\) Blinding: one reviewer\'s assay-class compatibility labels were made blind to the other\'s; endpoint reviews were independent; CTD data were not examined before endpoint classification and identity tiering were frozen.

## **2.7 Planned data analysis**

The analysis plan and every later change were recorded with dates in a public decision log. A hierarchy of evidence was fixed in advance: (1) the strict-level descriptive comparison was the primary analysis; (2) the broader Primary + Related comparison was secondary; (3) mixed models were exploratory; (4) attention and use-class analyses were post hoc. A pre-specified association-blind feasibility rule stated that if too little outcome variation existed for a model, the strict-level analysis would be descriptive; the rule triggered (6 CTD-positive observations; 3 chemicals with both outcomes at strict level), so the strict-level analysis is descriptive by design and the strict-level mixed model was never fitted.

Descriptive analysis reported 2×2 tables of activity (A \> 0) against curation, risk differences with chemical-clustered bootstrap 95% confidence intervals (CI), Cohen\'s κ, and the restricted permutation tests (permutation p values; Fisher exact p values were not used because observations within a chemical are not independent).

Exploratory models: at the Primary + Related level we fitted logistic models with chemical and gene random intercepts (lme4; Bates et al., 2015), each also as logistic regression with chemical-clustered standard errors, decomposing activity into within-chemical (observation A minus chemical mean A) and between-chemical (chemical mean A) components, with log endpoint count and relationship type; extended models added CTD-derived literature volume and curated-gene counts. Odds ratios (OR) are per 0.10 increase in A.

## **2.8 Independent attention measures and predictive analysis (pre-registered post hoc)**

Because CTD-derived literature volume is partly circular (a chemical with no record scores zero), a further analysis was time-stamped in the decision log before any counts were retrieved: attention measured independently of CTD from PubMed --- chemical-name counts (title/abstract), gene-linked counts (NCBI gene2pubmed; Maglott et al., 2011), and pair-level co-mention counts --- retrieved via NCBI E-utilities on 27 November 2026. Discrimination was compared by grouped 10-fold cross-validation with folds assigned by chemical (generalization to new chemicals within the 183-gene panel, not to unseen genes), with chemical-cluster bootstrap intervals; the key quantity was the AUC gain from adding activity to attention. A further time-stamped post hoc analysis added a three-level use class from FDA technical-effect text, with a rule written in advance that robustness required the mixed-model between-chemical OR to exclude 1 and the AUC-gain interval to exclude 0. We also searched PubMed titles and abstracts directly for each active-but-uncurated pair to split the evidence gap into "no identifiable co-mention" and "co-mentioned but not curated as this relationship."

# **3. Results**

Results are presented in the order in which they test the hypothesis: first the study population (3.1), then agreement between activity and curation at both compatibility levels (3.2), then where the association lives (3.3), then the independent-attention and predictive analyses (3.4), and finally the evidence-coverage gap and curation candidates (3.5).

## **3.1 Study population**

Of 3,885 CAS-bearing records across the three FDA inventories (3,495 unique CAS numbers), 2,720 chemicals formed the Tier 1 identity set, of which 786 had at least one eligible Category A ToxCast result and 705 an accepted CTD link. The analysis population was 523 chemicals --- 13.5% of the CAS-bearing FDA records, deliberately limited to chemicals represented in both datasets --- of which 250 (47.8%) had at least one curated human gene interaction in CTD (Table 1, Figure 1A). These chemicals are better characterized than the inventory as a whole; findings should not be generalized to the full FDA food-use inventory.

**Table 1. Chemical identity and data-representation funnel from FDA source records to the analysis population.**

  ------------------------------------------------------------------------------------------------------------------------------------------------
  **Stage**                                                                                  **In**            **Retained**      **Excluded**
  ------------------------------------------------------------------------------------------ ----------------- ----------------- -----------------
  FDA source records carrying a CAS number                                                   3,885             3,885             0

  Collapse to unique CAS numbers                                                             3,885             3,495             390

  Match to a single DSSTox record (exact CAS)                                                3,495             3,441             54

  Exclude unresolved / source-qualifier identities                                           3,441             3,373             68

  Exclude complex materials (UVCBs: oils, extracts, gums, polymers, proteins)                3,373             2,941             432

  Split into identity tiers (Tier 1 primary; Tier 2 kept for sensitivity analysis)           2,941             2,720             221 to Tier 2

  FDA regulatory-status flag (23 flagged chemicals kept in primary analysis)                 2,720             2,720             0

  Tier 1 chemicals with ToxCast invitroDB v4.3 hit-call data (MC5--6, Aug 2024)              2,720             831               1,889

  Tier 1 chemicals with ≥1 eligible gene-specific (Category A) endpoint                      831               786               45

  Analysis population: eligible ToxCast result + accepted CTD link + no identity exclusion   786               523               263
  ------------------------------------------------------------------------------------------------------------------------------------------------

*The final analysis population (523 chemicals) is the set represented in both ToxCast and CTD after all identity safeguards; Tier 2 chemicals were analyzed separately as a sensitivity set.*

## **3.2 Agreement between screening activity and curated records**

The pre-specified feasibility check showed that at the strict level only 3 chemicals and 3 genes exhibited both outcome values, so no model was estimated and the strict level is descriptive by design. At the strict level, a compatible CTD record existed for 6 of 104 active observations (5.8%; exact 95% CI 2.1--12.1%) and for 0 of 350 not-active observations (exact 95% CI 0--1.0%); risk difference 0.058 (bootstrap 95% CI 0.000--0.127); κ = 0.086. The within-chemical permutation test could not distinguish this from chance (p = 0.26, 3 informative chemicals) --- a statement about sample size as much as biology --- so this level remains descriptive. At the Primary + Related level (6,115 observations, 523 chemicals, 183 genes), a compatible record existed for 17 of 222 active observations (7.7%) versus 59 of 5,893 not-active (1.0%); risk difference 0.067 (0.033--0.115); κ = 0.097 (Table 2). The within-chemical permutation p was 0.14 (0.074 when also stratified by relationship), indicating that much of the marginal difference reflects differences between chemicals rather than between genes within a chemical. The difference was present for activity-type relationships (0.085, 0.030--0.132) but absent for binding (−0.009, −0.057 to 0.084), and was robust to all sensitivity analyses (Figure 4). Among assay families, only the Attagene inducible-reporter family remained significant after BH adjustment (17.4% vs 1.0%; BH-adjusted p = 0.0016), resting on small counts within one family.

**Table 2. Agreement between ToxCast activity and a compatible CTD record, by compatibility level and activity definition. Cells show observations with a compatible CTD record over all observations in the group; CI = chemical-clustered bootstrap confidence interval; κ = Cohen\'s kappa (agreement beyond chance: 0 = none, 1 = perfect).**

  --------------------------------------------------------------------------------------------------------------------------------------------------------------
  **Level**           **Activity definition**   **Obs.**   **CTD record, active**   **CTD record, not active**   **Risk difference (95% CI)**   **Cohen\'s κ**
  ------------------- ------------------------- ---------- ------------------------ ---------------------------- ------------------------------ ----------------
  Strict              strict                    454        6 / 104                  0 / 350                      0.058 (0.000--0.127)           0.09

  Strict              lenient                   533        7 / 183                  0 / 350                      0.038 (0.007--0.068)           0.05

  Strict              unfiltered                605        9 / 255                  0 / 350                      0.035 (0.004--0.071)           0.04

  Primary + Related   strict                    6,115      17 / 222                 59 / 5,893                   0.067 (0.033--0.115)           0.10

  Primary + Related   lenient                   6,867      33 / 1,001               59 / 5,866                   0.023 (0.010--0.036)           0.04

  Primary + Related   unfiltered                7,213      50 / 1,360               58 / 5,853                   0.027 (0.013--0.042)           0.04
  --------------------------------------------------------------------------------------------------------------------------------------------------------------

*The strict row is the primary, pre-specified analysis and is descriptive by the pre-specified feasibility rule; broader rows are secondary/exploratory.*

![](media/media/image2.png){width="5.8in" height="3.1068744531933508in"}

*Figure 2. Most ToxCast-active chemical--gene observations have no compatible CTD record. Share of observations with a CTD record for the same relationship (blue), a CTD record for the pair but a different relationship only (orange), or no CTD record for the pair (grey), for active and not-active observations at the strict level (n = 104 and 350) and the Primary + Related level (n = 222 and 5,893).*

![](media/media/image3.png){width="5.2in" height="4.648044619422572in"}

*Figure 4. Risk difference (active minus not-active) in having a compatible CTD record, with sensitivity analyses. Points are risk differences with 95% chemical-clustered bootstrap confidence intervals at the strict level (top, descriptive) and the Primary + Related level (bottom, exploratory), under variations in relationship type, chemical subset, identity confirmation, and cytotoxicity filtering.*

## **3.3 Where the association lives: chemical-level, not gene-specific**

Decomposition showed that the broader-level association is carried by between-chemical variation. Within a chemical, a gene with higher relative activity was not more likely to have a CTD record (OR 1.10 per 0.10 increase in A, 95% CI 0.97--1.23, mixed model; 1.04, 0.91--1.18, clustered logistic). Between chemicals, mean activity was positively associated (OR 1.87, 1.48--2.37 mixed; 1.32, 1.20--1.45 clustered). CTD-derived literature volume was strongly associated with curation (OR 3.52 per SD in the binary-active model) and partly absorbed the between-chemical activity association (OR 1.39 with volume vs 1.87 without), but that measure is circular by construction. Model estimates showed separation-like instability (very large gene random-effect variance; e.g., binary-active model OR 3.64 mixed vs 1.08 clustered), so all model results are exploratory and directions are more trustworthy than magnitudes (Table 3, Figure 5).

**Table 3. Exploratory models of CTD representation at the Primary + Related level (odds ratios of a compatible CTD record). Model A: activity only; B adds CTD literature volume; C adds literature volume and curated gene count; D uses binary activity. OR = odds ratio; CI = confidence interval; SD = standard deviation. Estimates are unstable; see Limitations.**

  ---------------------------------------------------------------------------------------------------------------------------------------
  **Model**                     **Term**                               **Mixed model OR (95% CI)**   **Clustered logistic OR (95% CI)**
  ----------------------------- -------------------------------------- ----------------------------- ------------------------------------
  A: activity only              Within-chemical activity (per 0.10)    1.10 (0.97--1.23)             1.04 (0.91--1.18)

  A: activity only              Between-chemical activity (per 0.10)   1.87 (1.48--2.37)             1.32 (1.20--1.45)

  B: + literature volume        Within-chemical activity (per 0.10)    1.10 (0.98--1.24)             1.05 (0.91--1.22)

  B: + literature volume        Between-chemical activity (per 0.10)   1.39 (1.12--1.74)             0.96 (0.82--1.11)

  B: + literature volume        Literature volume (per SD)             3.19 (2.21--4.60)             2.15 (1.75--2.64)

  C: + volume and gene count    Within-chemical activity (per 0.10)    1.10 (0.98--1.24)             1.06 (0.91--1.22)

  C: + volume and gene count    Between-chemical activity (per 0.10)   1.39 (1.11--1.73)             0.95 (0.79--1.14)

  D: binary activity + volume   ToxCast-active (binary)                3.64 (1.28--10.36)            1.08 (0.30--3.85)

  D: binary activity + volume   Literature volume (per SD)             3.52 (2.44--5.08)             2.02 (1.73--2.36)
  ---------------------------------------------------------------------------------------------------------------------------------------

*The same table appears in the archived repository (release v1.0); the literature-volume OR of 3.19 (Model B) supersedes earlier internal drafts that cited 3.52 in this context.*

![](media/media/image4.png){width="5.6in" height="3.068838582677165in"}

*Figure 5. Exploratory models of CTD representation. Odds ratios (95% CI, log scale) from mixed models (blue) and logistic models with chemical-clustered standard errors (orange). Within-chemical activity shows no clear association; the between-chemical association weakens once literature volume is included; literature volume has the strongest association. Model D uses binary activity; its estimates are unstable.*

## **3.4 Independent attention and predictive contribution**

Replacing the circular CTD-derived measure with independent PubMed attention (6,069 pairs with complete data) gave three results. First, attention predicted curation sharply: record rates rose from 1.0% (no co-mention) to 7.2% (1--4 papers) to 14.3% (≥5 papers) (Figure 6A). Second, the between-chemical activity association persisted essentially unchanged with attention in the model (OR 1.84--1.90 vs 1.87 without), unlike with the circular measure; the within-chemical OR stayed near 1 throughout (1.08, 0.96--1.21; Table 4). Third, in chemical-held-out cross-validation, activity plus attention reached an area under the receiver operating characteristic curve (AUC) of 0.730 versus 0.687 for attention alone (gain 0.043, 0.009--0.077; activity alone 0.710) (Figure 6B). After adjustment for use class the gain was similar in size (0.037) but its interval included zero (−0.003 to 0.078), so by the pre-stated robustness rule this chemical-level predictive contribution is suggestive and exploratory, not firm. A refitting-aware bootstrap gave a wider interval (0.007--0.135) still excluding zero, while a replication check across 100 fold assignments showed the point estimate, not the interval, is stable.

**Table 4. Models with attention measured independently of CTD (Primary + Related level; post hoc). Attention terms are log(1 + PubMed count), standardized: chemical (papers mentioning the chemical name), gene (papers linked to the gene), and pair (papers in both). OR = odds ratio; CI = confidence interval.**

  -----------------------------------------------------------------------------------------------------------------------------------------
  **Model**                       **Term**                               **Mixed model OR (95% CI)**   **Clustered logistic OR (95% CI)**
  ------------------------------- -------------------------------------- ----------------------------- ------------------------------------
  M0: activity only               Within-chemical activity (per 0.10)    1.10 (0.97--1.23)             1.04 (0.91--1.18)

  M0: activity only               Between-chemical activity (per 0.10)   1.87 (1.48--2.37)             1.32 (1.20--1.45)

  M1: + chemical attention        Between-chemical activity (per 0.10)   1.90 (1.48--2.45)             1.30 (1.15--1.46)

  M1: + chemical attention        Chemical attention (per SD)            1.62 (1.09--2.40)             1.08 (0.74--1.57)

  M3: + gene and pair attention   Within-chemical activity (per 0.10)    1.08 (0.96--1.21)             1.03 (0.91--1.17)

  M3: + gene and pair attention   Between-chemical activity (per 0.10)   1.84 (1.42--2.38)             1.32 (1.17--1.48)

  M3: + gene and pair attention   Gene attention (per SD)                1.19 (0.35--4.03)             1.87 (1.33--2.65)

  M3: + gene and pair attention   Pair attention (per SD)                1.34 (1.11--1.61)             1.25 (1.13--1.37)
  -----------------------------------------------------------------------------------------------------------------------------------------

*Unlike the CTD-derived volume measure (Table 3), independent attention did not shrink the between-chemical activity association --- the key evidence that the association is not purely a literature-availability artifact.*

![](media/media/image5.png){width="5.8in" height="2.1135772090988625in"}

*Figure 6. Independent literature attention and CTD records. (A) Share of Primary + Related observations with a compatible CTD record by the number of PubMed papers that are about the gene and mention the chemical (none, 1--4, ≥5). (B) Cross-validated AUC (folds assigned by chemical; 95% chemical-cluster bootstrap intervals) for predicting a CTD record from activity alone, independent attention alone, and both; adding activity to attention raised AUC by 0.043 (0.009--0.077).*

## **3.5 The evidence-coverage gap and curation candidates**

The central descriptive finding concerns the 87% of active pairs with no compatible record. Of 236 ToxCast-active chemical--gene pairs (222 Primary + Related observations plus 14 additional strict-level pairs), 17 (7.2%) had a compatible CTD record, 14 (5.9%) a record of only another relationship type, and 205 (86.9%) no CTD record for the pair at all (Figure 3A). Of those 205, a direct PubMed title-and-abstract search found no chemical--gene co-mention for 154 (75%), 1--4 co-mentioning papers for 33 (16%), and ≥5 for 18 (9%) (Figure 3B). The 75% is best read as an upper bound on the share with truly no literature, since name-and-symbol searches miss synonyms, alternative gene names, and other terminology. Conversely, about a quarter of uncurated active pairs were co-mentioned in the literature yet not curated as that relationship --- directly actionable for curators. We provide a ranked candidate list: 88 strict-level and 191 broader active pairs without any CTD record, led by curcumin (64 active genes without a CTD record), octyl gallate (18), and sodium lauryl sulfate (11) (Tables 5--6). This is a list of where evidence is thinnest, not a ranking of hazard.

![](media/media/image6.png){width="5.8in" height="3.5304352580927385in"}

*Figure 3. The evidence-coverage gap for ToxCast-active chemical--gene pairs among FDA-listed food-use chemicals. (A) Disposition of all 236 active pairs: compatible CTD record, record of another relationship type only, or no CTD record. (B) PubMed title-and-abstract co-mention status of the 205 pairs with no compatible CTD record.*

**Table 5. Highest-ranked evidence-gap pairs at the strict level: ToxCast-active chemical--gene observations with no CTD record of any kind, ranked by activity, number of endpoints, and (for ties) little CTD literature. "PubMed papers mentioning both" counts titles and abstracts containing both the chemical name and the gene symbol (0 = none found).**

  -------------------------------------------------------------------------------------------------------------------------------------------------------
  **Rank**   **Chemical**                              **Gene**   **Relationship**   **Activity A**   **Endpoints**   **PubMed papers mentioning both**
  ---------- ----------------------------------------- ---------- ------------------ ---------------- --------------- -----------------------------------
  1          Curcumin                                  CYP2C19    activity           1.0              2               8

  2          D&C Orange No. 4                          TTR        binding            1.0              1               0

  3          Nonanoyl 4-hydroxy-3-methoxybenzylamide   CYP2C19    activity           1.0              1               0

  4          Nonanoyl 4-hydroxy-3-methoxybenzylamide   CYP2C9     activity           1.0              1               0

  5          Nonanoyl 4-hydroxy-3-methoxybenzylamide   CYP2D6     activity           1.0              1               0

  6          Isopropenyl acetate                       MMP9       activity           1.0              1               0

  7          3,7-dimethyl-1-octanol                    MMP9       activity           1.0              1               0

  8          Benzenethiol                              SERPINA7   binding            1.0              1               0

  9          Furfural                                  PTPN13     activity           1.0              1               0

  10         Octyl gallate                             CYP1A2     activity           1.0              1               0
  -------------------------------------------------------------------------------------------------------------------------------------------------------

*The full ranked list (all 88 strict-level pairs) is in the repository (release v1.0).*

**Table 6. Chemicals with the most ToxCast-active genes that have no CTD record. Counts are gene targets within this study\'s 198-gene panel; "no PubMed paper mentioning both" uses the direct title-and-abstract search.**

  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  **Chemical**                      **Active genes with no CTD record**   **Of these, no PubMed paper mentioning both**   **FDA use class**   **FDA status flag**
  --------------------------------- ------------------------------------- ----------------------------------------------- ------------------- ----------------------------
  Curcumin                          64                                    31                                              unknown             none

  Octyl gallate                     18                                    18                                              other known use     none

  Sodium lauryl sulfate             11                                    11                                              other known use     none

  Nordihydroguaiaretic acid         7                                     5                                               other known use     prohibited with exceptions

  Heptylparaben                     6                                     6                                               other known use     none

  Ethoxyquin                        6                                     6                                               other known use     none

  Farnesol                          6                                     4                                               flavoring           none

  Butyl p-hydroxybenzoate           5                                     5                                               flavoring           none

  4-methyl-7-diethylaminocoumarin   5                                     5                                               unknown             none

  Ext. D&C Blue No. 1               4                                     4                                               unknown             none
  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------

*This is a list of where evidence is thinnest, not a ranking of hazard: broadly active chemicals such as curcumin may partly reflect assay interference, and activity is in vitro screening activity.*

# **4. Discussion**

## **4.1 Major findings**

First, the coverage gap. For FDA-listed food chemicals represented in both datasets, high-throughput screening activity and curated literature evidence overlap weakly: 87% of screening-active chemical--gene pairs have no compatible curated record, and three-quarters of those show no identifiable chemical--gene co-mention in PubMed titles and abstracts. Most database silence therefore tracks missing literature rather than demonstrated absence of effect --- an observational statement about evidence, not biology, but one with direct consequences for how curated databases are used in prioritization and risk communication.

Second, the association is chemical-level, not gene-specific. Chemicals with more overall ToxCast activity tend to have more curated evidence, and this association survived adjustment for independent literature attention; but within a chemical, the specific genes showing activity were no more likely to be curated. The latter null is the least certain estimate in the study and its design (58% of genes measured by a single endpoint) limits what could be detected; it should not be over-read as proof of no gene-level relationship.

Third, attention explains curation, but not all of the association. Pair-level co-mention raised the record rate 14-fold; attention is the dominant driver of which pairs are curated. Yet the between-chemical activity association persisted with independent attention measures, and activity added a small, suggestive cross-validated contribution beyond attention --- exploratory, model-dependent, and not robust by the pre-stated use-class rule. Overall screening activity may therefore flag chemicals worth a closer look, but it does not say which target to study.

## **4.2 Linking the data to the research question**

Against the research question --- is ToxCast bioactivity associated with compatible CTD records, within and between chemicals, after accounting for attention? --- the data give a graded answer. At the gene level, within chemicals, the answer is no detectable association (within-chemical OR 1.10, 95% CI 0.97--1.23; strict-level risk difference 0.058 with an interval reaching zero and only three informative chemicals). At the chemical level, the answer is yes, modestly and observational­ly (between-chemical OR 1.32--1.87; the association persisted under independent attention adjustment at OR 1.84--1.90, and activity added a small cross-validated AUC gain of 0.043, 0.009--0.077, that did not survive the pre-stated robustness rule after use-class adjustment). The hypothesis as originally stated is therefore not confirmed at the gene level and is supported only exploratorily at the chemical level --- an honest answer that is itself a finding, because it localizes where the two evidence types do and do not inform each other.

Against the second part of the research question --- how much of the coverage gap is attributable to identifiable missing literature --- the data answer directly: 75% of uncurated active pairs had no identifiable co-mention (an upper bound, given search limitations), and 25% were co-mentioned but not curated as that relationship. The gap is thus primarily a literature-availability gap, with a substantial secondary curation gap for the co-mentioned quarter.

## **4.3 Implications**

Curated databases are widely used to prioritize chemicals and to judge whether an effect is known. These results show why the absence of a curated record should not be interpreted as evidence of no effect or of safety: for most uncurated active pairs, no identifiable literature exists to curate. The ranked candidate list (88 strict, 191 broader pairs) offers curators and researchers a concrete, reusable work queue, and the pipeline offers a documented way to repeat this comparison as ToxCast and CTD evolve. Practically, curators could treat "no identifiable literature co-mention" and "literature co-mention without a matching curated record" as separate triage categories --- the first calls for primary research, the second for curation.

## **4.4 Limitations**

Several limitations qualify the findings. (1) Assay coverage and classification: endpoint-level reviewer agreement was moderate (κ = 0.49); 115 of 198 genes are measured by a single endpoint, so gene-level activity cannot be separated from assay-specific artifact for most genes, and the gene-level null is correspondingly weak evidence. (2) Model stability: exploratory mixed models showed separation-like behavior (large gene random-effect variance), some estimates diverged between model classes, and all inferential results beyond the strict-level description are exploratory or post hoc; the within-chemical OR (≈1.1, interval including 1) is the least certain estimate. (3) Attention measurement: PubMed name queries miss synonyms and match generic terms, so attention is measured with error, leaving residual confounding that could make activity look more informative than it is; CTD curates from the same literature, so the attention--record association is expected and only the activity increment is informative. (4) AUC uncertainty: intervals come from bootstrapping pooled out-of-fold predictions without refitting variation and were sensitive to fold assignment in one check; the 0.043 gain should be treated as suggestive. (5) Population selection: the 523 analyzed chemicals (13.5% of CAS-bearing FDA records) are the better-characterized subset present in both datasets and results should not be generalized to the full food-use inventory. (6) Confounding: the chemical-level association may reflect unmeasured properties (promiscuity, chemical class, exposure, toxicity that attracts both screening and research); a crude use-class adjustment left it essentially unchanged but is not a strong test. (7) Scope: ToxCast measures in vitro bioactivity, not human toxicity or exposure, and the PubMed co-mention search is limited to titles, abstracts, chemical names and gene symbols. (8) Multiplicity: many exploratory analyses were run; only the strict-level descriptive analysis was pre-specified as primary.

## **4.5 Future directions**

This comparison can be rerun as new ToxCast and CTD releases appear (the pipeline is scripted and version-pinned); adding assays per gene would strengthen the gene-level test; and the co-mentioned-but-uncurated quarter of the gap list offers curators a near-term, tractable target. Future work could also apply the same attention-adjusted concordance framework to other curated resources (e.g., drug-target databases) and to disease annotations.

# **5. Conclusion**

For FDA-listed food-use chemicals, experimental screening evidence and curated literature evidence barely overlap, and what overlap exists tracks chemical-level screening activity together with literature availability --- not gene-specific agreement. Because three-quarters of uncurated active pairs lack even an identifiable chemical--gene co-mention, a missing curated record is best understood as missing evidence, not evidence of absence. The study provides a reproducible benchmark, an attention-adjusted analysis, and a ranked list of screening-active pairs for curation and follow-up. These are suggestions for where to look next, not evidence of harm.

# **6. Data and code availability**

Raw data are public (U.S. FDA; U.S. EPA ToxCast/DSSTox; CTD) and are not redistributed; every file\'s version, download date and SHA-256 checksum are recorded (repository docs/data_versions.csv). Analysis code (Python and R), derived tables, the dated decision log, pinned dependencies, and rebuild instructions are public at https://github.com/chloeli8350/signal-vs-record; results correspond to release v1.0 (Zenodo DOI 10.5281/zenodo.24667058).

# **7. Use of AI assistance and human verification**

An AI assistant helped draft and run analysis scripts, figures and tables, screened identity-link candidates under human verification protocols, ran automated lookup scripts, and drafted initial text; the research question, hypothesis, reviews, adjudications and final content decisions were the authors\', and every AI-assisted step is logged with dates in the repository decision log (docs/AI_USAGE.md). Human verification included: dual independent reviews of all 65 sampled endpoints and all 19 assay-class labels (one blinded, with adjudication); independent dual review of a 60-chemical identity audit; human verification of every AI-flagged identity row plus random samples of unflagged rows; and an independent re-run of model and cross-validation code by a graduate statistician.

# **8. Acknowledgments**

We thank Dr. Jayasundara for mentorship and a graduate student in statistics at the University of North Carolina at Chapel Hill for independently re-running the model and cross-validation code. We used only publicly available data from the U.S. FDA, U.S. EPA (ToxCast and DSSTox), NCBI, and the Comparative Toxicogenomics Database.

# **9. Research interpretation statement**

This study evaluates agreement between experimental screening evidence and curated literature evidence. Neither a ToxCast hit nor the absence of a CTD interaction record independently establishes human toxicity or safety.

# **References**

Arowolo, O., and A. Suvorov. 2024. "Underexplored Molecular Mechanisms of Toxicity." Journal of Xenobiotics 14(3): 939--949. https://doi.org/10.3390/jox14030052.

Bates, D., M. Mächler, B. Bolker, and S. Walker. 2015. "Fitting Linear Mixed-Effects Models Using lme4." Journal of Statistical Software 67(1): 1--48. https://doi.org/10.18637/jss.v067.i01.

Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, M. Strong, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. Mattingly. 2025. "Comparative Toxicogenomics Database\'s 20th Anniversary: Update 2025." Nucleic Acids Research 53(D1): D1328--D1334. https://doi.org/10.1093/nar/gkae883.

Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. Mattingly. 2026. "Comparative Toxicogenomics Database: Update 2027." Nucleic Acids Research. https://doi.org/10.1093/nar/gkag1041.

Doktorova, T. Y., N. O. Oki, T. Mohorič, T. E. Exner, and B. Hardy. 2020. "A Semi-Automated Workflow for Adverse Outcome Pathway Hypothesis Generation." Regulatory Toxicology and Pharmacology 114: 104652. https://doi.org/10.1016/j.yrtph.2020.104652.

Filer, D. L., P. Kothiya, R. W. Setzer, R. S. Judson, and M. T. Martin. 2017. "Tcpl: The ToxCast Pipeline for High-Throughput Screening Data." Bioinformatics 33(4): 618--620. https://doi.org/10.1093/bioinformatics/btw680.

Grulke, C. M., A. J. Williams, I. Thillanadarajah, and A. M. Richard. 2019. "EPA\'s DSSTox Database: History of Development of a Curated Chemistry Resource Supporting Computational Toxicology Research." Computational Toxicology 12: 100096. https://doi.org/10.1016/j.comtox.2019.100096.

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
