# Do High-Throughput Screening Hits Agree With Curated Literature?

## A coverage-aware comparison of EPA ToxCast and the Comparative Toxicogenomics Database for FDA-listed food-use chemicals
**Authors:** Chloe Li (C.L.), Vivek Mav (V.M.)  
**Institution:** Green Level High School

---

# 1. Introduction

Food-use chemicals are evaluated through multiple sources of scientific evidence, including experimental high-throughput screening and findings from published studies. These sources, however, capture different aspects of biological activity and may differ in their coverage of chemicals, biological targets, and experimental outcomes.

The U.S. Environmental Protection Agency's (EPA) ToxCast program uses high-throughput in vitro assays to characterize chemical interactions with biological targets and pathways. The Comparative Toxicogenomics Database (CTD) provides curated chemical--gene interaction records extracted from published scientific literature. Comparing these resources may help characterize where experimental screening results and curated literature evidence converge or differ.

Apparent disagreement between the datasets may therefore reflect differences in assay coverage, biological relationships measured, chemical identity mapping, and the availability of published research rather than true biological disagreement.

This question matters because curated databases are widely used to prioritize chemicals for review, to train prediction models and to judge whether a chemical has a known effect. Many food chemicals have had limited toxicological evaluation (Karmaus et al., 2016), so for them a missing database record is easily read as reassurance. If a missing record mostly reflects missing research, it is a poor proxy for safety, and screening data may show where evidence is most needed.

Prior work has combined these resources for other purposes. Hu et al. (2015) related ToxCast chemicals and their in vitro results to CTD disease and adverse-event annotations, and Oki and Edwards (2016) mined associations between ToxCast assay gene targets and CTD disease data, using chemicals as the link. Related work has used such combined data to compute chemical-disease risk values (Kosnik and Reif, 2019) and to generate adverse outcome pathway hypotheses (Doktorova et al., 2020). Kosnik et al. (2019) integrated Tox21/ToxCast screening data (9,019 chemicals, 359 assays) with CTD curated data; 3,237 chemicals and 285 genes were shared between the sources, and the analysis described overlap and coverage rather than agreement between them. Karmaus et al. (2016, 2017) identified and curated food-relevant chemicals in ToxCast (1,530 in the 2016 inventory).

Curated resources also reflect where researchers choose to look: Arowolo and Suvorov (2024), using chemical-gene data and publication counts per gene, found that research attention is concentrated on a small set of well-studied genes. We found no earlier study that compares ToxCast bioactivity with CTD curated chemical-gene interactions, relationship by relationship, for FDA food-use chemicals, or that tests how much of that agreement is explained by how much has been published about each chemical (PubMed and web searches, 27 November 2026); we cannot exclude that one exists.

This study investigates whether chemical--gene pairs with stronger ToxCast activity are more likely to have a compatible curated interaction record in CTD, focusing on food-use chemicals listed by the U.S. Food and Drug Administration (FDA).

**Research question:** To what extent is ToxCast bioactivity associated with the presence of compatible curated chemical--gene interaction records in CTD for FDA-listed food-use chemicals?

**Hypothesis:** Chemical--gene pairs exhibiting stronger ToxCast bioactivity will have a higher probability of a compatible curated CTD interaction record, after accounting for differences in chemical and gene coverage.

**Rationale:** If a chemical truly acts on a gene, a screening assay for that gene is more likely to detect it, and researchers who study the chemical are more likely to report it, which CTD curators then record. Agreement is therefore expected when both sources observe the same real effect. Agreement should also depend on how much each chemical has been studied, because a chemical with little published research cannot have many curated records whatever its activity; the hypothesis therefore conditions on chemical and gene coverage.

The study is hypothesis-generating. ToxCast activity is not interpreted as proof of human toxicity, and the absence of a CTD record is not interpreted as evidence of safety.

---

# 2. Methods

## 2.1 Study design

This study uses a computational observational design integrating FDA food-use chemical records, EPA ToxCast high-throughput screening data, identifiers from the EPA Distributed Structure-Searchable Toxicity (DSSTox) database, and CTD chemical--gene interaction records.

The primary analysis examined chemical--gene relationships rather than treating individual assay records as independent observations. Chemical identity, assay coverage, gene coverage, and interaction compatibility were evaluated before statistical modeling.

Figure 1 gives an overview of the workflow.

*How the methods test the hypothesis.* The hypothesis predicts that chemical--gene pairs with more ToxCast activity are more likely to have a compatible CTD record. Testing it needs four things, each described below: (1) a set of chemicals whose identity is reliable (section 2.3); (2) a measure of ToxCast activity for each chemical--gene pair, restricted to assays that measure one human gene (section 2.4); (3) a CTD outcome (record present or absent) that counts only records describing the same kind of relationship as the assay, either binding or activity (sections 2.5 and 2.6); and (4) statistical comparisons of the outcome between active and not-active pairs, with sensitivity checks and an association-blind feasibility check (section 2.7). The comparison group is the not-active pairs, and the checks that play the role of repeated trials are listed in section 2.7.

## 2.2 Data sources

*FDA chemicals.* The study population came from three U.S. Food and Drug Administration (FDA) inventories: *Substances Added to Food*, formerly the Everything Added to Food in the United States database (EAFUS; U.S. Food and Drug Administration, 2026), the Select Committee on Generally Recognized as Safe (GRAS) Substances (SCOGS) inventory, and the Color Additives inventory. Records with a Chemical Abstracts Service (CAS) Registry Number numbered 3,277, 347 and 261 in these three files, respectively (Table 1); 3,276 of the 3,277 FoodSubstances records also passed CAS check-digit validation (section 3.1). The files were downloaded on November 5, 2026. A fourth file, GRAS Notices, was kept for identity review only.

*Chemical identifiers.* CAS Registry Numbers were linked to DSSTox substance identifiers (DTXSIDs) using the EPA FDAFOODSUBS chemical list exported on November 21, 2026; DSSTox is described by Grulke et al. (2019). A separate DSSTox reference dump was used only for identity review and was not treated as independent validation of the first mapping.

*ToxCast.* Activity calls came from EPA invitroDB version 4.3, multiple-concentration level 5-6 (MC5-6; U.S. Environmental Protection Agency, 2025). The activity file carries an August 2024 designation and the supporting annotation, target-mapping, cytotoxicity and quality-control files an August 2025 designation. All 1,583 assay endpoint identifiers (*aeid*) in the activity file were present in both the annotation workbook (1,647 endpoints) and the target-mapping workbook, with matching endpoint names. This shows that identifiers and names are consistent, not that processing is identical across versions. The program and its chemical library are described by Richard et al. (2016) and the processing framework by Filer et al. (2017).

*CTD.* Curated chemical--gene interactions came from the Comparative Toxicogenomics Database (CTD) release whose files report a generation date of October 29, 2026 (Davis et al., 2025, 2026). Each record has chemical and gene identifiers, organism, interaction text, interaction actions and PubMed identifiers.

*Provenance.* Every raw file's name, source-reported date, download date and SHA-256 checksum were recorded so that file integrity can be verified. The full file list is in Appendix A.

## 2.3 Chemical identity harmonization

FDA-source records were linked to DSSTox substances by exact CAS Registry Number match, and only records with a unique, check-digit-valid match whose CAS agreed with DSSTox and that carried no material flag were retained as Tier 1. No independent name check was run: Tier 1 rests on CAS matching to a single DSSTox record, and the FDA name differs from the DSSTox name for about 1,570 of 2,720 Tier 1 records even after normalization (see Limitations). Records with provisional identity support (format-only match or a documented FDA alias) were Tier 2 (221 records: 175 + 46); this definition was written down after the tiering, before any results were viewed. Named oils and other complex materials (substances of Unknown or Variable composition, Complex reaction products and Biological materials, UVCBs) were Tier 3 by a keyword rule ("oil" or "oils" in the cleaned chemical name), applied before and justified after classification (Tier 2 and Tier 3 records were excluded from the primary analysis; Tier 2 was analyzed separately as a sensitivity set).

Tier 1 substances were linked to CTD chemical identifiers (Medical Subject Headings, MeSH, identifiers) by exact CAS match. Chemicals without a CAS match were rescued only by exact, case-normalized name or synonym match to CTD, with no fuzzy matching; the 133 candidates were sorted by rules set in advance into three groups: 26 whose CTD record listed a CAS number or DTXSID that conflicted with ours (excluded automatically), 2 matched on both DTXSID and name, and 105 matched on exact name only with no identifier in the CTD record. Of the 133, 97 were accepted (the 2 DTXSID-and-name matches and 95 name-only matches), 33 were excluded (the 26 identifier conflicts and 7 name-only matches) and 3 were marked ambiguous (all name-only).

An artificial intelligence (AI) model screened candidate links using the file text only, in two steps. (i) Of the 128 CAS-matched chemicals whose names differed between the FDA or DSSTox record and CTD, the AI screen flagged 9 rows (126 were accepted, 1 excluded and 1 ambiguous). V.M. checked all 9 flagged rows and a random 10 of the other 119 against the CTD website (10 of 10 matched); the remaining 109 rows were screened by the AI only. (ii) For the 105 name-only rescue candidates (the third group above; the other 28 were handled by the identifier rules and did not go through the AI screen), the rule set in advance was that the AI screen read the names, and C.L. verified every flagged row plus a random 10 of the rest; unflagged rows were screened by the AI only.

A random audit of 60 linked chemicals was reviewed independently by two reviewers; no identity errors were found (0/60; exact 95% CI 0% to 6.0%), and six rows with an initial "unsure" label from both reviewers were resolved against identifier chains (Unique Ingredient Identifier \[UNII\], CAS, DTXSID, MeSH) to a final "ok" label. A second sample of 50 Tier 1 chemicals, drawn before the identity cleanup described below, was checked by one reviewer (C.L.) against the live EPA CompTox Chemicals Dashboard; there was no second reviewer (section 3.2). Separately, a residual Dashboard check of 5 chemicals flagged during review led to 4 identity exclusions (three polymers or UVCB mixtures with a generic structure and one entry whose DSSTox record was a different substance). These 4 exclusions are a different group from the 6 chemicals the cleanup moved to Tier 3 (below): none of the 4 was in the 50-chemical sample, and they were excluded from the analysis population, not re-tiered. The analysis population is the 523 chemicals with an accepted CTD link, at least one eligible ToxCast result, and no identity exclusion.

**Identity cleanup.** The Tier 1 file was cleaned by script on November 22, 2026. Names containing "oil" or "oils" were moved to Tier 3 as complex materials. Twenty-two further CAS numbers were moved to Tier 3 by hand, each with a written reason (for example mixtures, polymers, botanicals or organisms), and FDA status suffixes were split from the name into a separate field. The cleanup used chemical identity information only: FDA names, CAS numbers and DSSTox records (the EPA chemical registry used by ToxCast). No ToxCast assay results, whether chemical-level hit calls or endpoint activity, were used or viewed. The cleanup scripts read no ToxCast data (verified by code inspection), and the authors confirm that the hand-made moves were chosen from substance identity alone.

## 2.4 ToxCast data processing

Assay eligibility was reviewed on a random sample of 65 of the 103 endpoints flagged for review by the two authors (C.L. and V.M.); the review moved 44 endpoints out of Category A using the first version of the eligibility rules (32 to B, 11 to C, 1 excluded), and a later correction (ATAD5, aeid 781, A to C; the authors state they had not viewed its activity results when they made this change, although endpoint states had been computed 66 seconds earlier, and no CTD data had been opened) made it 45 (32 B, 12 C, 1 excluded). V.M. adjudicated the 22 disagreements.

ToxCast data came from invitroDB v4.3 (U.S. Environmental Protection Agency, 2025), multiple-concentration level 5-6 (MC5-6; file designation AUG2024; see section 2.2 for the full provenance and version-consistency check). Assay endpoints were classified before any CTD data were examined: Category A endpoints measure a specific, mapped human gene target; Category B (broader pathway) and Category C (nonspecific or ambiguous) endpoints were excluded from the primary analysis. Restricted to chemicals actually tested (the 786-chemical Tier 1 + Category A population), 292 Category A endpoints cover 198 human genes. For each chemical and endpoint, replicates were consolidated and the result was assigned one of three states: active, inactive with evaluable data, or inconclusive; a missing value was never treated as inactive. Chemical-specific cytotoxicity-burst information was used to classify each active result. The primary (strict) definition of gene-specific activity counts an active result only when it was not identified as near or above the cytotoxicity-burst region. A lenient definition additionally counts actives with an inconclusive cytotoxicity classification, and an unfiltered definition counts every active result. Active results that were not counted as active under a given definition were excluded from that definition's denominator and were not treated as inactive.

## 2.5 CTD data processing

Human (organism ID 9606) curated chemical-gene interaction records were taken from a single dated CTD release and expanded to one row per interaction action; each action carries one of three types (binding, activity, expression). Interactions whose text contains a bracketed compound (for example, a chemical in combination with another) were flagged and analyzed separately in a sensitivity analysis. For each chemical, the number of unique CTD PubMed IDs and the number of distinct curated human genes were computed as descriptive measures of literature volume.

## 2.6 Defining compatible biological relationships

Each ToxCast endpoint belongs to one of 19 assay classes defined by assay source, design, measurement type, mode and signal direction. Two reviewers independently judged, for each class, whether its measurement corresponds to a CTD relationship category (binding or activity) as Primary compatible, Related but not strictly compatible, or incompatible, using the assay documentation and CTD definitions; the two reviewers (C.L. and V.M.; V.M. labeled blind to C.L.'s labels) agreed on the final label for 18 of 19 classes. The one disagreement (class C10) was adjudicated by V.M. against the endpoint documentation: three of four KINOMEscan endpoint descriptions confirmed binding, the fourth was missing, so the class-level rule (all endpoints must be confirmed for Primary) set the final label to Related. Six classes (C01, C02, C05, C09, C13, C16) were labeled Primary. Eleven further classes were labeled Related and were reserved for secondary analyses; two classes (C18, C19) had no CTD category in the overlap table and were excluded. A CTD record counts as the same relationship only if its type (binding or activity) matches the relationship category of the ToxCast endpoints in the observation. Agreement between the two reviewers was Cohen's kappa 0.88 (simple, unweighted; 18 of 19 classes). Analyses restricted to the Primary classes are called the strict level; analyses that add the Related classes are called the Primary + Related level.

## 2.7 Statistical analysis

*Analytical unit and measures.* The unit was a chemical-gene-relationship observation (relationship = binding or activity), with a shared chemical-gene pair identifier. The ToxCast measure was the family-balanced activity proportion A, the unweighted mean over represented assay families of the proportion of evaluable endpoints that were active; the number of evaluable endpoints (N) and assay families (F) were retained. The CTD outcome was 1 if a curated human record of the same relationship type existed for the chemical and gene, otherwise 0. A value of 0 means that no compatible record was identified, not that no effect exists. Records with the right chemical and gene but a different relationship type were counted as identifier-only and reported separately.

*Pre-specification.* The analysis plan and every later change to it were recorded, with dates, in a decision log that is available with the code (see Data and code availability). Three things are kept distinct. (1) The original plan specified the primary analysis at the strict level (Primary classes only), to be fitted as a mixed model. (2) The plan also contained a pre-specified decision rule: if an association-blind feasibility assessment, run before any activity-by-CTD comparison, found too little outcome variation for a model, the primary analysis would be a descriptive evidence-coverage analysis. (3) The feasibility assessment found 6 CTD-positive observations and 3 chemicals with both outcomes at the strict level, so the rule was triggered and the strict-level analysis is descriptive. This was a pre-specified fallback, not a post hoc change, and the strict-level mixed model was never fitted. Analyses that include Related classes are secondary or exploratory, and everything in sections 3.6 to 3.9 is post hoc.

*Hierarchy of evidence.* Results are organized in five levels, and conclusions are weighted accordingly. (1) Primary finding: strict-level descriptive agreement (sections 3.4 and 3.5). (2) Secondary finding: the broader Primary + Related comparison (section 3.5). (3) Exploratory finding: the chemical-level association in mixed models (section 3.5). (4) Post hoc investigation: whether independent literature attention (section 3.8) or use class (section 3.9) explains that association. (5) Sensitivity, validation and limitations (sections 3.6 and 4.3). Additional exploratory analyses (the two-part model in section 3.7 and the analyses in Supplementary Material S1) are reported for completeness and carry the least weight.

*Controls and repeated trials.* This is an observational computational study, so there are no experimental controls or repeated trials. Their roles are played by (i) the not-active observations as the comparison group; (ii) a permutation null in which CTD labels were shuffled within chemical, so that chemical-level differences cannot create agreement; (iii) chemical-clustered bootstrap resampling (2,000 resamples) for uncertainty; (iv) pre-specified sensitivity analyses that varied the activity definition, identity confidence, relationship type and chemical subset; (v) an association-blind feasibility check before any comparison was run; and (vi) 11 computational validation checks and an identity audit.

*Descriptive analysis.* We report 2x2 tables of ToxCast activity (A \> 0) against CTD representation, the risk of a CTD record among active and not-active observations with exact (Clopper-Pearson) 95% confidence intervals (CI), the risk difference, Cohen's kappa and raw agreement with 95% bootstrap intervals that resample chemicals (2,000 resamples, seed 20261125), and a restricted permutation test in which CTD labels were shuffled across observations within each chemical (10,000 permutations, seed 20261124; a companion analysis shuffled within chemical and relationship). Because observations from one chemical are not independent, Fisher exact p-values are not used for inference. Family-level tests used observations built from a single assay family with Benjamini-Hochberg (BH) adjustment at 5% false discovery rate. Sensitivity analyses varied the activity definition, restricted to chemicals with any curated human gene record (S1) and to identifier-confirmed links (S2), required at least two evaluable endpoints, and excluded compound CTD interactions.

*Exploratory models.* At the Primary + Related level we fitted logistic models with chemical and gene random intercepts (lme4; Bates et al., 2015), with within-chemical activity (the observation's A minus the chemical's mean A), between-chemical activity (the chemical's mean A), log endpoint count and relationship; Model B added literature volume (standardized, to mean 0 and standard deviation (SD) 1, log of 1 + unique PubMed IDs counted from CTD's own records, a measure that is partly circular; section 2.8 uses independent measures) and Model C added the number of curated human genes. Each model was also fitted as a logistic regression with chemical-clustered standard errors. Odds ratios (OR) for activity are per 0.10 increase in A. All analyses used Python 3.11 and R 4.4 (R Core Team, 2024); code, seeds and intermediate tables are in the project repository. AI assistance and the human checks on it are described in section 5.

*Post-hoc extensions.* Four secondary, hypothesis-generating extensions were proposed after the results above were known and are labeled post hoc: the two-part model is in section 3.7, the four exploratory questions are in Supplementary Material S1, and the independent-attention and use-class analyses are in sections 3.8 and 3.9. The first is a two-part model (any CTD record, then a matching record given any record) with a descriptive evidence-gap priority table. The second is four independent exploratory questions, each run under scope rules written in advance and checked for repeated or out-of-scope work; 29 exploratory tests were run in total and none is treated as confirmatory. The third replaces the CTD-derived literature-volume measure with independent PubMed and NCBI Gene counts (section 2.8, section 3.8), and a fourth adds a use-class covariate (section 2.9, section 3.9).

## 2.8 Independent literature-attention analysis (post hoc)

The literature-volume measure in the models above counts unique PubMed IDs in CTD's own records, so a chemical with no CTD record has a value of zero by construction (52% of the 523 chemicals). To test the attention explanation without this circularity, a further post hoc analysis (the plan was written and time-stamped in the decision log before any counts were retrieved) used attention measures taken from PubMed and National Center for Biotechnology Information (NCBI) Gene instead. For each chemical, `chem_n` was the number of PubMed records whose title or abstract contained the chemical's cleaned name; for each gene, `gene_n` was the number of PubMed records linked to its NCBI Gene ID (gene2pubmed; Maglott et al., 2011); and for each chemical-gene pair, `pair_n` was the number of records in both sets, that is, papers that mention the chemical and are about the gene. Counts were retrieved with the NCBI E-utilities (NCBI, 2010) on 27 November 2026, with year-by-year retrieval for chemicals with more than 9,500 records, and each was log-transformed, 1 added, and standardized.

Using the same models as in section 2.7, we added chem_n (M1), then gene_n (M2), then pair_n (M3) to the activity-only model (M0). We compared the activity odds ratios between M0 and M3, and compared the discrimination of three logistic models (activity only, attention only, and both) by area under the receiver operating characteristic (ROC) curve (AUC) from grouped 10-fold cross-validation, with folds assigned by chemical so that no chemical appears in both training and test data (genes were not held out, so this measures generalization to new chemicals within the existing gene panel, not to unseen genes), and 95% confidence intervals from 1,000 chemical-cluster bootstrap resamples. The key quantity was the AUC gain from adding activity to attention. Sensitivity analyses dropped chemicals with more than 50,000 records (generic names) and restricted to identifier-confirmed links. We also split ToxCast-active observations that lacked a same-relationship CTD record into those with no PubMed co-mention of the chemical and gene (pair_n = 0) and those with at least one. This split describes literature availability; a co-mention is not evidence of an interaction. Because the gene-linked count misses papers that are not indexed to the gene, we also ran a direct PubMed title-and-abstract search for the chemical name and the gene symbol for each of these pairs (post hoc; the plan was time-stamped before the searches). Name queries on titles and abstracts miss synonyms and can match generic words, so chem_n is noisy, and CTD curates from the same literature, so a positive attention-representation association is expected; the informative question is what activity adds beyond it. Seeds were 20261127. This analysis used R 4.3.3 (earlier analyses used R 4.4); a check that the earlier model estimates were reproduced under this version agreed to within 0.00002.

## 2.9 Use-class adjustment (post hoc)

A further post hoc analysis (the plan was time-stamped in the decision log before any class-adjusted model was fitted) asked whether the chemical-level activity association could simply reflect the kind of chemical. Each chemical was assigned a coarse use class from the FDA technical-effect text: flavoring (any flavoring use; 438 chemicals), other known use (55) or unknown (30). Finer classes had 8 to 30 chemicals each, too few for 76 CTD-positive observations. We added this three-level factor to the activity-only (M0) and full attention (M3) models and to the cross-validated comparison (attention plus class versus attention plus class plus activity), using the same folds. By the rule written in advance, the association would be called robust only if the mixed-model between-chemical odds ratio excluded 1 and the interval for the AUC gain excluded 0. Use class is a crude control, because 84% of the chemicals are flavorings.

---

# 3. Results

The results follow the order of the methods. Sections 3.1 and 3.2 describe the chemicals and the checks on their identity. Sections 3.3 and 3.4 describe the two sides of the comparison, ToxCast activity and CTD records. Section 3.5 tests the hypothesis, first at the strict level and then in exploratory models. Section 3.6 checks that conclusion for sensitivity to analytical choices and validates the pipeline. Sections 3.7 to 3.9 are post hoc analyses that ask why the models behaved as they did, starting from the literature-volume result in section 3.5, and then whether attention measured independently of CTD, and use class, change it.

## 3.1 Initial data coverage

The initial FDA FoodSubstances dataset contained 3,970 records. Of these, 3,277 carried a CAS-format identifier (the FoodSubstances count used in section 2.2 and Table 1): 3,276 passed format and check-digit validation and 1 failed. The other 693 records carried FDA placeholder identifiers beginning with 977 (691) or had no identifier (2). Of the 3,276 chemicals with valid CAS numbers, 3,038 (92.7%) mapped to a DSSTox substance identifier through the EPA FDAFOODSUBS list, 914 (27.9%) were represented anywhere in the ToxCast MC5--6 hit-call file, and 1,117 (34.1%) matched the CTD chemical catalog by CAS or DTXSID. A total of 508 (15.5%) were represented in both. These are raw coverage checks for FoodSubstances alone, before chemical-identity tiering (Table 1 starts from the 3,885 records with a CAS number across the three inventories); the analysis population is defined by the narrower, tiered funnel in Table 1.

After excluding complex materials (UVCBs), unresolved identities, and FDA regulatory-status flags, 2,720 chemicals were retained as Tier 1. The 23 Tier 1 chemicals carrying an FDA status flag of PROHIBITED, NLFG (no longer FEMA GRAS, where FEMA is the Flavor and Extract Manufacturers Association) or DELISTED were kept in the primary analysis, because the tiers describe identity confidence, not regulatory approval; 13 of them are in the 523-chemical analysis population, and excluding them is reported as a sensitivity analysis (section 3.6). Of the 2,720 Tier 1 chemicals, 786 (28.9%) had at least one evaluable ToxCast Category A result, and 705 (25.9%) had an accepted CTD chemical link, including 97 accepted through rescue (95 by exact name only, 2 by DTXSID and name) (section 2.3). The analysis population --- chemicals meeting both the ToxCast and CTD criteria, with no identity exclusion --- is 523 chemicals, of which 250 (47.8%) had at least one curated human gene interaction in CTD.

## 3.2 Chemical identity validation

The identity audit of 60 randomly selected linked chemicals found no errors (0/60; exact 95% CI 0% to 6.0%). Six rows (D&C Orange No. 15, nonyl alcohol, a trihydroxyphenyl propanone, anisyl formate, 2,6-dimethyl-5-heptenal and sclareolide) received an initial "unsure" label from both independent reviewers and were resolved to "ok" using identifier chains (UNII/MeSH/CAS cross-reference); no row's final label disagreed with its resolution. Name-only rescue links (95 of the 523 population chemicals, 18.2%) are analyzed separately in sensitivity analysis S2, which excludes them; the 2 rescues confirmed by DTXSID stay in S2.

Agreement between the two reviewers was lower for the assay annotations than for chemical identity: they agreed on 43 of 65 sampled endpoints (66.2%, kappa 0.49), on 18 of 19 assay-class compatibility labels (94.7%, kappa 0.88) and on all 60 identity labels. A second sample of 50 chemicals, drawn from the Tier 1 list before the identity cleanup, was prepared by script (name, CAS number and Dashboard link for each). One human reviewer (C.L.) then opened the live CompTox Dashboard page of each of the 50 chemicals and compared its name and CAS number with our record: 48 were labeled "ok", none "error" and 2 "unsure" (the same two polymers noted below), and the Dashboard CAS number matched ours for all 50. With no second reviewer, no agreement statistic can be reported; zero errors in 50 corresponds to an exact 95% upper bound of 7.1%. The cleanup had moved 6 of the 50 to Tier 3 (an enzyme preparation, a fatty-acid salt mixture, two essential oils, a resin and a polymer). These 6 are the cleanup\'s own Tier 3 moves; they are a separate group from the 4 chemicals excluded after the residual Dashboard check (section 2.3), none of which was in this sample. The FDA and DSSTox names differ in wording for 28 of the 50 chemicals (21 + 4 + 2 + 1 = 28). An AI desk review of name equivalence (recorded in a separate column and not counted as a human audit) judged 21 of them to be the same compound under different naming (for example, anisyl formate and 4-methoxybenzyl formate), 4 to be mixtures now in Tier 3 (the enzyme preparation, the fatty-acid salt mixture and the two essential oils, which are four of the six cleanup moves), 2 to be polymers (a cross-linked phenol-formaldehyde polymer and butadiene-styrene rubber), and 1 to be unresolved (D&C Orange No. 3 / C.I. Acid Orange 10, which is in the analysis population; the Dashboard review above labeled it \"ok\"). The written identity rules classify polymers as Tier 3, but the frozen tiering script did not apply a polymer rule, so both polymers are actually classified Tier 1 in the analysis files; they are the two chemicals labeled \"unsure\" above. A keyword scan found 18 polymer-like names still in Tier 1 overall; none (including the two polymers above) is in the 523-chemical analysis population, so this discrepancy between the written rule and the frozen script affects no result. The tiers were frozen before this check and were not changed.

Because the EPA CompTox Dashboard could not be reached from our analysis environment, we added an automated lookup against PubChem (through the NCBI E-utilities), run by script with no human or AI judgment. For each of these 50 chemicals and for a separate random sample of 30 Tier 1 chemicals, the script searched PubChem by CAS number and checked that a record listing that CAS exists and that the FDA name or the DSSTox preferred name matches one of the record's names (ignoring case and punctuation). A chemical counted as confirmed if PubChem had a record listing its CAS number and either the FDA name, the DSSTox name or the DSSTox identifier (DTXSID) matched that record; the identifier rule was added after a first run that used names only, which left five chemicals unmatched, and the whole check was then rerun. Of the 80 chemicals, 70 (88%) were confirmed, including all 15 that are in the analysis population. The other 10 were polymers, resins, oils or mixtures, which PubChem either does not hold as single compounds (8 chemicals) or lists under a component or isomer (2 chemicals); six of the ten are in Tier 3, and four (butadiene-styrene rubber, polymaleic acid, a cross-linked phenol-formaldehyde polymer and a methylthiopyrazine isomer mixture) are still in Tier 1 but not in the analysis population. No chemical in the analysis population failed the lookup, and none of the ten is a case of a chemical being matched to the wrong compound. This lookup shows that CAS numbers and names are consistent between independent sources; it is not a human audit and does not replace the 60-chemical audit above. A later script also pulled the live Dashboard page for the same 80 chemicals: all pages loaded and the Dashboard CAS number matched our record for all 80 (50 of 50 and 30 of 30). Names were compared only as text and were not judged by a person.

The moderate endpoint-level kappa means the Category A set (292 endpoints) carries real classification uncertainty, which is a limitation of the gene-level results.

## 3.3 ToxCast assay coverage and bioactivity

The analysis used 292 Category A endpoints on 198 genes, classified into 19 assay classes. After cytotoxicity classification, Category A results across all chemicals comprised 2,126 active, 11,292 inactive-evaluable, and 6,309 inconclusive calls, with no unavailable results. At the observation level, 454 strict-level observations (123 chemicals) and 6,115 Primary + Related observations (523 chemicals, 183 genes) had at least one evaluable endpoint. Activity was uncommon: 23% of strict-level observations (104 of 454) and 3.6% of Primary + Related observations (222 of 6,115) were active. The median observation rested on a single evaluable endpoint from a single assay family, so the family-balanced measure behaved as a simple active/not-active indicator.

## 3.4 CTD curated interaction coverage

Among the 523 chemicals, 250 have at least one curated human gene interaction in CTD. CTD records of the same relationship were rare at the observation level: 6 of 454 strict-level observations (1.3%) and 76 of 6,115 Primary + Related observations (1.2%). Some further observations had identifier-only correspondence (17 at the strict level, 88 Primary + Related). Figure 2 shows coverage by activity status. Among ToxCast-active strict-level observations, 6 of 104 (5.8%) had a compatible CTD record, 10 (9.6%) had only a record of another relationship type, and 88 (84.6%) had no CTD record for the chemical-gene pair. At the Primary + Related level the corresponding counts were 17 of 222 (7.7%), 14 (6.3%) and 191 (86.0%).

## 3.5 Association between ToxCast activity and CTD evidence

*Feasibility.* At the strict level only 3 chemicals and 3 genes showed both CTD outcomes, so no mixed model was estimated and the strict-level analysis is descriptive. The Primary + Related level had 47 chemicals and 15 genes with both outcomes.

*Descriptive agreement.* At the strict level, a CTD record was present for 6 of 104 active observations (5.8%; exact 95% CI 2.1%-12.1%) and for 0 of 350 not-active observations (exact 95% CI 0.0%-1.0%); risk difference 0.058 (95% bootstrap CI 0.000 to 0.127); kappa 0.086 (0.000 to 0.203); raw agreement 78.4% (62.1% to 92.0%). The within-chemical permutation test did not distinguish this from chance (p = 0.26, 3 informative chemicals; the companion test that also stratifies by relationship gives p = 0.21). At the Primary + Related level, 17 of 222 active observations (7.7%) had a compatible record, compared with 59 of 5,893 not-active observations (1.0%): risk difference 0.067 (0.033 to 0.115), kappa 0.097 (0.049 to 0.154). Restricting the permutation to within-chemical shuffling gave a permutation p = 0.14 (47 informative chemicals), falling to 0.074 when also stratified by relationship (52 informative strata), indicating that much of the marginal difference reflects differences between chemicals rather than between genes within a chemical (Table 2, Figure 3).

*Relationship and sensitivity.* The difference was present for the activity relationship (risk difference 0.085; 0.030 to 0.132; n = 5,773) and absent for binding (-0.009; -0.057 to 0.084; n = 342). Broader activity definitions reduced it (lenient 0.023, 0.010 to 0.036, n = 6,867; unfiltered 0.027, 0.013 to 0.042, n = 7,213). The estimate was similar when restricted to chemicals with any curated gene record (S1: 0.066, 0.032 to 0.132, n = 3,151), to identifier-confirmed links (S2: 0.055, 0.024 to 0.094, n = 5,034), and excluding compound CTD interactions (0.064, 0.032 to 0.115, n = 6,115). Requiring at least two evaluable endpoints gave a larger but very imprecise estimate (0.114; -0.015 to 0.282; n = 545). Among assay families, only the Attagene (ATG) inducible-reporter family remained significant after Benjamini-Hochberg adjustment (ATG inducible reporter: 4 of 23 active observations CTD-positive, 17.4%, versus 32 of 3,253 not-active, 1.0%; risk difference 0.164; Fisher p = 9e-05, BH-adjusted p = 0.0016; Tox21 inducible reporter, BH-adjusted p = 0.083, did not reach significance); this rests on a small number of CTD-positive observations within that one family.

*Exploratory models.* The within-chemical association between activity and CTD representation was not clearly different from no association (odds ratio per 0.10 increase in A: 1.10, 95% CI 0.97 to 1.23 in the mixed model; 1.04, 0.91 to 1.18 with clustered standard errors) and did not change meaningfully when literature volume was added (Model B: 1.10, 0.98 to 1.24 mixed; same clustered estimate). The between-chemical association was positive without literature volume (mixed 1.87, 1.48 to 2.37; clustered 1.32, 1.20 to 1.45) but weakened with it (Model B mixed 1.39, 1.12 to 1.74). Literature volume was strongly associated with CTD representation (Model D, binary active flag: odds ratio per SD 3.52, 2.44 to 5.08 in the mixed model; 2.02, 1.73 to 2.36 clustered), whereas the number of curated genes added little (Model C clustered: 0.90, 0.51 to 1.56). The two model types disagreed most on the binary active indicator (Model D mixed: active OR 3.64, 1.28 to 10.36; clustered: 1.08, 0.30 to 3.85); the mixed models' gene random-effect variance is very large relative to the chemical random effect across all four model specifications (a separation-like pattern that motivated the post hoc extension in section 3.7), so these estimates are treated as unstable (Table 3, Figure 4). Because this literature measure is counted from CTD's own records, it is partly circular; section 3.8 repeats the analysis with independent attention measures. All model results are exploratory.

## 3.6 Sensitivity and validation analyses (post hoc)

*Chemical identity.* Excluding the FDA-flagged chemicals (Primary + Related risk difference 0.057, 95% CI 0.029 to 0.096) or keeping only identifier-confirmed CTD links (0.055, 0.026 to 0.100) did not change the direction of the main result (these intervals come from a separate bootstrap run, so they differ slightly from those in section 3.5). Of 221 Tier 2 chemicals, 25 met the analysis criteria (362 analyzable Primary + Related observations). None of their 15 active observations had a compatible CTD record, compared with 3 of 347 not-active observations (risk difference -0.009, -0.019 to 0.000). Pooling Tier 1 and Tier 2 gave 0.062 (0.031 to 0.104). The Tier 2 group is too small to support a separate conclusion.

*Model specification.* The within-chemical odds ratio per 0.10 increase in A was 1.10 (crossed mixed model), 1.04 (conditional logistic by chemical with gene-clustered errors) and 1.04 (two-way clustered logistic); all intervals included 1.

*Computational validation.* All 11 internal checks passed. Rerunning the processing code on the ToxCast file reproduced all 133,662 Tier 1 endpoint states and all 12,151 observations with no mismatches in activity, endpoint counts or CTD outcome. An independent graduate student in statistics re-ran the mixed-model and cross-validation scripts from the archived release on a different R installation (R 4.3.3) and reproduced the reported estimates (including the AUC gains of 0.043 and 0.037); this confirms that the results can be reproduced, not that the model choices are adequate.

*Further checks.* An estrogen/androgen receptor reference comparison and activity-definition variants (endpoint weighting, a two-active-endpoint requirement, redundancy groups) are in Supplementary Material S1; neither changed the conclusions.

*Detectable effect size (post hoc).* A simulation that keeps the observed design (6,115 observations, 523 chemicals, 222 active) and re-draws the CTD outcome of active observations suggests the Primary + Related comparison had 80% power to detect a true risk difference of about 0.07 to 0.08 if outcomes were moderately correlated within chemical (intra-chemical correlation 0.3; 75% power at 0.067, 86% at 0.08), which is the more realistic case, and about 0.035 if outcomes were independent across a chemical's observations. Smaller true differences would often be missed. This describes the design; it is not a power calculation for the observed result.

## 3.7 Further post hoc analyses: any CTD record versus a matching record

*Studied versus confirmed.* Literature volume was the strongest predictor of a pair having any CTD record (odds ratio 5.03 per SD, 95% CI 3.63 to 6.96; 164 of 6,115 observations). Activity was not clearly associated with having any CTD record in the mixed model (within-chemical OR 1.02 per 0.10 A, 0.94 to 1.11; between-chemical 1.12, 0.90 to 1.40), although the chemical-clustered logistic model found a small inverse between-chemical association (0.85, 0.77 to 0.94), so this null is model-dependent. Among the 164 observations with any CTD record (68 chemicals, 76 with a relationship-matched record), between-chemical activity was associated with a matching record (OR 1.64 per 0.10 A, 1.07 to 2.50; clustered logistic 1.35), within-chemical activity was not (0.99, 0.84 to 1.16), and literature volume was inversely associated (0.32, 0.13 to 0.75). This second step is thin (14 informative chemicals, 13 informative genes) and is exploratory only. The evidence-gap list contains 88 strict and 191 Primary + Related observations that are ToxCast-active with no CTD record of any kind; its top entries are in Table 5, and Table 6 summarizes it by chemical.

*Four further exploratory questions* (literature-adjusted expected representation, potency, cytotoxicity-burst concordance and food-use class; 29 tests in total) showed no clear effect. They are reported in Supplementary Material S1 and carry little weight.

## 3.8 Independent attention measures (post hoc)

The attention measures taken from PubMed and NCBI Gene (section 2.8) covered all 523 chemicals and 183 genes (6,069 chemical-gene pairs). Chemical-name queries matched no records for 32 of the 523 chemicals (6%), and gene literature counts ranged from 38 to 20,322 records. Co-mention was rare: only 3.7% of pairs had at least one paper mentioning both the chemical and the gene. The models reproduced the earlier estimates to within 0.00002.

Independent attention predicted a CTD record, but it did not remove the activity association. Observations with no co-mention had a CTD record in 57 of 5,885 cases (1.0%), compared with 14 of 195 (7.2%) with one to four papers and 5 of 35 (14.3%) with five or more (Figure 5A). In the mixed models, chemical attention (M1) had an odds ratio of 1.62 per SD (95% CI 1.09 to 2.40); this fell to 1.31 (0.87 to 1.98) once pair-level attention was added, and pair-level attention had an odds ratio of 1.34 per SD (1.11 to 1.61; chemical-clustered 1.25, 1.13 to 1.37) (Table 4). The between-chemical activity odds ratio was 1.87 (1.48 to 2.37) without attention, 1.90 (1.48 to 2.45) with chemical attention and 1.84 (1.42 to 2.38) with all three attention terms (clustered: 1.32, 1.30 and 1.32). This differs from the earlier model with the CTD-derived literature measure, where it fell to 1.39. The within-chemical activity odds ratio stayed close to 1 throughout (1.10, 0.97 to 1.23 without attention; 1.08, 0.96 to 1.21 with all three). Results were similar after dropping the two chemicals with more than 50,000 records and when restricted to identifier-confirmed links.

In cross-validated discrimination, with folds assigned by chemical, activity alone gave an AUC of 0.710 (95% CI 0.623 to 0.781), attention alone 0.687 (0.595 to 0.771) and both 0.730 (0.643 to 0.808). Adding activity to attention raised the AUC by 0.043 (0.009 to 0.077) (Figure 5B). Because folds held out chemicals but not genes, this measures generalization to new chemicals within the 183-gene panel, not to genes the models have not seen. The unadjusted AUC gain's interval excludes zero only narrowly (lower end 0.009), and the intervals for the three models overlap. The results suggest a modest chemical-level contribution from activity beyond independent literature attention; the gain was similar after use-class adjustment (section 3.9) but its interval then included zero, so the finding should be interpreted as exploratory.

Of the 205 ToxCast-active observations without a same-relationship CTD record, 180 (88%) had no gene-linked paper that also mentioned the chemical, and 25 (12%) had at least one; 8 of those 25 had a CTD record of another relationship type. This gene-linked count undercounts. A direct search of PubMed titles and abstracts for the chemical name and the gene symbol found no co-mention for 154 of the 205 observations (75%), and at least one for 51 (25%), 18 of them with five or more (for example curcumin with PTEN, 117 papers, and rutin with ACHE, 144). So most uncurated active pairs had no identifiable chemical--gene co-mention in this search, but about a quarter did; those pairs are co-mentioned but were not curated as the same relationship. The search used chemical names and gene symbols only and can miss chemical synonyms, alternative gene names, papers that describe a relationship in other terms, and content outside titles and abstracts, so 75% is best read as an upper bound on the share with no literature.

## 3.9 Adjustment for use class (post hoc)

The 523 chemicals were 438 flavorings (5,039 observations, 49 with a CTD record), 55 with another known use (709 observations, 16) and 30 with no technical-effect text (367, 11). Use class alone had little discriminating power (AUC 0.602, 95% CI 0.512 to 0.683). Adjusting for it changed the activity estimates little: the between-chemical odds ratio in the full attention model was 1.79 (1.36 to 2.36) with use class (clustered 1.40, 1.18 to 1.65), against 1.84 (1.42 to 2.38) without it, and the within-chemical odds ratio stayed close to 1 (1.08, 0.96 to 1.21). The pair-level attention odds ratio was also unchanged (1.35, 1.12 to 1.63). In cross-validation, attention plus class gave an AUC of 0.703 (0.609 to 0.778) and adding activity gave 0.740 (0.655 to 0.809); the gain was 0.037 (-0.003 to 0.078), against 0.043 (0.009 to 0.077) without class. By the rule written in advance, the chemical-level association therefore does not meet the robustness criterion: the odds ratio barely moved and the AUC gain was similar (0.043 before, 0.037 after), but the interval for the gain now includes zero (-0.003) where before it did not (0.009), so the two results differ very little.

---

# 4. Discussion

## 4.1 Principal findings

**Answer to the research question.** The pre-specified strict-level analysis did not show that ToxCast activity predicts a compatible CTD record at the gene level: the risk difference was small and its interval reached zero. Exploratory analyses at the broader level found a modest chemical-level association that independent literature attention did not explain but that did not meet our pre-stated robustness criterion after adjustment for use class (the gain was similar in size, 0.043 versus 0.037), and no gene-specific association. The hypothesis is therefore not confirmed at the gene level and is supported only exploratorily, as an observational and possibly confounded association, at the chemical level. The primary analysis describes strict relationship-level agreement; the broader analyses provide exploratory evidence, but they do not replace the primary analysis or establish the original hypothesis. The central finding of the study is the evidence-coverage gap discussed in section 4.2, and the chemical-level association is a secondary, exploratory observation.

At the strict level, a compatible CTD record was present for 6 of 104 ToxCast-active observations and for none of 350 not-active observations. The risk difference of 0.058 (95% bootstrap CI 0.000 to 0.127) was not distinguishable from chance in the within-chemical permutation test (p = 0.26), but only 3 chemicals were informative, so this is a statement about sample size as much as about biology. At the broader Primary + Related level, with 6,115 observations, active observations were more likely to have a compatible record (17 of 222 versus 59 of 5,893; risk difference 0.067, 0.033 to 0.115). The difference is modest, and its interval excludes zero. Agreement beyond chance was weak (kappa 0.10), and the within-chemical permutation test gave p = 0.14 (0.074 when also stratified by relationship), so the strict-level data do not show a gene-specific association. Prediction accuracy was evaluated only in the post hoc cross-validation of section 3.8.

The mixed models show where the difference comes from. Within a chemical, a gene with higher relative activity was not clearly more likely to have a CTD record (OR 1.10 per 0.10 increase in A, 0.97 to 1.23). Between chemicals, the association was positive (OR 1.32, 1.20 to 1.45 in the clustered logistic model and 1.87, 1.48 to 2.37 in the mixed model; the two differ in what they average over, see section 4.3). Literature volume counted from CTD's own records appeared to absorb it (OR 1.39 with that measure, which itself had an OR of 3.19 per SD), but that measure is partly circular, because a chemical with no CTD record has a value of zero. With attention measured independently in PubMed (section 3.8), the between-chemical association did not shrink (OR 1.84 to 1.90), and adding activity to attention improved cross-validated discrimination (AUC 0.730 versus 0.687; gain 0.043, 0.009 to 0.077); after adjusting for use class the gain was 0.037 (-0.003 to 0.078), so this result is suggestive, not firm. In plain terms, chemicals with more overall ToxCast activity tend to have more curated CTD evidence, but this study does not establish that the particular genes showing activity are the genes more likely to be represented in CTD. The chemical-level association is observational, potentially confounded, and did not meet our pre-stated AUC robustness criterion after use-class adjustment (the gain was similar in size), so it is exploratory support for the hypothesis at the chemical level only, and no support at the gene level.

## 4.2 Interpretation of evidence gaps

Of the active observations, 88 of 104 (84.6%) at the strict level and 191 of 222 (86.0%) at the Primary + Related level had no CTD record of any kind for the chemical-gene pair. A ToxCast hit with no curated footprint can mean a real effect with little published study, an assay artifact, or an effect that is real but not curated, and this study cannot tell these apart. It can only show that the experimental signal is largely absent from the curated literature. The PubMed check (section 3.8) narrows this somewhat: 154 of the 205 such observations (75%) had no identifiable co-mention of the chemical and the gene in a title or abstract, suggesting that limited identifiable literature coverage contributes to the observed evidence gaps. This is not proof that the relationships have not been studied: about a quarter were co-mentioned, and a search on chemical names and gene symbols can miss synonyms, alternative gene names and papers that use other terminology. Among the active observations, the identifier-only ones (10 at strict level, 14 at Primary + Related) have a record for the pair, but not of the matching relationship type. We count them as having a record for the pair that is not confirmed as the same relationship.

The two-part analysis in section 3.7 (post hoc, exploratory) separates pairs with no CTD record of any kind from pairs with a CTD record that may or may not match the ToxCast relationship. This differs from the PubMed split in section 3.8 ("no identifiable literature co-mention" versus "literature co-mention without a matching curated record"). Having a CTD record was driven by literature volume (OR about 5 per SD) and was not associated with activity (within-chemical OR 1.02). Given that a pair had any CTD record, between-chemical activity was associated with a matching record (OR 1.64 per 0.10 A, 1.07 to 2.50; chemical-clustered 1.35), while literature volume was inversely associated (OR 0.32). The second part rests on 164 observations with any CTD record and 14 informative chemicals, so it is a hypothesis for follow-up rather than a finding. Because the first part used any CTD record as its outcome and literature volume was counted from CTD records, that part of the analysis is partly circular, and the independent analysis in section 3.8 is the more reliable test. The evidence-gap list contains 88 strict and 191 Primary + Related ToxCast-active observations with no CTD record, ranked by activity, endpoint count and literature volume; Table 5 shows the top ten strict-level pairs as candidates for future curation, and Table 6 shows the chemicals with the most active targets lacking a CTD record, led by curcumin (64 active genes with no CTD record), octyl gallate (18) and sodium lauryl sulfate (11).

## 4.3 Limitations

*Assay coverage.* Agreement between the two reviewers on endpoint classification was moderate (43 of 65, kappa 0.49), so the Category A set carries real uncertainty. Three separate questions are involved: whether an assay measures a mapped human gene, whether its measured outcome corresponds to CTD binding or activity (assay-class labels, kappa 0.88), and whether a positive result reflects genuine biological activity rather than assay interference or cytotoxicity. Each is handled by a separate rule, but none can be confirmed endpoint by endpoint. In addition, 115 of the 198 genes (58%) are measured by a single ToxCast endpoint, so for most genes activity cannot be separated from assay-specific artifact. We do not claim that the assay panel gives comprehensive gene-level coverage.

*Model stability.* The gene random-effect variance was very large relative to the chemical variance in all of the exploratory models, a separation-like pattern. Several odds ratios, especially the binary-active Model D, are unstable (mixed OR 3.64 versus clustered 1.08), so mixed and clustered estimates are reported together and the models are exploratory. Only 76 observations are CTD-positive across 183 genes, so some genes almost never have a record; the direction of the odds ratios is more trustworthy than their size, and the within-chemical estimate (about 1.1, interval including 1) is the least certain. The mixed-model odds ratio is conditional on a typical gene, and with this much gene variance it comes out larger than the clustered logistic estimate, which averages over genes, so part of the gap between 1.87 and 1.32 is expected.

*Tier definitions.* Tier 1 identity is CAS-based; no name agreement check was performed (about 1,570 of 2,720 Tier 1 records do not match the DSSTox name after normalization). Whether format-only name matches count as matches, what counts as an unresolved qualification, and the absence of evidence and qualifier columns in the classified file are unresolved. The Tier 2 and oil-keyword rules were written after the tiering and before any results; the oil rule has known edge cases (oil-soluble chlorophyllin, mineral oil, epoxidized soybean oil) left unchanged, and end-to-end reproduction of the 2026-11-22 tiering run was not verified.

*Statistical power.* A post hoc simulation (section 3.6) shows the Primary + Related comparison could reliably detect a true risk difference of about 0.07 to 0.08 if outcomes were moderately correlated within a chemical (the more realistic case, since observations from one chemical are strongly clustered), and about 0.035 if they were independent. At the observed 0.067 the power under moderate correlation was about 75%, so the margin is not comfortable, and null results elsewhere (section 4.5) therefore do not exclude modest real effects.

*Chemical identity.* 97 of 523 chemicals (18.5%) entered through CTD rescue, 95 of them (18.2%) by exact name only. Restricting to identifier-confirmed links gave a similar but slightly smaller estimate (risk difference 0.055 versus 0.067).

*Literature bias and measurement.* The CTD-derived literature volume is circular, since a chemical with no CTD record has a value of zero; section 3.8 replaces it with PubMed counts, which have their own limits. Name queries on titles and abstracts miss synonyms and match generic words, so attention is measured with error, and that error leaves residual confounding that would make activity look more informative than it is. A gene2pubmed link means a paper is about the gene, not that it reports an interaction with the chemical, and the gene-linked count misses papers that are not indexed to the gene (curcumin and CYP2C19 have 8 title-or-abstract co-mentions but no gene-linked paper); the direct text search for evidence-gap pairs (section 3.8) has the same synonym limits. CTD curates from the same literature, so a positive attention-record association is expected. \"No CTD record\" should not be read as evidence of no effect or of safety.

*Population selection.* The 523 analyzed chemicals are those that were tested in ToxCast, linked to CTD and not excluded for identity, 13.5% of the 3,885 CAS-bearing records in the three FDA inventories (15.0% of the 3,495 unique CAS numbers; Table 1). They are better characterized than the inventory as a whole, so the results may not generalize to untested or little-studied food chemicals. The findings apply to the subset of FDA-listed chemicals represented in both datasets and should not be generalized to the full FDA food-use inventory.

*Chemical-level confounding.* The chemical-level activity association may reflect properties we did not adjust for: general assay promiscuity or residual cytotoxicity after burst filtering, chemical class or use, exposure, or toxicity that attracts both screening and research. Adjusting for a crude use class changed the odds ratios little but left the AUC gain with an interval that includes zero (section 3.9), so confounding by use class is not excluded. It is an association, not evidence that activity causes curation.

*Prediction estimates.* The AUC intervals come from bootstrapping pooled out-of-fold predictions by chemical. They do not include variation from refitting the models, from the choice of model, or from the fold assignment, so they may be too narrow; intervals that reflect the whole procedure would need the model fitting and cross-validation repeated inside each bootstrap resample (or nested cross-validation), which we did not do, and a statistician should check whether the reported intervals are adequate. The models were also chosen after earlier results were seen. Cross-validation held out chemicals but not genes, so it speaks to new chemicals within the existing 183-gene panel and not to genes never seen in training. As a check, an independent re-implementation of the unadjusted comparison (post hoc) reproduced the point estimates; across 100 random fold assignments the gain averaged 0.041 (range 0.024 to 0.061) and was always positive, and a bootstrap that repeated the cross-validation within each of 300 resamples gave a wider interval (0.007 to 0.135) that still excluded zero; with a different single fold assignment and no refitting, the lower end was about 0.000, so whether the unadjusted interval excludes zero depends on the split. This check was not repeated for the use-class-adjusted comparison. The 0.043 gain should be treated as suggestive.

*Incomplete quality-control steps.* One planned check was not performed: the restricted-assay-universe sensitivity analysis. The 30-chemical Dashboard spot check was run only as an automated page pull (CAS number matched for 30 of 30; names not judged by a person), and the 50-chemical Dashboard review had a single reviewer. The 60-chemical identity audit, the 65-endpoint assay review and the 11 computational checks (section 3.6) were completed, but the reliability of the CTD classification step rests on them alone.

*Multiplicity.* Many exploratory and post hoc analyses were run. Only the strict-level descriptive analysis was pre-specified as primary, and no correction for multiple testing was applied outside the family-level tests. The 0.043 AUC gain was itself chosen after earlier results had been seen, so the count of 29 tests understates how many times the data were examined.

*Scope.* ToxCast measures in vitro bioactivity, not toxicity or human exposure. CTD curates published findings, which lag behind and under-represent food-use chemicals.

## 4.4 Significance, implications and future directions

**Why the findings matter.** First, database silence is weak evidence: most active-but-uncurated pairs we examined (75%) had no identifiable chemical--gene co-mention in a PubMed title-and-abstract search, suggesting that limited identifiable literature coverage contributes to missing CTD records, although the search can miss synonyms, alternative gene names and relevant papers; a missing record is not evidence of no effect. Second, overall screening activity was modestly associated with curated evidence at the chemical level (exploratory; the gain did not meet our pre-stated robustness criterion after use-class adjustment) but not at the gene level, so a ToxCast hit may flag a chemical for a closer look but does not show which target to study. Third, the work offers curators and researchers a concrete, ranked list of candidate pairs (Table 5) and a reusable, openly documented way to examine research attention alongside experimental screening evidence. These are suggestions for where to look next, not evidence of harm.

Experimental bioactivity and curated literature evidence overlap only weakly for these chemicals, and what overlap there is tracks chemical-level activity together with literature availability, not gene-specific agreement. Neither source should be read alone, and a lack of literature should not be read as a lack of activity; the PubMed split suggests that curators could treat "no identifiable literature co-mention" and "literature co-mention without a matching curated record" separately.

Tables 5 and 6 show the top entries of the evidence-gap priority list, by pair and by chemical, which other groups could use to flag bioactive but uncurated chemical-gene pairs for review. Future work could also add more assays per gene and use updated CTD releases.

## 4.5 Does attention explain the overlap? Exploratory checks

Two sets of exploratory analyses asked whether research attention explains the overlap. The four exploratory questions in Supplementary Material S1 (29 tests, none significant) used the partly circular CTD-derived literature measure and small samples (17 CTD-positive active observations, 40 burst-flagged ones), so on their own they would suggest that attention carries the overlap. The independent analysis (section 3.8) reached a different conclusion: attention predicts a record, and chemical-level activity still showed a modest association beyond it (exploratory; the gain did not meet our pre-stated robustness criterion after use-class adjustment). We therefore do not conclude that attention fully explains the overlap. The results leave open the possibility that chemical-level screening activity contributes additional information, although this association remains exploratory and did not meet our pre-stated robustness criterion after use-class adjustment. Attention is the better guide to which specific genes have records (co-mention raises the record rate from 1.0% to 14.3%), and gene-specific activity adds little that we could detect, which agrees with the second step of the two-part analysis (section 3.7; odds ratio 1.64 per 0.10 A, 1.07 to 2.50). Two cautions apply: attention is measured with error, which would leave some attention effect in the activity coefficient, and chemical-level activity may stand in for properties such as toxicity that drive both screening activity and research interest, so it should not be read as biological agreement.

## 4.6 Conclusion

The primary, strict-level analysis describes weak agreement between ToxCast activity and compatible CTD records (6 of 104 active versus 0 of 350 not-active observations) and, with only three informative chemicals, cannot test the hypothesis. The broader analyses are exploratory and do not replace it. The main contribution is the evidence-coverage finding: most active-but-uncurated pairs had no identifiable chemical–gene co-mention in our search, so a missing curated record should not be read as absence of effect or evidence of safety. The chemical-level association is a secondary observation that is observational, possibly confounded, and did not meet our pre-stated robustness criterion after use-class adjustment. The findings apply to the subset of FDA-listed chemicals represented in both datasets (523 of the 3,885 CAS-bearing records in the three FDA inventories, 13.5%) and should not be generalized to the full FDA food-use inventory.

---

# 5. Use of AI assistance and human verification

An AI assistant was used in this project; the tool and a fuller account are in the repository file docs/AI_USAGE.md. Each use was logged when it happened in the project\'s dated decision log. The authors are responsible for the content. In summary:

*Identity screening, CAS-matched names (128 rows).* The AI screened the file text only and flagged 9 rows. V.M. checked all 9 and a random 10 of the other 119 against the CTD website (10 of 10 matched). The remaining 109 rows were screened by the AI only, with no independent human check of each row.

*Identity screening, name-only rescue candidates (105 of the 133 rescue candidates).* The AI read the names only. C.L. verified every flagged row and a random 10 of the rest. The unflagged remainder was screened by the AI only. The other 28 candidates were handled by identifier rules: 26 were excluded for conflicting identifiers and 2 were matched on DTXSID and name. The accepted name-only links are excluded in sensitivity analysis S2.

*Random identity audit (60 chemicals).* Two human reviewers labeled the 60 linked chemicals independently (0 errors; six initial \"unsure\" labels resolved against identifier chains). No AI model acted as a reviewer. Because the sample was drawn from the final analysis population, this is the main sample-based check on the AI-screened rows.

*50-chemical identity sample.* The AI assistant prepared the sample by script and ran an AI desk review of name equivalence for the 28 rows whose names differ, recorded in a column labeled as AI and not counted as an independent audit. One human reviewer (C.L.) then checked each chemical on the live CompTox Dashboard; there was no second reviewer, so no agreement statistic is reported. The 4 residual identity exclusions came from a Dashboard check by one author.

*Automated identity lookup.* The AI assistant wrote and ran a script that searches PubChem by CAS number and compares names, for 80 chemicals, and a second script that pulled the live Dashboard pages for the same 80 chemicals and compared CAS numbers and names as text. Neither involves any judgment by the AI, and both are reported as automated checks, not audits.

*Assay review.* Both independent endpoint reviews (65 endpoints) and the 19 assay-class compatibility labels were made by the two human authors, and V.M. adjudicated disagreements (endpoint agreement 43 of 65, 66.2%). No AI model acted as a reviewer.

*Code and analyses.* The AI assistant helped draft and run the analysis scripts (including the post hoc analyses), the figures, tables and PDF build, and the validation checks. Correctness rests on the 11 internal checks and on rebuilding all endpoint states and observations from the raw files with no mismatches (section 3.6); no separate human line-by-line audit of all code is claimed.

*Analysis plans.* The AI assistant drafted several analysis plans and post hoc analyses (the two-part analysis, the four exploratory questions, the independent-attention analysis and the use-class adjustment) at the authors\' direction or request; each is marked as AI-drafted in the decision log. The research question and hypothesis were set by the authors.

*Literature.* The AI assistant ran web searches to find prior work; the authors verified the references from PubMed.

*Writing.* The first drafts of the abstract, the Discussion and this statement were written by the AI assistant from the decision log and the saved results. The authors rewrote the Discussion (sections 4.1 to 4.5) in their own words. Later revisions that responded to external review comments, including wording changes to the abstract and Discussion, the reorganization into a main text and Supplementary Material S1, and this section, were made with the AI assistant\'s help. All numbers are traceable to saved output files.

---

<!-- TABLES:START -->
# Tables

**Table 1. Chemical identity and ToxCast funnel.** The 221 "excluded" at the tier split are Tier 2 (kept for sensitivity analysis), and the 23 regulatory-flagged chemicals are kept in the primary analysis. The final analysis population (523 chemicals) is described in section 3.1.

| Stage | In | Retained | Excluded |
|---|---|---|---|
| FDA source records carrying a CAS number | 3,885 | 3,885 | 0 |
| Collapse to unique CAS numbers | 3,885 | 3,495 | 390 |
| Match to a single DSSTox record (exact CAS, or exact after CAS-format normalization) | 3,495 | 3,441 | 54 |
| Exclude unresolved / source-qualifier identities | 3,441 | 3,373 | 68 |
| Exclude complex materials (UVCBs: oils, extracts, gums, polymers, proteins, etc.) | 3,373 | 2,941 | 432 |
| Split defined, matched chemicals into identity tiers (Tier 1 primary, Tier 2 sensitivity) | 2,941 | 2,720 | 221 to Tier 2 (kept for sensitivity analysis) |
| FDA regulatory-status flag (PROHIBITED, NLFG or DELISTED): flagged, not excluded | 2,720 | 2,720 | 0 (23 flagged, kept) |
| Tier 1 chemicals with ToxCast invitrodb v4.3 hit-call data (mc5-6, Aug 2024) | 2,720 | 831 | 1,889 |
| Tier 1 chemicals with at least one eligible gene-specific (Category A) ToxCast endpoint | 831 | 786 | 45 |
| Analysis population: eligible ToxCast result, accepted CTD link, no identity exclusion | 786 | 523 | 263 (no accepted CTD link, or identity exclusion) |

**Table 2. Agreement between ToxCast activity and a compatible CTD record.** Cells show observations with a compatible CTD record over all observations in the group; Obs. = observations; CI = confidence interval (chemical-clustered bootstrap); kappa = Cohen's kappa, agreement beyond chance (0 = none, 1 = perfect).

| Level | Activity definition | Obs. | CTD record, active | CTD record, not active | Risk difference | Bootstrap 95% CI | Cohen kappa |
|---|---|---|---|---|---|---|---|
| Strict | strict | 454 | 6 / 104 | 0 / 350 | 0.058 | 0.000 to 0.127 | 0.09 |
| Strict | lenient | 533 | 7 / 183 | 0 / 350 | 0.038 | 0.007 to 0.068 | 0.05 |
| Strict | unfiltered | 605 | 9 / 255 | 0 / 350 | 0.035 | 0.004 to 0.071 | 0.04 |
| Primary + Related | strict | 6,115 | 17 / 222 | 59 / 5,893 | 0.067 | 0.033 to 0.115 | 0.10 |
| Primary + Related | lenient | 6,867 | 33 / 1,001 | 59 / 5,866 | 0.023 | 0.010 to 0.036 | 0.04 |
| Primary + Related | unfiltered | 7,213 | 50 / 1,360 | 58 / 5,853 | 0.027 | 0.013 to 0.042 | 0.04 |

**Table 3. Exploratory models of CTD representation (Primary + Related level).** Odds ratios of a compatible CTD record. Model A: activity only; B adds literature volume; C adds literature volume and curated gene count; D uses binary activity. OR = odds ratio; CI = confidence interval; SE = standard error; SD = standard deviation. Estimates are unstable; see Limitations.

| Model | Term | Mixed model OR (95% CI) | Logistic regression OR (95% CI; chemical-clustered SE) |
|---|---|---|---|
| A: activity only | Within-chemical activity (per 0.10) | 1.10 (0.97-1.23) | 1.04 (0.91-1.18) |
| A: activity only | Between-chemical activity (per 0.10) | 1.87 (1.48-2.37) | 1.32 (1.20-1.45) |
| B: + CTD literature volume | Within-chemical activity (per 0.10) | 1.10 (0.98-1.24) | 1.05 (0.91-1.22) |
| B: + CTD literature volume | Between-chemical activity (per 0.10) | 1.39 (1.12-1.74) | 0.96 (0.82-1.11) |
| B: + CTD literature volume | Literature volume (per SD) | 3.19 (2.21-4.60) | 2.15 (1.75-2.64) |
| C: + literature volume and gene count | Within-chemical activity (per 0.10) | 1.10 (0.98-1.24) | 1.06 (0.91-1.22) |
| C: + literature volume and gene count | Between-chemical activity (per 0.10) | 1.39 (1.11-1.73) | 0.95 (0.79-1.14) |
| C: + literature volume and gene count | Literature volume (per SD) | 3.78 (1.81-7.90) | 2.38 (1.26-4.47) |
| D: binary activity + literature volume | ToxCast-active (binary) | 3.64 (1.28-10.36) | 1.08 (0.30-3.85) |
| D: binary activity + literature volume | Literature volume (per SD) | 3.52 (2.44-5.08) | 2.02 (1.73-2.36) |

**Table 4. Models with attention measured independently of CTD (Primary + Related level; post hoc).** Attention terms are log(1 + PubMed count), standardized: chemical (papers mentioning the chemical name), gene (papers linked to the gene) and pair (papers in both). Odds ratios (OR) of a compatible CTD record, with 95% confidence intervals (CI); SE = standard error; SD = standard deviation.

| Model | Term | Mixed model OR (95% CI) | Logistic regression OR (95% CI; chemical-clustered SE) |
|---|---|---|---|
| M0: activity only | Within-chemical activity (per 0.10) | 1.10 (0.97-1.23) | 1.04 (0.91-1.18) |
| M0: activity only | Between-chemical activity (per 0.10) | 1.87 (1.48-2.37) | 1.32 (1.20-1.45) |
| M1: + chemical attention | Within-chemical activity (per 0.10) | 1.10 (0.98-1.24) | 1.04 (0.91-1.19) |
| M1: + chemical attention | Between-chemical activity (per 0.10) | 1.90 (1.48-2.45) | 1.30 (1.15-1.46) |
| M1: + chemical attention | Chemical attention (per SD) | 1.62 (1.09-2.40) | 1.08 (0.74-1.57) |
| M3: + gene and pair attention | Within-chemical activity (per 0.10) | 1.08 (0.96-1.21) | 1.03 (0.91-1.17) |
| M3: + gene and pair attention | Between-chemical activity (per 0.10) | 1.84 (1.42-2.38) | 1.32 (1.17-1.48) |
| M3: + gene and pair attention | Chemical attention (per SD) | 1.31 (0.87-1.98) | 0.92 (0.63-1.33) |
| M3: + gene and pair attention | Gene attention (per SD) | 1.19 (0.35-4.03) | 1.87 (1.33-2.65) |
| M3: + gene and pair attention | Pair attention (per SD) | 1.34 (1.11-1.61) | 1.25 (1.13-1.37) |

**Table 5. Highest-ranked evidence-gap pairs at the strict level.** ToxCast-active chemical-gene observations with no CTD record of any kind, ranked by activity, number of endpoints and, for ties, little CTD literature. "PubMed papers mentioning both" counts PubMed titles and abstracts that contain both the chemical name and the gene symbol (0 means none found). The full ranked list is in the project repository.

| Rank | Chemical | Gene | Relationship | Activity A | Endpoints | PubMed papers mentioning both |
|---|---|---|---|---|---|---|
| 1 | Curcumin | CYP2C19 | activity | 1.0 | 2 | 8 |
| 2 | D&C Orange No. 4 | TTR | binding | 1.0 | 1 | 0 |
| 3 | Nonanoyl 4-Hydroxy-3-Methoxybenzylamide | CYP2C19 | activity | 1.0 | 1 | 0 |
| 4 | Nonanoyl 4-Hydroxy-3-Methoxybenzylamide | CYP2C9 | activity | 1.0 | 1 | 0 |
| 5 | Nonanoyl 4-Hydroxy-3-Methoxybenzylamide | CYP2D6 | activity | 1.0 | 1 | 0 |
| 6 | Isopropenyl Acetate | MMP9 | activity | 1.0 | 1 | 0 |
| 7 | 3,7-Dimethyl-1-Octanol | MMP9 | activity | 1.0 | 1 | 0 |
| 8 | Benzenethiol | SERPINA7 | binding | 1.0 | 1 | 0 |
| 9 | Furfural | PTPN13 | activity | 1.0 | 1 | 0 |
| 10 | Octyl Gallate | CYP1A2 | activity | 1.0 | 1 | 0 |

**Table 6. Chemicals with the most ToxCast-active genes that have no CTD record.** Counts are gene targets within this study's 198-gene panel; "no PubMed paper mentioning both" uses the direct title-and-abstract search. This is a list of where evidence is thinnest, not a ranking of hazard: broadly active chemicals such as curcumin may partly reflect assay interference, and activity is in vitro screening activity.

| Chemical | Active genes with no CTD record | Of these, no PubMed paper mentioning both | FDA use class | FDA status flag |
|---|---|---|---|---|
| Curcumin | 64 | 31 | unknown | none |
| Octyl Gallate | 18 | 18 | other known use | none |
| Sodium Lauryl Sulfate | 11 | 11 | other known use | none |
| Nordihydroguaiaretic Acid | 7 | 5 | other known use | prohibited with exceptions |
| Heptylparaben | 6 | 6 | other known use | none |
| Ethoxyquin | 6 | 6 | other known use | none |
| Farnesol | 6 | 4 | flavoring | none |
| Butyl P-Hydroxybenzoate | 5 | 5 | flavoring | none |
| 4-Methyl-7-Diethylaminocoumarin | 5 | 5 | unknown | none |
| Ext. D&C Blue No. 1 | 4 | 4 | unknown | none |

<!-- TABLES:END -->
<!-- TABLES:END -->

---

---

# Figures

![**Figure 1. Study workflow.** (A) The chemical population narrows from 3,885 FDA records to the 523 chemicals analyzed. (B) For each chemical–gene pair, ToxCast activity (active or not) is compared with whether CTD holds a record of the same relationship type, binding or activity. (C) The comparison is followed by permutation, bootstrap, sensitivity and validation checks and a post hoc test with independent literature counts.](../figures/fig0_workflow.png){width=100%}

![**Figure 2. Most ToxCast-active chemical-gene observations have no compatible CTD record.** Share of observations with a CTD record for the same relationship (blue), a CTD record for the pair but a different relationship only (orange), or no CTD record for the pair (grey), for ToxCast-active and not-active observations at the strict level (n = 104 and 350) and the Primary + Related level (n = 222 and 5,893).](../figures/fig1_coverage.png){width=100%}

![**Figure 3. Risk difference (active minus not active) in having a compatible CTD record, with sensitivity analyses.** Points are risk differences with 95% chemical-clustered bootstrap confidence intervals, at the strict level (top, descriptive) and the Primary + Related level (bottom, exploratory). Rows show the primary definition and variations in relationship type, chemical subset, identity confirmation, and cytotoxicity filtering.](../figures/fig2_risk_difference.png){width=100%}

![**Figure 4. Exploratory models of CTD representation.** Odds ratios (95% CI, log scale) from mixed models (blue) and logistic models with chemical-clustered standard errors (orange). Within-chemical activity shows no clear association; the between-chemical association weakens once literature volume is included, and literature volume has the strongest association. Model D uses binary activity; its estimates are unstable.](../figures/fig3_models.png){width=100%}

![**Figure 5. Independent literature attention and CTD records.** (A) Share of Primary + Related observations with a compatible CTD record, by the number of PubMed papers that are about the gene and mention the chemical (none, 1-4, 5 or more). (B) Cross-validated AUC (folds assigned by chemical; 95% chemical-cluster bootstrap intervals) for predicting a CTD record from activity alone, independent attention alone, and both. Adding activity to attention raised the AUC by 0.043 (95% CI 0.009 to 0.077). After use-class adjustment the gain was similar (0.037; 95% CI -0.003 to 0.078) but its interval includes zero, so our pre-stated robustness rule was not met.](../figures/fig4_attention.png){width=100%}

---

---

# Appendix A. Data provenance details

This appendix gives the full file-level detail summarized in section 2.2.

**FDA food-use chemical records**

The study population was drawn from three U.S. Food and Drug Administration (FDA) inventories: *Substances Added to Food*, formerly known as the Everything Added to Food in the United States database (EAFUS; U.S. Food and Drug Administration, 2026), the Select Committee on Generally Recognized as Safe (GRAS) Substances (SCOGS) inventory, and the Color Additives inventory. Records with a Chemical Abstracts Service (CAS) Registry Number numbered 3,277, 347 and 261 in these three files, respectively (Table 1); 3,276 of the 3,277 FoodSubstances records also passed CAS check-digit validation (section 3.1). The main file, `FoodSubstances.csv`, was downloaded on November 5, 2026; its header gives September 8, 2026, as the source's last-updated date.

The files used or retained for identity review were:

-   `GRASNotices.csv` --- source last updated November 2, 2026.
-   `SCOGS.csv` --- source last updated February 13, 2025.
-   `ColorAdditives.csv` --- source last updated August 14, 2026.

All four files were downloaded on November 5, 2026. These inventories represent distinct FDA information sources and are not assumed to describe equivalent regulatory statuses. The GRAS Notices file was retained for identity review only.

**Chemical identity mapping and DSSTox**

Chemical identifiers were harmonized using the EPA FDAFOODSUBS chemical list, `Chemical List FDAFOODSUBS-2026-11-21.csv`, exported November 21, 2026. This file was used to associate CAS Registry Numbers with DSSTox substance identifiers (DTXSIDs); DSSTox is described by Grulke et al. (2019).

A separate DSSTox chemical-characterization reference dump was retained locally for chemical identity review and cross-reference. The EPA FDAFOODSUBS mapping file and DSSTox reference dump were treated as distinct resources. A mapping obtained from the former was not considered independent validation by the latter.

**EPA ToxCast**

The primary ToxCast activity file was `mc5-6_winning_model_fits-flags_invitrodbv4_3_AUG2024.csv` (file designation: August 2024). Supporting assay annotation, target mapping, cytotoxicity, and analytical quality-control files carry August 2025 designations. Before integration, assay identifiers were compared across files. All 1,583 assay endpoint identifiers (*aeid*) in the hit-call file were present in both the annotation workbook (1,647 endpoints) and the target-mapping workbook, and the endpoint names agreed for all 1,583 endpoints matched by *aeid*. This establishes consistency of identifiers and names, not that data processing is identical across versions. Individual file designations were recorded.

Supplementary assay metadata were obtained from the supporting files listed below. Their individual file designations and dates were recorded:

-   `assay_annotations_invitrodb_v4_3_AUG2025.xlsx`
-   `assay_target_mappings_invitrodb_v4_3_AUG2025.xlsx`
-   `cytotox_invitrodb_v4_3_AUG2025.xlsx`
-   `analytical_qc_invitrodb_v4_3_AUG2025.xlsx`
-   `invitrodb_v4_3_release_note_21AUG2025.html`

The primary MC5--6 file and the supplementary metadata files have different file designations and dates; the identifier and name checks above were run before integration, and the version designation and provenance of each file were recorded.

The ToxCast program and its chemical library are described by Richard et al. (2016), and the data-processing framework by Filer et al. (2017).

**Comparative Toxicogenomics Database**

Curated chemical--gene interaction records were obtained from the Comparative Toxicogenomics Database (CTD). The downloaded files were:

-   `CTD_chem_gene_ixns.tsv.gz`
-   `CTD_chemicals.tsv.gz`

The interaction file contains chemical identifiers, gene identifiers, organism information, interaction descriptions, interaction actions, and PubMed identifiers. The chemical catalog contains chemical identifiers and cross-reference fields, including CAS Registry Numbers and DTXSIDs.

The CTD chemical--gene interaction file (`CTD_chem_gene_ixns.tsv.gz`) reports a generation date of October 29, 2026, at 12:43:06 EDT. The CTD chemical catalog (`CTD_chemicals.tsv.gz`) reports a generation date of October 29, 2026, at 12:27:38 EDT. These timestamps represent report-generation dates rather than independently verified download dates. The two files were retained as separate resources, and their respective generation dates were recorded in the project provenance documentation. CTD database update publications by Davis et al. (2025, 2026) provide background on the database and its curation.

**Data provenance and file integrity**

The original downloaded files were retained in their source directories. A SHA-256 checksum log was maintained with the project files to record file hashes and support subsequent verification of file integrity. Source-reported update dates, download or export dates, file-version designations, and original file locations are retained separately.

---

# Supplementary Material S1. Additional exploratory and sensitivity analyses

These analyses were moved out of the main text to keep the hierarchy of evidence clear. All are post hoc or exploratory, and none changes a conclusion in the main text.

*Four exploratory questions.* Literature-adjusted expected representation, potency, cytotoxicity-burst concordance and food-use class each showed no clear effect (29 tests in total, none significant). (i) Using only literature volume, chemical gene counts and relationship type, the expected representation of ToxCast-active observations (observed 14.0%, expected 15.3% for any CTD record) did not differ from not-active ones (mean residual difference -0.014, 95% CI -0.102 to 0.122). (ii) Among active observations, potency was unrelated to representation (adjusted OR 1.09 per log10 AC50, 0.54 to 2.18; 17 CTD-positive observations). (iii) Hits flagged as near or above the cytotoxicity burst (n = 40) were represented like not-active observations (2.5% versus 2.3% for any record), not like gene-specific actives (14.0%), and the adjusted gene-specific effect was not significant. (iv) The uncurated share of active observations was similar across FDA technical-effect classes (flavoring 90.3%, preservative 83.9%, emulsifier 93.3% versus 86.0% overall), with no class meeting the pre-stated evidence-dark rule. These are null results from small samples and do not rule out modest effects.

*Estrogen and androgen receptor (ER/AR) reference check.* EPA's literature reference calls covered 475 study chemicals for the estrogen receptor (ER) and 256 for the androgen receptor (AR), mostly as inactive. Among chemicals also measured on the estrogen receptor 1 gene (ESR1) in this study, 3 of 12 literature-positive chemicals were active compared with 1 of 35 literature-inactive chemicals; for AR the figures were 1 of 2 and 0 of 78. None of the higher-potency reference chemicals (5 for ER, none for AR) had an evaluable ESR1 result in this study. The agreement is in the expected direction but rests on very few positives, and it is not a validation of the CTD association.

*Activity-definition variants.* Weighting by endpoints instead of assay families gave the same estimate (risk difference 0.067, 0.035 to 0.115), because almost every observation rests on one assay family. Requiring at least two active endpoints left only 10 active observations (2 with a CTD record) and an imprecise estimate (0.188, -0.013 to 0.489). Only 87 of 6,115 observations involve more than one redundancy group, so a redundancy adjustment cannot change the picture.

---

# Data and code availability

Raw data are from public sources (U.S. FDA, U.S. EPA ToxCast and DSSTox, and the Comparative Toxicogenomics Database). They are not redistributed here because of their size and each source\'s terms; Appendix A and *docs/data_versions.csv* give every file\'s version, download date and SHA-256 checksum so they can be downloaded and verified. The following are public in the project repository (https://github.com/chloeli8350/signal-vs-record): analysis code (Python and R); derived analysis tables; the dated decision log, which records every analysis decision including those made after results were seen; pinned dependencies (renv.lock for R and requirements.txt for Python); and a README with step-by-step instructions to rebuild the derived tables from the raw files. The results in this paper correspond to release v1.0 of the repository (git tag v1.0), archived on Zenodo with the DOI 10.5281/zenodo.24667058 (the earlier tag step27_results_v1 marks the last results freeze before the text co-mention and identity-lookup checks).

---

# Author contributions

C.L. and V.M. set the research question and hypothesis. Both authors independently made the 65-endpoint assay review and independently labeled the 19 assay classes for compatibility with CTD (V.M. labeled blind to C.L.\'s labels), and V.M. adjudicated the disagreements. V.M. checked the AI-flagged CAS-matched identity rows and a random sample of the others against the CTD website. C.L. verified the AI-flagged name-only rescue rows and a random sample of the others, and checked the 50-chemical sample on the CompTox Dashboard. Two human reviewers independently labeled the 60-chemical identity audit. Both authors are responsible for the analysis decisions recorded in the decision log and for the content of this paper; section 5 states what the AI assistant did.

---

# Acknowledgments

We thank our mentor, Dr. Jayasundara, for guidance on this project, and a graduate student in statistics at the University of North Carolina at Chapel Hill for independently re-running our model and cross-validation code. We used only publicly available data from the U.S. FDA, U.S. EPA (ToxCast and DSSTox) and the Comparative Toxicogenomics Database.

---

---

# 6. References

Bibliographic records are maintained in the accompanying `references.bib` file. The final formatted reference list will be inserted during manuscript preparation.

---

**Research interpretation statement:** This study evaluates agreement between experimental screening evidence and curated literature evidence. Neither a ToxCast hit nor the absence of a CTD interaction record independently establishes human toxicity or safety.