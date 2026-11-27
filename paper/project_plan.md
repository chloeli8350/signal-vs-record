---
title: "Project Plan, Timeline and Budget"
---

# Do High-Throughput Screening Hits Agree With Curated Literature?

**Authors:** Chloe Li, Vivek Mav (Green Level High School) **Mentor:** Dr. Jayasundara

## 1. Question and approach

We asked whether chemical-gene pairs for U.S. Food and Drug Administration (FDA)-listed food-use chemicals with stronger ToxCast screening activity are more likely to have a matching record in the Comparative Toxicogenomics Database (CTD), and whether research attention explains any agreement. The study is computational: it uses only public data and no human or animal subjects.

## 2. Project components

| # | Component | What we did | Output |
|---|---|---|---|
| 1 | Chemical identity | Linked FDA food-substance records to the EPA DSSTox database by CAS number, tiered them by identity confidence, and audited 60 random links (0 errors) | 2,720 high-confidence chemicals |
| 2 | ToxCast processing | Loaded EPA ToxCast v4.3 hit calls, classified endpoints as gene-specific or not (65 sampled endpoints reviewed by both authors), and handled cytotoxicity | 292 gene-specific endpoints on 198 genes |
| 3 | CTD processing | Loaded human chemical-gene interactions, linked chemicals by CAS with a documented name-rescue step, and excluded four identity problems | 523 analysis chemicals |
| 4 | Matching relationship types | Labeled 19 assay classes as compatible with CTD binding or activity records (two reviewers, kappa 0.88) and built the observation table | 6,115 chemical-gene-relationship observations |
| 5 | Primary analysis | Descriptive agreement with bootstrap and permutation tests | Risk difference, kappa, intervals |
| 6 | Exploratory models | Mixed-effects and clustered logistic models, with sensitivity analyses | Odds ratios by model |
| 7 | Independent literature attention | Counted PubMed papers per chemical and gene and tested whether activity adds information beyond them | Cross-validated prediction results |
| 8 | Use-class adjustment and validation | Adjusted for FDA use class and checked co-mentions directly in PubMed | Robustness findings and corrections |
| 9 | Evidence-gap list | Ranked ToxCast-active pairs with no CTD record as candidates for curation | 88 strict and 191 broader pairs |
| 10 | Quality control and write-up | Automated tests, a dated decision log of every analysis choice, figures, tables and the paper | Manuscript, reproducible code |

## 3. Timeline (2026)

| Dates | Work |
|---|---|
| Nov 5 | FDA files downloaded |
| Nov 21-22 | EPA/DSSTox chemical list exported; identity tiering and cleanup; ToxCast activity and cytotoxicity rules written |
| Nov 23 | Assay review (65 endpoints) and eligibility rules fixed |
| Nov 24 | CTD linking, identity checks, analysis plan fixed |
| Nov 25 | Identity audit, relationship labels, observation table, primary and model analyses |
| Nov 26-27 | Post hoc extensions (independent PubMed attention, use-class adjustment, validation), figures, tables, manuscript, references |
| Nov 28 | Rewrite Discussion; check prior-work abstracts; review PDF |
| Nov 29 | Mentor review |
| Nov 30 | Apply revisions; final read-through; format check; final PDF |
| Dec 1 | Submit paper and abstract |

## 4. Budget

| Item | Cost |
|---|---|
| Data (FDA, EPA ToxCast and DSSTox, CTD, PubMed): public and free | $0 |
| Software (Python, R, pandoc, git): open source | $0 |
| Computing: the authors' own computers and free cloud tools | $0 |
| AI assistant access (Claude) | [AUTHORS: enter the actual cost, or $0] |
| Printing, if a paper copy is requested | [AUTHORS: estimate] |
| **Total** | [AUTHORS: sum] |

## 5. Other important details

- **Ethics and data:** Only public, aggregate data were used. No human or animal subjects, so no ethics review was needed [AUTHORS: confirm with the organizers].
- **Pre-specification and honesty:** Analysis rules were written and time-stamped before results were examined wherever possible. Analyses added after results were seen are labeled post hoc in the paper, and errors found along the way were corrected and recorded.
- **AI use:** Claude assisted with code, analysis plans and drafting; both authors made the assay and compatibility reviews. The paper's section 5 states exactly what was AI-assisted.
- **Reproducibility:** Data versions and file checksums were recorded, code uses fixed random seeds, and automated tests reproduce the frozen results.
- **Main limitations:** Small strict-level sample (6 matching records), CAS-based identity checks only, noisy literature counts, and exploratory models. These are stated in the Discussion.
- **Mentorship:** Dr. Jayasundara [AUTHORS: add first name, affiliation and the guidance provided].
