# Change log: 11_conference_paper.md (conference version of 06_final_paper.md)

## Counts
- Abstract: 245 words (whitespace count, label excluded; limit 250). Single paragraph.
- Body text (Sections 1-11, excluding title block, abstract, keywords, captions, tables, references): about 5,150 words (06: about 5,450).
- Rough fit test (pandoc to docx, two columns, 10 pt, letter, 0.75 in margins, tables at 7.5 pt, all figures at column width, LibreOffice) gave 11 pages. Tables wrapped badly in single-column cells; with proper table sizing and wide figures spanning both columns the result will be shorter, but 9 pages is not assured. See flags.

## Structure
- Title, subtitle, authors, affiliation, Mentor line, code/data line as requested; "(presenting author)" dropped from the author line; code/data line uses the reference paper's "Code and derived data:" label. Keywords copied from the reference text.
- Abstract: the structured Background/Methods/Results/Conclusions abstract (about 336 words) was rewritten as one paragraph. Cut: instrument versions (invitroDB v4.3, October 2026 release; kept in Methods), CI detail on the strict-level proportions, and the 6,069-pair detail. All retained numbers are from 06; the pre-specified and post hoc labels are kept.
- Section order now: 1 Introduction, 2 Methods, 3 Results, 4 Discussion, 5 Limitations, 6 Conclusion, 7 Use of AI Assistance and Human Verification, 8 Data and Code Availability, 9 Author Contributions, 10 Acknowledgments, 11 Research Interpretation Statement, References.
- Headings: "Fig. N." captions; "Table N." bold lines kept above tables; in-text "Figure N" became "Fig. N".

## Merged / cut (no number, table, figure or limitation removed)
- Intro: 1.1-1.3 merged into 1.1 (background and gap) and 1.2 (concept, question, hypothesis, contributions). Cut the closing "Two things are therefore missing..." sentence (restates the gap) and shortened the contributions paragraph.
- Methods: 2.3, 2.4, 2.5 (activity, compatible relationships, unit and measures) merged into new 2.3 with italic run-in labels; 2.6 and 2.7 (pre-specification, statistics) merged into new 2.4; old 2.8 became 2.5; old 2.9 became 2.6. Removed the opening roadmap paragraph (kept one sentence). Methods content otherwise kept, including all parameters.
- Results: removed the roadmap paragraph. Text otherwise unchanged except terminology fixes below.
- Discussion: old 4.1 to 4.4 became 4.1 (principal findings plus relation to the research question) and 4.2 (implications and future directions). Dropped repeated numbers (the 205/222 and AUC figures are not quoted twice), the repeated "25% co-mentioned" sentence in the research-question paragraph, and some framing sentences.
- Limitations: all 12 items kept; wording unchanged except "pairs" to "observations" in items 9 and the Table 5 note.

## Cross-references renumbered
- Hierarchy: Section 2.6 to 2.4; Sensitivity/Fisher: 2.8 to 2.5; AUC/bootstrap: 2.9 to 2.6; Author Contributions "Section 2.8" to 2.5; "Use of AI assistance and human verification" to Section 7 (two places); Hypothesis "Section 1.2" self-reference removed; "Section 5" (limitations) unchanged; Sections 3.2, 3.4, 3.5 unchanged. Stale "2.2, 2.3, 2.4, 2.6--2.9" roadmap removed.

## Terminology and abbreviations
- "Pair" now means a distinct chemical-gene combination; "observation" is the counted unit (definition added in 2.3). Changed "pairs" to "observations" where the count is of observations (Section 1.2 research question, 2.6, 6, limitation 9, Table 5 caption and note, Fig. 6 caption, 4.1). The hypothesis and the 220/189 distinct-pair counts keep "pair".
- Clarified in 4.1 that "pair-level co-mention" is the gene-linked-papers-mentioning-the-chemical measure of 3.4 (the 1.0% vs 14.3% comparison).
- Abbreviations defined at first use in the body: EPA, FDA, CTD, EAFUS, SCOGS, DSSTox, ROC (spelled out with AUC), SD. The expansions of EAFUS (Everything Added to Food in the United States), SCOGS (Select Committee on GRAS Substances) and DSSTox (Distributed Structure-Searchable Toxicity) are new text; please confirm.
- "Cohen's kappa [κ]" defined where first used in Methods. Headings for Sections 7-11 are in title case.

## Not changed
Section 7 text is verbatim from 06. Author Contributions placeholder kept verbatim. All tables (values, notes) are copied from 06; only the two "pairs" to "observations" wording changes in the Table 5 caption and note. References identical to 06. Figure paths and order identical; figure width attributes are inherited from the single-column version.

## Flags for the authors
1. Page fit is at risk: total content (about 5,150 body + 818 caption + 1,040 table + 535 reference words, 6 figures) is about 25% longer than the earlier 9-page paper (6,154 words). If it spills over, the next candidates are Methods 2.2 (identity checks), Limitations wording, and Tables 3 and 4 (each 8 to 11 rows).
2. "[model and version: authors to confirm]" is not in 06, so it is not in this file; Section 7 names the AI as "Claude, Anthropic" with no version.
3. Open issues in 08 (reviewer history, "pre-specified" wording, Table 5 vs Table 6 definitions, kappa 0.49) are unchanged and still apply.
4. The earlier conference paper's abstract headline (236 pairs, 87%) is superseded by 06's 222 observations (205, 92%); this file follows 06.
