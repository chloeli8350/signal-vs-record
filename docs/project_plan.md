# Project plan, timeline and budget (draft for the application)

Draft prepared 2026-11-27 by Claude from the repository record. The authors should check every line and edit it into their own words. Items in [brackets] need the authors.

## Title and question
**Do High-Throughput Screening Hits Agree With Curated Literature?** A coverage-aware comparison of EPA ToxCast and the Comparative Toxicogenomics Database (CTD) for FDA-listed food-use chemicals.
Question: to what extent is ToxCast bioactivity associated with the presence of a compatible curated chemical-gene interaction record in CTD?

## Project components
1. **Chemical identity (Part 1).** Link FDA *Substances Added to Food* records to EPA DSSTox by CAS number; tier by identity confidence; audit 60 random links (0 errors). Output: 2,720 Tier 1 chemicals.
2. **ToxCast processing (Parts 2-3).** Load invitrodb v4.3 hit calls; classify 292 gene-specific endpoints on 198 genes; review 65 sampled endpoints by two human reviewers; classify cytotoxicity-burst hits.
3. **CTD processing and crosswalk (Part 4).** Load human chemical-gene interactions; link chemicals by CAS, with a documented name-rescue step (97 accepted links) and identity exclusions.
4. **Compatibility crosswalk (Part 5).** Label the 19 assay classes as Primary, Related or incompatible with CTD relationship types (two reviewers, kappa 0.88); build the observation table (523 chemicals, 6,115 observations).
5. **Analysis (Part 6).** Descriptive agreement with bootstrap and permutation tests; exploratory mixed models; sensitivity analyses; post hoc extensions (hurdle model, evidence-gap table, four exploratory checks), all labelled as such.
6. **Validation and reproducibility.** 11 computational checks, automated tests, SHA-256 data versions, decision log with dated amendments, and a git tag at each freeze point.
7. **Paper and figures.** Manuscript, three tables, three figures, reference list, AI-use statement.

## Timeline (what actually happened, from the decision log and git tags)
| Dates (2026) | Work |
|---|---|
| Nov 5 | FDA files downloaded |
| Nov 21-22 | EPA/DSSTox list exported; identity tiering and cleanup; ToxCast activity and cytotoxicity rules written |
| Nov 23 | Assay review (65 endpoints), eligibility frozen, ATAD5 correction |
| Nov 24 | CTD crosswalk, identity exclusions, analysis-plan freeze, rescue candidates triaged |
| Nov 25 | Identity audit, compatibility labels, observation table, steps 13 and 14 |
| Nov 26-27 | Post hoc extensions (steps 17-26, including the independent PubMed attention analysis), validation, figures, manuscript, references |
| Nov 28 | Rewrite Discussion; second PubMed query; Vivek checks prior-work abstracts; PDF review |
| Nov 29 | Mentor review (Dr. Jayasundara) [confirm] |
| Nov 30 | Apply revisions; final read-through; format check; clean PDF |
| Dec 1 | Submit paper and abstract (STEM Wizard) [confirm portal] |
Future work after submission (not funded or scheduled): newer CTD release; more assays per gene; tiered Tier 2 sensitivity analysis; ER/AR reference-chemical case study.

## Budget
| Item | Cost |
|---|---|
| Data (FDA, EPA ToxCast and DSSTox, CTD): all public and free | $0 |
| Software (Python, R, lme4, pandoc, git): open source | $0 |
| Computing: authors' own computers [confirm] | $0 |
| AI assistant access (Claude) | [authors to fill in actual cost, or $0 if none] |
| Printing, if a paper copy is requested | [estimate] |

## Other important details
- **No human or animal subjects.** Only public, aggregate data; no ethics review needed [confirm with the organizers].
- **AI use** is disclosed in the paper (section 5), the decision log and the methods; the authors made the research question, hypothesis and all reviews.
- **Pre-registration.** Rules were written and tagged before results were viewed; where that was not true, the decision log says so.
- **Limitations** (small strict-level sample, CAS-only identity, exploratory models) are stated in the Discussion.
- **Reproducibility.** Raw data are not committed (public sources, versions and hashes in `docs/data_versions.csv`); scripts, seeds and results are in the repository.
- **Mentor:** Dr. Jayasundara [first name, affiliation and what guidance was given: authors to add].
