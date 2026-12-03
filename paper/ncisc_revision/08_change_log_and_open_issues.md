# Change log and open issues: NCISC research paper (final pass, 2026-12-01)

Deliverables: `NCISC_research_paper.docx` and `NCISC_research_paper.pdf` (built from `06_final_paper.md` by `build_docx_pdf.py`).
Your original is untouched at `input/draft_original.docx`. No analysis, results file, frozen rule or tag was changed. The repo, not the draft, was treated as the source of truth.

## Update 2026-12-02 (your decisions)

- **Headline = no compatible record (92%, 205/222).** Abstract, 4.1 and Figure 1 now lead with it. Figure 1's result box was regenerated (`make_fig1.py`; the old box said 86%). The 86% (no record of any kind) stays in Section 3.5 only.
- **Reviewer history:** kept as written (the paper says dual independent human review); this remains author-reported, not something the repo files can show.
- **"Pre-specified":** restored in the abstract. I kept the two accurate qualifiers in 1.3 and 2.6 ("primary plan pre-specified, later additions post hoc"; hierarchy "follows the dated amendments"), because the decision log records the hierarchy being extended during revision.
- **AI disclosure: not changed.** I did not use the shorter wording ("strictly … script refinement, formatting, and language editing", model "Claude 3.5 Sonnet") because it contradicts `docs/AI_USAGE.md`, and the model version is not recorded anywhere. The accurate disclosure and the bracketed "[model and version: authors to confirm]" stay. No other section was altered to match the shorter wording.
- **References checked by web search (standard search; direct DOI resolvers are blocked here):**
  - NCBI E-utilities: citation form confirmed ("Entrez Programming Utilities Help [Internet]. Bethesda (MD): National Center for Biotechnology Information (US); 2010-"); reference updated.
  - FDA: the "Substances Added to Food (formerly EAFUS)" inventory and the hfpappexternal.fda.gov portal exist (launched 26 June 2018); the exact `?set=FoodSubstances` link was not opened. Added "Accessed November 2026".
  - EPA invitroDB: the figshare record 6062623 exists and lists version 14 (3 September 2025), but its page title reads "invitrodb version 4.2". EPA states v4.3 was released in August 2025. I reworded the reference to the record's real title and version; that v14 contains v4.3 is **not confirmed**: please open https://doi.org/10.23645/epacomptox.6062623.v14 once.
  - R Core Team: the citation format is confirmed, and R 4.4.0 was released 24 April 2024, so "2024" fits R 4.3.3/4.4.x. `renv.lock` still says R 4.6.1, which is unresolved.
- Resolved from the list below: items 1, 7 (kept "November 2026"), 10 (partly). Items 2 and 3 are settled by your decisions. Item 9 (AI tool and model naming) remains open.

Supporting reports in this folder: `01_methodology_summary.md`, `02_writing_changelog.md` (26 flags, full before/after wording), `03_consistency_report.md` (first check of your draft), `04_critic_review.md`, `05_citation_audit.md`, `07_consistency_recheck.md` (second check of the merged paper).

## Part 1. Change log

### A. Facts I changed (each one differs from your draft: please confirm or reverse)

| # | Where | Before (your draft) | After | Why / source |
|---|---|---|---|---|
| 1 | Abstract, 3.5, 4.1, 4.2, 4.3, Conclusion | "236 active pairs (222 + 14 additional strict pairs): 17 (7.2%) / 14 (5.9%) / 205 (86.9%)"; "87% had no compatible record" | 222 active observations: 17 (7.7%) / 14 (6.3%) / 191 (86.0%). 205 (92%) lack a *compatible* record; 191 (86%) have no record *of any kind*. 75% (154/205) is unchanged. | `results/step13_identifier_only.csv` has 222 = 17/14/191. The 104 strict actives are inside the 222, so there were no "14 additional" pairs; 205 = 14 + 191. "87%" matched nothing in the repo. I re-ran the counts myself. |
| 2 | Figure 6 (was Figure 3) | Panel A showed 17 / 14 / 205, n = 236 | Redrawn: 17 / 14 / 191 (n = 222); panel B 154 / 33 / 18 (n = 205) | The original figure had no script in the repo. New script `make_fig6.py` rebuilds it from `results/` files. |
| 3 | Abstract, 4.2 | "between-chemical OR 1.32–1.87 across models" | "1.30–1.90 in models without CTD-derived literature volume" | The old range left out Models B and C (mixed 1.39; clustered 0.95–0.96). |
| 4 | 3.2 | "robust to all sensitivity analyses" | Direction held in all; shrank to 0.023–0.027 (lenient/unfiltered); interval includes 0 for ≥2 endpoints (n = 545) and binding | Your own Figure 3 and Table 2. |
| 5 | 2.1 | "files downloaded 5 November 2026" | "files obtained in November 2026" | No record of 5 Nov in the repo; earliest logged FDA date is 21 Nov (`docs/data_log_raw.txt`). |
| 6 | 2.1, 6 | "every file's … SHA-256 logged in `docs/data_versions.csv`" | ToxCast/CTD/PubMed in `data_versions.csv`; FDA and DSSTox in `docs/data_log_raw.txt` | The FDA and DSSTox hashes are not in `data_versions.csv`. |
| 7 | 2.2 | "four converging checks … automated PubChem and Dashboard lookups (70 confirmed)" | Three checks, described precisely: 50-chemical check is single-reviewer and drawn before the clean-up; Dashboard CAS agreed for 80; PubChem confirmed 70 (second rule added after a first run gave 67) | Decision log 2026-11-29; `step34_pubchem_lookup.csv`. |
| 8 | 2.2 | Tier 3 = "named oils/complex materials"; "97 accepted of 133" | Tier 3 also covers unresolved/no-unique-match records; 95 of the 97 accepted by name only, 2 by identifier | `funnel.csv`, `ctd_rescue_review.csv`. |
| 9 | 2.3 | "two-reviewer adjudicated review … agreement 43/65, κ = 0.49" | Made explicit that it was a 65-endpoint sample of flagged endpoints and that κ is for the categorical calls | The 0.49 is not a Category A-vs-not kappa (see open issue 6). |
| 10 | 2.6, 2.8 | All sensitivity analyses and validation labelled "pre-specified … designed before any activity–CTD comparison" | Pre-specified: 3 activity definitions, S1, S2, ≥2 endpoints, compound exclusion. Post hoc: flagged-chemical exclusion, Tier 2, repeated folds, refit bootstrap, the 11 checks | Decision log (Amendments M, O; step 35). |
| 11 | 2.7 | "Fisher exact p values were not used"; "bootstrap provided all confidence intervals" | Fisher used only for family-level tests; bootstrap (2,000) gave RD and κ intervals; exact intervals for proportions; Wald for ORs; AUC intervals 1,000 resamples | `step13_2x2.csv`, `step13_family_tests.csv`, `26_attention_models.R`. |
| 12 | 2.8 | "Family-level replication" | "Family-level comparison" (Fisher test per family, BH) | It was not a replication. |
| 13 | 2.8 | Rebuild described as one of the 11 checks | 11 checks plus a separate rebuild (12,151 rows, of which 6,115 analyzable); statistician reproduced computations, not a model review | `step20`, `step22`, decision log 2026-11-30. |
| 14 | Table 1 | "(MC5–6, Aug 2024)" | "(MC5–6)" | v4.3 was released Aug 2025 (`data_versions.csv`); "AUG2024" is only in a file name. |
| 15 | Table 3 | 9 rows; footnote about "earlier internal drafts" | Model C literature-volume and gene-count rows added (3.78, 0.82 mixed; 2.38, 0.90 clustered); footnote replaced by a source line | `step14_models.csv`. Figure 4 plots the Model C row that was missing. |
| 16 | 3.3 | Absorption described for the mixed model only | Also states clustered 1.32 → 0.96 | Table 3. |
| 17 | 3.4 | "6,069 pairs"; "no co-mention" | "6,115 observations, 6,069 distinct pairs"; "gene-linked paper mentioning the chemical" | `step26_descriptive.csv`. |
| 18 | 3.4, 5 (limitation 4) | "point estimate, not the interval, was stable" | Gain ranged 0.024–0.061 (mean 0.041) over 100 fold assignments; refit bootstrap 0.007–0.135; intervals not recomputed per assignment | Decision log 2026-11-29 (step 35 output is printed only, not saved). |
| 19 | 3.5 | "14-fold"; "88 strict and 191 broader pairs" | "about 15-fold" (0.97% vs 14.3%); 191 observations (189 distinct pairs), of which 88 are strict | The 88 are a subset of the 191. |
| 20 | Table 6 | "198-gene panel"; "no CTD record" | "183-gene analysis panel"; caption now says it counts observations with an other-type record too | Table 5 and Table 6 used different definitions (curcumin 56 vs 64). See open issue 5. |
| 21 | 6 | "pinned dependencies" | Python pinned in `requirements.txt`; R versions not pinned in `renv.lock` | `renv.lock` pins only renv. |
| 22 | 7, Author contributions | "designed and executed independently by two high-school researchers"; log "in the decision log (docs/AI_USAGE.md)" | Contributions stated by task, including AI drafting/running code; log location fixed; sentence added that AI also restructured and copy-edited this version | `docs/AI_USAGE.md`. |
| 23 | 1.1 | Arowolo & Suvorov cited for "a small set of genes accounts for a large share of the literature" | "can concentrate on a small number of well-known molecules and mechanisms and leave many chemically sensitive genes underexplored" | The source supports this, not the quantified "large share". |
| 24 | References | See `05_citation_audit.md` | "C. J. Mattingly" (both Davis entries); Davis 2026 marked advance online publication; Doktorova full title; "tcpl" lower case; Richard first seven authors | Checked against PubMed. |
| 25 | 2.7, 2.9, 2.1 | R, NCBI E-utilities and FDA references were listed but never cited | In-text citations added | Citation audit. |
| 26 | 1.3, 2.1, 2.2, 2.3, 3.2, 3.5, 6 (after the second consistency check) | "hierarchy fixed in advance"; "full analysis plan pre-specified"; "none was mis-matched to a wrong compound"; "kept its direction in every sensitivity analysis"; "14 of them"; "logged … download date before any analysis"; "every estimate traces to saved results" | "hierarchy follows the dated amendments"; "primary plan pre-specified, later additions post hoc"; clause deleted; "stayed positive except binding-only (−0.009)"; "11 of these"; "date (source-reported or added to the log)"; exceptions listed (step 35 output is printed only; step 12b needs the raw CTD file); strict definition retained 342 of 2,126 actives | `07_consistency_recheck.md` (59 of 68 checks pass, 6 wording failures, 3 unverifiable; no numeric errors). |

### B. Wording, structure and tone (no numbers changed)

Full before/after quotes are in `02_writing_changelog.md`. In brief:
- Sections now run Abstract, Introduction, Methods, Results, Discussion, Limitations (own section 5), Conclusion, then interpretation statement, data/code, AI use, author contributions, acknowledgments, references.
- Figures renumbered in order of first appearance (old 1, 2, 4, 5, 6, 3 became 1–6). Figure 2 now has an in-text call-out.
- Abstract rebuilt as Background/Methods/Results/Conclusions (about 330 words). "First benchmark" removed from the abstract (kept, hedged, in the Introduction). Added κ 0.09–0.10 to support "agreement was weak".
- Self-praise and rhetoric removed ("unusual level of inferential discipline", "dangerously", "an honest answer that is itself a finding"). Causal verbs softened ("raised" became "was associated with"; "dominant driver" became "strong correlate"; "key evidence" became "consistent with").
- Methods reordered; past tense and "we" throughout; abbreviations defined; "strict" disambiguated (compatibility level vs activity definition); the feasibility-rule outcome moved to Results.
- Limitations expanded from 8 to 12 items (new: evidence-gap measure and no baseline, reviewer reliability, power and unperformed checks, ToxCast interference and CTD scope; item 4 and 8 sharpened).
- One sentence added in 2.6 listing exploratory analyses that gave null results and are only in the repo.

### C. Deliberately not changed
Every table value other than those above, all figures except Figure 6, all reference content other than the corrections listed, the hypothesis, and the research interpretation statement.

## Part 2. Open issues that need your decision

Ordered by importance. Items marked (D) are decisions only you can make; (R) means the repo should be fixed rather than the paper reworded.

1. **Which headline gap number leads (D).** I report both: 92% (205/222) lack a *compatible* record; 86% (191/222) have no record of any kind. Your Figure 1 already says 86%. Pick one for the abstract and use it everywhere; the 75% co-mention figure belongs to the 205.
2. **Who the assay reviewers were (D, high sensitivity).** The 2026-11-23 decision-log entry names an AI model as reviewer 1 of the 65 endpoints. Later entries (2026-11-27, 2026-11-29) record your statement that both reviewers were human, and labels in data files were changed on 2026-11-29. The reviewer order (Vivek first or Chloe first) and one ATAD5 discrepancy are still unreconciled. The paper says "dual independent reviews". Both of you should be certain this is accurate and be ready to explain the correction history to judges. Likewise the 60-chemical audit's two reviewer columns are identical in the file (κ = 1.0), so independence cannot be shown from the files.
3. **"Pre-specified" wording (D).** Freeze tags were created in batches after the fact, the Amendment P pre-registration commit and tag (`3acf8d4`, `amendmentP_prereg_v1`) are not in this repo, and scripts 13/14 existed before Amendments J/K were committed. I kept "pre-specified" only for items the methodology document supports and softened the abstract to "recorded in a dated decision log". Decide whether to keep "pre-specified" at all.
4. **"Independently executed" (D).** I rewrote the independence claim to match `docs/AI_USAGE.md`. Confirm the contributions paragraph is accurate and fill in individual roles (placeholder `[AUTHORS TO COMPLETE]`).
5. **Table 5 vs Table 6 definitions (R).** Table 6 still counts observations that have a record of another relationship type (curcumin 64). Under Table 5's definition curcumin is 56 and Ext. D&C Blue No. 1 drops out of the top 10. Fix `scripts/22_paper_tables.py` and regenerate, or keep my caption note.
6. **Kappa 0.49 (D/R).** It is the multi-category kappa (43/65 raw). `results/step20_annotation_agreement.csv` labels it "Category A vs not"; the first-pass check recomputed that comparison as 50/65, κ 0.55. The log also gives both 44 and 45 of 65 endpoints moved out of Category A, and the 38 unsampled flagged endpoints were moved to B without review. Decide how much of this to state in the paper.
7. **Download date (D).** If a 5 November record exists, restore it; otherwise keep "November 2026".
8. **Repo gaps behind "traces to saved results / rerunnable" (R).** `renv.lock` pins only renv (not lme4, survival, sandwich); step 35 output is printed, not saved; the derived CTD parquet is neither committed nor registered; FDA/DSSTox hashes are not in `data_versions.csv`. Either fix these or keep the softened wording.
9. **AI disclosure (D).** The paper does not name the AI tool or version (the repo replaced the name with "AI model" on 2026-11-29). `docs/competition_rules.md` says no AI rules were found. I recommend naming the tool and version and stating what you reviewed, and I added a bracketed line about this revision for you to confirm.
10. **Citations (D/R).** Crossref and doi.org were blocked, so DOIs were checked through PubMed only. Not fully verified: EPA invitroDB DOI `.v14` (title and version), FDA URL and date, NCBI book, R Core Team year (the log gives R 4.3.3 and 4.4; `renv.lock` says 4.6.1). Davis 2026 is real but advance-online. Kosnik 2019 overlaps your "first" claim, so keep the hedge and archive your 27 Nov search.
11. **Reviewer-style statistical points not applied (D).** See `04_critic_review.md` B6–B13. Notable ones: the lower CI bound 0.000 at the strict level is a bootstrap artifact with three informative chemicals; activity alone (AUC 0.710) beat attention alone (0.687); the use-class-adjusted OR is not reported; conditional vs marginal ORs differ because gene variance is about 58. I added wording and limitations but did not change any analysis.
12. **Not done (as the repo's own notes say).** Restricted-assay-universe sensitivity analysis; a statistician's review of the model and AUC intervals (the reproduction covered computations only); reconciling the 30-chemical Dashboard spot check with the limitations text in the repo manuscript.
13. **Format (D).** The abstract is about 330 words; check the competition limit. Funding, competing-interest and ethics (public data only) statements are absent. Hypothesis is in future tense as originally pre-stated.
14. **Housekeeping.** Figures 1, 3, 4 and 5 are your original images; I checked their numbers against the repo but did not redesign them. Add a decision-log entry for this revision if you want it recorded (I did not edit `docs/decision_log.md`).
