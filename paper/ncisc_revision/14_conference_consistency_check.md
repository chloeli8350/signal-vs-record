# 14 Consistency check: 11_conference_paper.md vs repository

Checked 2026-12-02, read-only (no repo file edited, no git write; Python run with `-I`; scratch script only in the session scratchpad).
Paper checked: `paper/ncisc_revision/11_conference_paper.md` (abstract, Sections 1-11, Tables 1-6, Fig. 1-6 captions, references).
Sources: `results/*.csv` (step13_2x2, step13_permutation, step13_identifier_only, step13_family_tests, step14_models, step26_models/auc/descriptive, step27_auc, step17_evidence_gap_priority, step28_text_comention, step34, step22, step20, feasibility_v1, funnel*, assay_review_agreement, ctd_rescue_review, identity_audit_v2_final, toxcast_version_check), `data/processed/obs_table_v1.csv` (recomputed 2x2 splits, 222 = 17/14/191, 154/33/18, Tables 5-6), `docs/decision_log.md`, `01_methodology_summary.md`, `07_consistency_recheck.md`, `13_citation_second_pass.md`. Fig. 1 and Fig. 6 images viewed; Fig. 4 image viewed; images 2, 3, 5 are unchanged since the 07 check (file time 2026-12-01 06:21) and were not re-viewed.

## 1. Summary

| Measure | Count |
|---|---|
| Items checked (each number, table cell, method statement, cross-reference, citation counted once) | 293 |
| Pass | 289 |
| Mismatches / inconsistencies flagged | 4 (3 repo mismatches, 1 internal inconsistency; all Low or Low-Med) |
| Numeric errors in abstract, tables, results | 0 |
| In-text citations without a reference entry | 0 |
| Reference entries never cited | 0 (19 cited, 19 listed) |
| Items not verifiable from the repo | 12 (section 3) |

All headline numbers (abstract, Tables 1-6, Sections 3.1-3.5, Discussion, Limitations) match the repo. Issues N1, N2, N3 (mostly), N4, N5, N6, N8 from `07_consistency_recheck.md` are fixed in this version.

## 2. Mismatches and inconsistencies

| # | Location | Paper text | Repo value | Source | Severity |
|---|---|---|---|---|---|
| 1 | 2.4 "Exploratory models" | "R (R Core Team, 2024; version 4.3.3 for the documented runs)" | Step 14 models (Table 3) were run on R 4.4; steps 26/27 (Table 4, AUC) and the independent reproduction on R 4.3.3. The log says "step 14 used 4.4". | `docs/decision_log.md` Amendment P plan (R version line), 2026-11-27 Amendment P results ("R 4.3.3 here"); `01_methodology_summary.md` section 7 | Low-Med. Suggest "R 4.4 for Table 3 models; 4.3.3 for Table 4 and the AUC analyses and the independent re-run". |
| 2 | 3.2 paragraph 3 | "stayed positive in every sensitivity analysis except binding-only (-0.009)" | Fig. 3 also shows the strict level, where the binding-only RD is 0.000 (0/35 vs 0/1), not positive, and the N>=2 strict subset has n = 1 (RD undefined). At Primary + Related every other variant is positive (S1 0.066, S2 0.055, simple-only 0.064, flagged-excluded 0.057, activity 0.085, lenient 0.023, unfiltered 0.027, N>=2 0.114). | `results/step13_2x2.csv` rows primary/binding and primary/N>=2; `results/step16_flagged_sensitivity.csv` | Low. Add "at the Primary + Related level". |
| 3 | Abstract and 4.1 | "OR 1.30--1.32 in clustered logistic and 1.84--1.90 in mixed models ... without CTD-derived literature volume" | The two ranges use different model sets. Mixed 1.84-1.90 includes M2 (1.904, not shown in Table 4); the same M2 clustered estimate is 1.364 (1.228-1.515), outside "1.30-1.32". Shown models (M0, M1, M3) give clustered 1.319, 1.300, 1.319, so the range is right for the models in Table 4. | `results/step26_models.csv` M2_plus_gene_attn rows | Low. State "models M0, M1, M3" or write 1.30--1.36. |
| 4 | 2.1 vs 2.6, Section 8 | "integrated public data from four sources (Fig. 1)" | The paper uses a fifth source (PubMed / NCBI Gene gene2pubmed, retrieved 27 Nov 2026; 2.6, 8, Table 4-6). Fig. 1 panel C names "Independent PubMed attention". Internal inconsistency only. | `docs/data_versions.csv` (PubMed rows), `01_methodology_summary.md` section 1 | Low. "four sources for the primary analysis, plus PubMed for the post hoc attention analyses". |

Cosmetic notes (not counted as mismatches):
- Table 6 is cut at 10 chemicals; Ext. D&C Blue No. 1 (4 genes) ties with (-)-sclareol and Sudan I (also 4). Recomputed from `obs_table_v1.csv` + `step28_text_comention.csv`. Carried over from 07 N9.
- Fig. 1 image panel B reads "compared per chemical-gene pair" while the text uses "observation" as the unit (pair = distinct chemical-gene combination, so this is defensible).
- Limitation 1 says the endpoint-review kappa is "moderate" (0.49); the 3-category kappa is stored as 0.489 (`step20_annotation_agreement.csv` labels it "Category A vs not", which is the stale label noted in 01 section 10; the paper text correctly says "categorical calls").

## 3. Could not verify from the repo

1. Statistician identity, UNC affiliation, and that the re-run used "a different R installation" (log: name deliberately not recorded; author-reported, consistent with log 2026-11-30).
2. Independence and blinding of the dual assay and class reviews (files record both reviewers, not blinding; log says Reviewer 2 labels blind). Reviewer order is unreconciled in the log.
3. "Human verification of every AI-flagged identity row plus random samples of unflagged rows": the number of verified rescue rows is in no file (01 section 3).
4. Zenodo DOI 10.5281/zenodo.24667058 resolving (tag `v1.0` exists; DOI author-supplied).
5. Davis et al. 2026 ("Update 2027") and other reference details: relied on `13_citation_second_pass.md` and author-verified log entries; not re-checked. EPA reference ("Version 14 ... 3 September 2025") is flagged in the log as not confirmed to contain invitroDB v4.3; the methodology summary gives release 2025-08-21.
6. Novelty statement dating ("PubMed and web searches, 27 November 2026"): only the PubMed query is dated 2026-11-27 in the log (12 results); the web-search date is not recorded.
7. Characterizations of prior work (Hu, Oki and Edwards, Kosnik et al. 3,237 shared chemicals / 285 genes, Karmaus, Arowolo and Suvorov): Kosnik counts are author-verified per log; the rest are external.
8. "Time-stamped in the decision log before any counts were retrieved" (Amendment P): supported by log text; the plan commit and tag `amendmentP_prereg_v1` are absent from this clone (01 section 9). Amendment Q ordering is git-verifiable (tag `amendmentQ_prereg_v1` exists).
9. Step 35 numbers (mean 0.041, range 0.024-0.061 over 100 fold assignments, refit bootstrap 0.007-0.135; 300 refit resamples not stated in the paper): only in the decision log and the script output, no saved results file. The paper discloses this.
10. Figs. 2, 3 and 5 images were not re-viewed (unchanged since 07, which verified them); abstract word count (changelog says 245) and page fit of the docx/pdf were not checked.
11. 2.2 "All unconfirmed cases were polymers, resins, oils, or mixtures": matches the log wording; the 10 unconfirmed include proteolytic enzymes and a pyrazine isomer mixture (loose fit, noted in 07).
12. Hash and date registration claims (2.1, 8): `docs/data_log_raw.txt` and `docs/data_versions.csv` exist and hold the FDA/DSSTox and ToxCast/CTD/PubMed files per 07 and 01; individual hashes not re-computed.

## 4. Items that passed (grouped)

- Abstract: 3,885; 523; 6,115; kappa 0.09-0.10; 6/104 vs 0/350; RD 0.058 (0.000-0.127); six records from three chemicals; 17/222 vs 59/5,893; 0.067 (0.033-0.115); within OR 1.10 (0.97-1.23); AUC 0.710/0.687/0.730; gain 0.043 (0.009-0.077); 0.037 (-0.003 to 0.078); 205 (92%); 75%; 191 (88 strict).
- Table 1 (all 10 rows) and 3.1 text (786, 705, 523, 13.5%, 15.0%, 250 = 47.8%): `funnel.csv`, `funnel_stage2a/2b.csv`, `funnel_ctd_link_v2.csv`.
- Table 2 (all 6 rows: n, cells, RD, CI, kappa) and 3.2 text (exact CIs 2.1-12.1% and 0-1.0%, permutation p 0.26 / 0.14 / 0.074, activity RD 0.085 (0.030-0.132), binding -0.009 (-0.057 to 0.084), n = 545, ATG 17.4% vs 1.0% BH p 0.0016): `step13_2x2.csv`, `step13_permutation.csv`, `step13_family_tests.csv`.
- Table 3 (11 rows x 2 model types) vs `step14_models.csv`; Table 4 (8 rows x 2) vs `step26_models.csv`; 3.3 and 3.4 text ORs, 1.0% / 7.2% / 14.3% (57/5,885, 14/195, 5/35), 6,069 pairs, 15-fold (14.7).
- 3.5: 222 = 17/14/191 (7.7/6.3/86.0%), 220 pairs, 205 (92.3%), 154/33/18 (75/16/9%), 51 co-mentioned (11 with another-relationship record; 3 + 6 + 5 split verified), 191 = 189 pairs, 88 strict subset, Table 5 (10 rows incl. curcumin-CYP2C19 = 8) and Table 6 (10 rows, e.g. curcumin 64/31, octyl gallate 18/18, SLS 11/11) recomputed.
- Methods: 292 endpoints / 198 genes; 43 of 65, kappa 0.49; 342 of 2,126; 19 classes, 18/19, kappa 0.88; 97 of 133 (95 + 2); audit 0/60 (CI 0-6.0%); 48 + 2 of 50; 80 / 70 / 67; 15 of 15; 1,583 aeids; 10,000 permutations; 2,000 / 1,000 resamples; 11 checks; 133,662 and 12,151 rebuilt with 0 mismatches; 29 tests; 183-gene panel; tag `amendmentQ_prereg_v1`; Amendment Q rule wording.
- Discussion and Limitations: 58% / 115 of 198 (0.581); 0.043 vs 0.037; 0.95-0.96 clustered with CTD volume; about 1% outcome (1.24%); 76 and 6 positives; RD 0.067 vs 0.023-0.027; curcumin 64.
- Abstract vs Results vs Discussion vs Conclusion: same denominators (222, 205, 191, 88, 104), same AUC and OR values; no stale 236 / 87% figures.
- Figure captions: Fig. 1 (3,885 to 523; image matches Table 1 and shows 92%), Fig. 2 (n = 104, 350, 222, 5,893), Fig. 3, Fig. 4 (image shows Models A-D, mixed vs clustered, as captioned), Fig. 5 (0.043 (0.009-0.077)), Fig. 6 (image shows 17/14/191 and 154/33/18, n = 222 and 205 = 14 + 191).
- Cross-references (Sections 2.4, 2.5, 2.6, 3.2, 3.4, 3.5, 5, 7) all resolve; figures and tables first cited in order; placeholders: only the intentional "[AUTHORS TO COMPLETE ...]" in Section 9.
- Citations: all 19 reference entries are cited in text (Arowolo and Suvorov; Bates; Davis 2025, 2026; Doktorova; Filer; Grulke; Hu; Karmaus 2016, 2017; Kosnik 2019; Kosnik and Reif; Maglott; NCBI 2010; Oki and Edwards; R Core Team; Richard; U.S. EPA; U.S. FDA), and no in-text citation lacks an entry. Bibliographic details were not re-audited here (see `13_citation_second_pass.md`).
