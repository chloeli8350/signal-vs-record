# Do High-Throughput Screening Hits Agree With Curated Literature?

## A coverage-aware comparison of EPA ToxCast and the Comparative Toxicogenomics Database for FDA-listed food-use chemicals
**Author:** [Your name]  
**Institution:** [Your school]  
**Study status:** Preliminary data audit and data harmonization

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

[Describe CAS validation, placeholder exclusion, DTXSID mapping, ambiguous identities, and manual review.]

## 2.4 ToxCast data processing

[Describe assay-level records, hit-call interpretation, replicate handling, assay-family aggregation, and quality control.]

## 2.5 CTD data processing

[Describe human-organism filtering, gene identifier handling, interaction-action classification, and PubMed evidence.]

## 2.6 Defining compatible biological relationships

[Specify which ToxCast assay target types can be compared with which CTD interaction types.]

## 2.7 Statistical analysis

[Specify the observational unit, activity score, mixed-effects logistic regression, covariates, and sensitivity analyses.]

---

# 3. Results

## 3.1 Initial data coverage

The initial FDA FoodSubstances dataset contained 3,970 records. Of these, 3,276 had a valid CAS Registry Number (format and check-digit validated), 691 carried FDA placeholder identifiers (beginning with 977), 2 had no identifier, and 1 failed check-digit validation. Of the 3,276 chemicals with valid CAS numbers, 3,038 (92.7%) mapped to a DSSTox substance identifier through the EPA FDAFOODSUBS list, 914 (27.9%) were represented in the ToxCast MC5–6 hit-call file, and 1,117 (34.1%) matched the CTD chemical catalog by CAS or DTXSID. A total of 508 (15.5%) were represented in both.

## 3.2 Chemical identity validation

[Report validated identities, ambiguous mappings, unmatched records, and exclusions.]

## 3.3 ToxCast assay coverage and bioactivity

[Report assay coverage, chemical–gene coverage, and activity summaries.]

## 3.4 CTD curated interaction coverage

[Report curated human chemical–gene interaction coverage and interaction types.]

## 3.5 Association between ToxCast activity and CTD evidence

[Report model estimates, uncertainty intervals, and sensitivity analyses.]

---

# 4. Discussion

## 4.1 Principal findings

[Interpret the main findings in relation to the research question.]

## 4.2 Interpretation of evidence gaps

[Discuss experimental signals without compatible curated records and the limitations of interpreting missing literature evidence.]

## 4.3 Limitations

[Discuss assay coverage, chemical identity uncertainty, publication bias, curation practices, and limitations of in vitro assays.]

## 4.4 Implications and future directions

[Discuss how the framework could support transparent evidence prioritization and future investigation.]

---

# 5. References

Bibliographic records are maintained in the accompanying `references.bib` file. The final formatted reference list will be inserted during manuscript preparation.

---

**Research interpretation statement:** This study evaluates agreement between experimental screening evidence and curated literature evidence. Neither a ToxCast hit nor the absence of a CTD interaction record independently establishes human toxicity or safety.