# Writing change log: 02_revised_draft.md

Source: `input/draft_original.md`. Output: `02_revised_draft.md`. No number, statistic, CI, count, date, sample size, parameter, citation, name, table value or image was changed. References are copied unchanged. Inline `<!-- FLAG: ... -->` comments in the revised draft mark items for the authors; all flags are listed in Part C.

Word counts (whitespace tokens, HTML comments and table markup stripped): draft 6,880 total / 6,394 excluding references; revised 6,982 total / 6,496 excluding references. The revision is about 100 words longer, mainly because Methods and Discussion were split into labelled subsections and the Author contributions paragraph and a few cross-references were added. Redundant text was cut elsewhere. Abstract: draft about 355 tokens (about 330 words); revised about 319 tokens including the four bold labels (about 315 words). It remains slightly above the 250-300 target because every required number is retained.

## Part A. Figure and table renumbering (first appearance in the text)

| Old | New | Image file | Where first called out |
|---|---|---|---|
| Figure 1 | Figure 1 | image1.png | Section 2.1 |
| Figure 2 | Figure 2 | image2.png | Section 3.2, paragraph 1 (callout added; see change 29) |
| Figure 4 | Figure 3 | image3.png | Section 3.2, paragraph 3 |
| Figure 5 | Figure 4 | image4.png | Section 3.3 |
| Figure 6 | Figure 5 | image5.png | Section 3.4 |
| Figure 3 | Figure 6 | image6.png | Section 3.5 |

Tables 1-6 were already in order of first appearance and keep their numbers. Each new figure number equals its image file number. Image paths now read `input/media/media/imageN.png`, relative to `paper/ncisc_revision/`. Every in-text reference and caption was updated: "Figure 4" to "Figure 3" in 3.2; "Figure 5" to "Figure 4" in 3.3; "Figure 6A/6B" to "Figure 5A/5B" in 3.4; "Figure 3A/3B" to "Figure 6A/6B" in 3.5. The Table 3 caption's "see Limitations" now reads "see Section 5".

## Part B. Numbered change log

### Structure and moves

1. **Section order.** The draft's order was Intro, Methodology, Results, Discussion (with Limitations as 4.4), Conclusion (5), Data and code (6), AI use (7), Acknowledgments (8), Research interpretation statement (9). The revised order is Abstract, 1 Introduction, 2 Methods, 3 Results, 4 Discussion, 5 Limitations, 6 Conclusion, then Research interpretation statement (unnumbered, before back matter), Data and code availability, Use of AI assistance and human verification, Author contributions, Acknowledgments, References. The back-matter sections are unnumbered.
2. **Title block.** The title and subtitle moved into YAML metadata. Authors, affiliation, mentor and the repository line are kept verbatim as lines below it.
3. **Limitations moved out of Discussion.** Draft 4.4 became Section 5, a numbered list of the same eight items with bold lead-ins. Discussion now ends 4.1 with the pointer: "Several limitations qualify these findings; they are set out in Section 5." Draft 4.5 (Future directions) became 4.4. Wording tightened in items 1, 3, 5 (split into shorter sentences, "is measured" to "was measured" where describing what was done). Nothing was dropped. Example, item 3 before: "so attention is measured with error, leaving residual confounding that could make activity look more informative than it is; CTD curates from the same literature, so the attention--record association is expected and only the activity increment is informative." After: "so attention was measured with error. The resulting residual confounding could make activity look more informative than it is. CTD curates from the same literature, so an association between attention and a record is expected, and only the activity increment is informative."
4. **Draft 1.3 "Innovation and independence" dissolved.**
   - The three "innovations" became a neutral "three methodological contributions" paragraph at the end of 1.3 (now "Research question, hypothesis, and contributions").
   - The statement that the study was designed and executed by two high-school researchers without institutional data-science support moved to Author contributions (see change 30).
   - "All raw data are public; every estimate in this paper traces to saved results and an archived code release" moved to Data and code availability (only the traceability sentence was added there).
   - Removed: "an unusual level of inferential discipline for a study of this kind". Also changed "it delivers an applied, reusable product" to "it provides a ranked list ... and a scripted, checksum-verified pipeline that can be rerun".
5. **Intro merged and re-split.**
   - Draft 1.1 is now 1.1 "Background and knowledge gap".
   - Draft 1.2 plus the "Logical rationale" paragraph of draft 1.4 are merged into 1.2 "Conceptual framework".
   - The rationale repeated 1.2 almost sentence for sentence. Retained from it: the assay as a direct but imperfect measurement, and the conditioning-on-coverage point (now one sentence under the Hypothesis in 1.3).
   - 1.3 holds the research question, hypothesis, scope statement and contributions.
6. **Methods re-ordered and re-labelled (data, identity, activity, outcome, unit, inference, post hoc).**
   - 2.1 Study design and data sources (kept first; contents grouped by source, each with its date).
   - 2.2 Chemical identity; 2.3 ToxCast activity; 2.4 Compatible relationships (outcome); 2.5 Unit of analysis and measures (unchanged order).
   - 2.6 Pre-specification and analysis hierarchy: draft 2.7's first paragraph, moved ahead of the statistics.
   - 2.7 Statistical analysis: draft "Controls" items (i)-(iii) merged with draft 2.7's descriptive and model paragraphs (comparison group, descriptive tests, permutation null, bootstrap, mixed models).
   - 2.8 Sensitivity analyses, replication, and validation: draft items (iv)-(vii).
   - 2.9 Independent attention measures and predictive analysis (post hoc): draft 2.8, with the cross-validation description (draft item iii) merged in so it is described once.
   - Draft 2.6 ("Controls and repeated trials") came before the analysis plan it depends on. It is now split across 2.7 and 2.8; roman-numeral list items became labelled run-in paragraphs.
7. **Feasibility-rule outcome moved to Results.** Draft 2.7 stated the outcome (rule triggered; 6 CTD-positive observations; 3 chemicals with both outcomes; strict-level mixed model never fitted). Methods now states only the rule; 3.2 reports the outcome. All numbers are retained in 3.2 ("only 6 observations were CTD-positive, and only 3 chemicals and 3 genes exhibited both outcome values. No model was therefore estimated"). The wording "so the strict-level analysis is descriptive by design" is kept in 3.2.
8. **Methods roadmap sentence.** Draft: "Every methodological choice below maps directly onto one element of the hypothesis...". Now: "The methods follow the logic of the hypothesis: ... (2.6--2.9). Analyses are labelled pre-specified, exploratory, or post hoc; the hierarchy is given in Section 2.6." This also fixes the draft's cross-reference range "(2.5--2.8)", which no longer matched the new numbering.

### Abstract

9. **Abstract trimmed and structured** (Background, Methods, Results, Conclusions). All required numbers kept: 3,885; 523; 6,115; 6/104 vs 0/350; RD 0.058 (0.000--0.127); 17/222 vs 59/5,893; RD 0.067 (0.033--0.115); OR 1.10 (0.97--1.23); OR 1.32--1.87; AUC 0.687 to 0.730, gain 0.043 (0.009--0.077); 87% and 75%; 88 and 191. Cut or condensed: "Regulators, researchers, and the public increasingly rely on...", "with a fully reproducible, decision-logged pipeline" (now "ranked list ... as curation candidates"), "persisted with independent attention measures" (now "including with independent attention measures"), and sentence-level repetition of the method description. Also removed from the abstract: "We conducted the first relationship-level benchmark ... and quantified how much...". Reason: a priority claim does not belong in a quantitative abstract, and it is retained, hedged ("To our knowledge"), in the Introduction. Abbreviations defined at first use in the abstract: CTD, FDA, EPA, CI, OR, AUC.
10. **Abstract: 87% descriptor corrected to match the numbers.** Before: "87% of active pairs lacked a compatible CTD record, and 75% of those had no identifiable chemical--gene co-mention". After: "Of active pairs, 87% had no CTD record, and 75% of those lacked any identifiable chemical--gene co-mention". Reason: Section 3.5 gives 205/236 (86.9%) with no CTD record for the pair at all. Only 17 of 236 had a compatible record, so 219 (about 93%) lacked a compatible record. See flag 1. The same correction was made in 3.5 and 4.1.
11. **Abstract causal/overclaim wording.** Before: "indicating that database silence tracks missing literature, not demonstrated absence of effect". After: "Database silence appears to track missing literature more than demonstrated absence of effect."

### Tone

12. Removed "dangerously": "easily --- and dangerously --- read as reassurance" became "can easily be read as reassurance".
13. Removed "an unusual level of inferential discipline for a study of this kind" (1.3).
14. Removed "an honest answer that is itself a finding, because it localizes where the two evidence types do and do not inform each other". After: "This graded result localizes where the two evidence types do and do not inform each other."
15. "sharply": "attention predicted curation sharply" became "attention was strongly associated with curation" (3.4).
16. Causal wording softened:
    - "Pair-level co-mention raised the record rate 14-fold" became "was associated with a 14-fold higher record rate (1.0% vs 14.3%)".
    - "attention explains curation, but not all of the association" became "attention was strongly associated with curation but did not account for the whole association".
    - "attention is the dominant driver" became "a strong correlate" (flagged, flag 4).
    - "an observational statement" retained.
17. Other measured-tone edits:
    - "the data answer directly" removed (4.2).
    - "barely overlap" became "overlapped only weakly" (Conclusion).
    - "These results show why" became "Our results indicate that" (4.3).
    - "Most database silence therefore tracks missing literature" became "Database silence therefore appears to track missing literature more than demonstrated absence of effect" (4.1, flagged, flag 3).
    - "a missing database record is easily read as reassurance" shortened, as in change 12.
    - "Any rigorous comparison ... must therefore model research attention rather than merely note it" became "needs to model research attention rather than only note it".
    - "screening data may actually show" became "may show".
    - "never interpreted" became "is not interpreted" (1.3).
    - "yes, modestly and observationally" became "we found a modest association in observational data".
    - "The study provides a reproducible benchmark" became "We provide" (Conclusion).
    - "the key evidence" was left in the Table 4 note but flagged (flag 6).
18. **Blinding wording in the Introduction made consistent with Methods.** Before: "defined by blinded dual human review with adjudication". After: "dual human review (one reviewer blinded to the other's labels) with adjudication". The Methods and AI-use sections state only one reviewer was blind.

### Tense and voice

19. Methods now uses past tense and first-person "we" throughout. Examples: "The study uses a computational observational design" became "This was a computational observational study"; "we logged"; "We classified endpoints before examining any CTD data"; "Endpoints were classified before any CTD data were examined" became "We classified endpoints before examining any CTD data". The Methods intro ("the methods follow the logic...") is present tense, describing the paper.
20. Results were converted to past tense for findings ("Decomposition showed" became "Decomposition indicated"; "attention predicted" became "attention was"; "the gain was similar"; "the point estimate ... was stable" for "is stable"). Present tense was kept for statements about the tables/figures and for the candidate list ("We provide a ranked candidate list").
21. Discussion: findings in past tense ("overlapped weakly", "we found"); established facts and implications in present tense. First-person "we" replaces passive and "the data give" constructions where the agent is the authors. The AI-use section now says "We used an AI assistant ... The research question ... were ours" instead of "the authors'" (factual content unchanged).

### Clarity, definitions, small fixes

22. Abbreviations defined at first use: FDA, EPA (abstract and Intro), CTD (abstract and Intro), CI, OR, AUC (abstract and 2.9), MeSH (2.2), CAS (2.2), BH (2.8: "Benjamini--Hochberg (BH)"), aeids ("assay endpoint identifiers, aeids", 2.1), NCBI and E-utilities (2.9; the expansion comes from the draft's own reference title "Entrez Programming Utilities Help"), UVCB (Table 1 note: "substances of unknown or variable composition, complex reaction products, or biological materials"). Not expanded because the writing agent was not certain of the authors' intended wording: SCOGS, EAFUS, MC5--6, DSSTox, FDAFOODSUBS (flag 17).
23. Disambiguated "strict". The draft used "strict" both for the compatibility level (Primary only) and for the primary activity definition (Table 2 columns "Level: Strict" and "Activity definition: strict"). 2.3 and 2.4 now say "strict activity definition" and "strict compatibility level" explicitly, with a sentence in 2.4 distinguishing them. Table cell labels were left unchanged.
24. 2.3 clarified: "agreement 43/65" is now "reviewer agreement on 65 sampled endpoints 43/65" (the "65 sampled endpoints" comes from the draft's AI-use section).
25. 2.4: "one reviewer labeling blind" is now "one reviewer's labels were made blind to the other's" (wording taken from draft Methods item vii).
26. 2.5: the definition "active = A > 0" (draft stated it in 2.7) is now also given in 2.5, where A is defined.
27. 2.7 bootstrap sentence. Before: "a chemical-clustered bootstrap (2,000 resamples, fixed seed) provided all confidence intervals". After: "provided the confidence intervals for risk differences and AUC gains". Reason: the draft itself reports exact binomial CIs and model-based OR CIs (flag 8).
28. 2.9 title. Before: "(pre-registered post hoc)". After: "(post hoc)", with the body stating that the plan was time-stamped in the decision log before any counts were retrieved (flag 9). Also added "Attention terms entered models as standardized log(1 + count)", taken from the Table 4 caption, so the Methods describe the variables the Results use.
29. **Figure 2 had no in-text callout in the draft.** The draft cited Figure 4 (new 3) in 3.2 but never Figure 2. Added "Figure 2" in parentheses after "Table 2" in 3.2 paragraph 1. This is a pointer only; no content was added.
30. **Author contributions.** The draft has no contribution statement. The only supported content is the sentence in draft 1.3 (design and execution by the two authors, with mentorship, without institutional data-science support beyond the statistical replication), plus Dr. Jayasundara's role in the Acknowledgments. That sentence is used, with the remainder left as `[AUTHORS TO COMPLETE: individual contribution of each author, for example as CRediT roles.]`.
31. Typographical clean-up: removed escaped quotes and parentheses from the pandoc conversion; removed a stray soft hyphen in "observational­ly"; converted tables from grid tables to pipe tables with "Table N." caption lines in bold above each table and notes in italics below; converted the draft's heading bold markup to plain headings; kept "--" and "---" as in the draft so that diffs against the source are easy.
32. Several run-on sentences were split without changing content: 3.2 (three paragraphs: strict level; Primary + Related level; sensitivity and families), 3.5 (two paragraphs), 2.2 (two paragraphs), 3.4 (an "Three results emerged" lead-in). Topic sentences were added to 4.1 ("We found three principal results"), 3.3, and 3.5.
33. 3.1: "deliberately limited to chemicals represented in both datasets" became "limited by design". "These chemicals are better characterized than the inventory as a whole" is kept and cross-referenced to Section 5.
34. 3.5: the draft's "(Tables 5--6)" became "(Tables 5 and 6)". Added "The two counts overlap partly and are not additive" (flagged, flag 12; a derived statement, authors to confirm).

## Part C. Questions and flags for the authors (not resolved by the writing agent)

The main overclaim and consistency items are also marked inline as `<!-- FLAG -->` comments in the revised draft (several flags share one comment); items 16-26 are noted here only.

1. **87% descriptor.** The draft calls 87% the share of active pairs lacking a *compatible* CTD record (abstract, 3.5, 4.1). By its own numbers (3.5), 205/236 = 86.9% had no CTD record *of any kind*; 17/236 had a compatible record and 14/236 had a record of a different relationship type only. So about 93% (219/236) lacked a compatible record. The wording was changed to "no CTD record for the pair"; please confirm this was the intended statistic. The Figure 6B axis label in the image says "Active pairs with no compatible CTD record (n = 205)", which has the same mismatch. The Figure 6 caption (kept unchanged) repeats it. The research question (1.3) also refers to pairs that "lack a compatible record" while the gap analysis covers the 205.
2. **Priority claim** ("first" comparison, search dated 27 November 2026) rests on one search. Please confirm that the search strategy and results are archived.
3. **"Most database silence tracks missing literature" / "primarily a literature-availability gap".** The 75% (154/205) is described in the draft as an upper bound on the share with truly no literature, and the search covers titles and abstracts only. An upper bound cannot support "most" or "primarily". Curators work from full text, so the search could also miss co-mentions in full text, which would push in the same direction. Wording was hedged but the logic is flagged in 4.1 and 4.2. The Conclusion says "lacked even an identifiable chemical--gene co-mention in titles and abstracts" instead of "missing evidence" without qualification.
4. **"Attention is the dominant driver."** In 3.4, activity alone (AUC 0.710) outperformed attention alone (AUC 0.687), which is hard to reconcile with attention being the "dominant" correlate. Raw record rates (1.0% to 14.3%) are unadjusted. Wording changed to "a strong correlate".
5. **"Robust to all sensitivity analyses" (3.2).** From Figure 3: at the strict level the primary and several other intervals touch 0; binding-only is about 0 with no interval; at Primary + Related the "at least 2 evaluable endpoints" interval (n = 545, about -0.02 to 0.29) and binding-only interval span 0; the lenient and unfiltered risk differences (0.023, 0.027) are about a third of the primary 0.067. Wording kept as in the draft and flagged.
6. **"Key evidence that the association is not purely a literature-availability artifact" (Table 4 note).** This sits uneasily with Limitations 3 and 6 (measurement error in attention, residual confounding). Consider "is consistent with".
7. **Table 3, Model B clustered logistic.** The between-chemical OR falls from 1.32 to 0.96 (0.82--1.11) when CTD volume is added, which is full absorption. The text says only "partly absorbed" (mixed model 1.87 to 1.39). I added "mixed model" to the sentence to make that explicit.
8. **"Bootstrap provided all confidence intervals."** Draft 2.6(iii). Exact binomial CIs (3.2, identity audit) and model-based CIs for ORs are also reported. Please state the CI method for each.
9. **"Pre-specified" and "pre-registered" language.** The plan is in a dated decision log, not an external registry. Repository notes (CLAUDE.md) say the freeze tags were created in batches after the fact (e.g., `analysis_plan_v1`/`compat_v1`/`obs_table_v1` all 2026-11-25 22:01:30). The manuscript should say what evidence (commit timestamps) supports "designed before any activity--CTD comparison was run" and "time-stamped before any counts were retrieved". The draft's phrase "pre-registered post hoc" (2.8) is contradictory and was dropped; the Abstract's "pre-specified" was retained.
10. **"Four converging checks" (2.2)** but three are listed (60-chemical audit; 50-chemical Dashboard review; 80-chemical PubChem and Dashboard lookups). Repository notes also mention a 30-chemical Dashboard spot check run as a live pull (CAS only) and a manuscript limitations paragraph that "still says it was replaced by the PubChem lookup". Please reconcile the 50-chemical and 30-chemical figures.
11. **Table 3 note** refers to "earlier internal drafts" that cited 3.52; this is not reader-facing. Consider removing it from the manuscript.
12. **"88 strict + 191 broader"**: the lists overlap and are not additive. Check my inference: 222 - 17 - 14 = 191, and 191 + 14 extra strict pairs = 205 (all 205 have no record). 104 - 6 - 88 = 10 other-type at the strict level. Please confirm.
13. **"198-gene panel" vs "183-gene panel".** Table 6 caption says 198; 2.9 and 3.2 say 183 (Primary + Related level). Presumably 198 is the Category A gene set and 183 is the subset with Primary + Related observations; please state it explicitly.
14. **AI-use disclosure**: "logged ... in the repository decision log (docs/AI_USAGE.md)" names two different files. The tool name and version are not given. The disclosure does not say whether AI was used in preparing this revision. Contents were not softened or removed.
15. **Author contributions** is a placeholder (see change 30). The draft has no funding, competing-interest, or ethics (public data only) statements, which many venues require; none were added.
16. **Table 4 model labels** run M0, M1, M3 (no M2).
17. **Unexpanded abbreviations**: SCOGS, EAFUS, DSSTox, FDAFOODSUBS, MC5--6.
18. **References cited in the list but not in the text**: National Center for Biotechnology Information (2010), R Core Team (2024), U.S. Food and Drug Administration (2026). Not touched (another agent audits citations). Davis et al. (2026), "Update 2027", is cited as the CTD reference for an October 2026 release; the citation agent may want to verify it.
19. **Observation counts.** 6,115 observations (Primary + Related) versus 6,069 "pairs with complete data" in 3.4 (terminology "pairs" vs "observations"; 46 fewer). The validation check cites 12,151 observations and 133,662 Tier 1 endpoint states, which differ from the 6,115 and 7,213 used here; presumably these are all Tier 1 or all levels, but the manuscript does not say.
20. **Tier 3** is mentioned in 2.2 but has no row or count in Table 1 (the "exclude complex materials" row, 432, is presumably Tier 3).
21. **AUC bootstrap intervals are very asymmetric** (refit-aware 0.007--0.135 around a gain of 0.043; use-class-adjusted -0.003 to 0.078 around 0.037). Possibly correct, but worth a statistician's look, consistent with the "not done" item in repository notes.
22. **Binding risk difference** (-0.009, -0.057 to 0.084) at Primary + Related: n = 342 in Figure 3, but the strict-level binding estimate (n = 36) is 0 with no interval. Clarify how it was computed.
23. **Permutation p values** (0.26, 0.14, 0.074) are not significant and the text says so for the first; the "indicating" wording for 0.14 was softened to "suggests".
24. **Figure content** was not edited. Figure 6 embeds the title "Where ToxCast activity meets the curated literature: FDA-listed food chemicals"; Figure 3 shows an "at least 2 evaluable endpoints" row only in the lower panel, and uses "Strict level (Primary classes)" labelling. Figures 2, 4, and 5 were not inspected pixel by pixel against the text numbers.
25. **Dates**: the novelty search and the PubMed retrieval are both 27 November 2026; the FDA files were downloaded 5 November 2026 and the DSSTox export on 21 November 2026, but the CTD download date is not given (only the generation date, 29 October 2026). Data and code availability says "every file's ... download date" is recorded; consider giving the CTD download date in the text.
26. **Hypothesis wording** is kept in the future tense ("will have") as originally pre-stated. Some journals prefer "We hypothesized that...", which would be a trivial change.
