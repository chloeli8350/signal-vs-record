# Author Contributions: repo check (2026-12-02, read-only)

Text checked: the supplied 4-sentence Author Contributions paragraph (replacing Section 9 of `11_conference_paper.md`).
Rating scale: Supported / Partly / Contradicted / Not verifiable. "Log" = `docs/decision_log.md`.
Caveat: git authorship shows who pushed, not who wrote. 93 commits are by `chloeli8350` (many are merges and uploads of AI-session branches), 14 by `VivekM234`, 109 by `Claude`.

## Sentence 1: "Chloe Li led the study's execution, including data collection and processing, computational analysis, coding, assay and relationship-compatibility reviews, and interpretation of results."

| Element | Rating | Evidence |
|---|---|---|
| Led execution | Partly | Chloe made most commits from 2026-11-22 to 11-29 (freeze commits, Parts 2-5). The claims ledger and Log (lines 257-298, 313) record AI sessions run "at Chloe's direction". Vivek also pushed steps 22-23 and Amendment O (commits 9e64361..b60067a). |
| Data collection | Partly | `docs/data_versions.csv` `downloaded_by` = CL for the ToxCast v4.3 files and the three CTD files. Vivek is `downloaded_by` for `DB_release_README_SUMMARY.pdf` and the three ER/AR files. The FDA downloads have no recorded downloader (`docs/data_log_raw.txt`). The PubMed attention data came from an AI-written fetch script (Log 428-434, step 26). |
| Data processing | Partly | The initial chemical tiering (`d08785d`, `scripts/02_tier_chemicals.R`, 3,100 Tier 1) is Vivek's, later superseded. `clean.py`/`detect.py` and Parts 2-5 are pushed by Chloe. The 2026-11-22 cleanup script is not in the repo; "22 CAS numbers moved by hand" is author-reported (Log 383-385). |
| Computational analysis and coding | Contradicted as worded | See (a). `docs/AI_USAGE.md` table row 1: AI "Drafted and ran the scripts, including all post hoc steps 17-35". Log 298, 307, 333, 341, 454, 524, 539, 670: AI drafted and ran amendments, code, interpretation. The repo does not show which of steps 3-16 a person wrote. |
| Assay review | Partly | Chloe was one of two endpoint reviewers (reviewer 2 in `results/assay_review_final.csv`; reviewer 1 = Vivek). See (b). |
| Compatibility review | Partly | Chloe was reviewer 1 of 19 classes; Vivek was reviewer 2 (blind) and adjudicator (`docs/compatibility_rationale.md` lines 4-6; Log 361). |
| Interpretation | Partly / Not verifiable | Discussion 4.1-4.5 and abstract were first drafted by AI (AI_USAGE.md "Manuscript" row; Log 313, 341). The authors state they rewrote the Discussion; Log 566-578 says the committed text was still AI-drafted at that date and the claim was unverifiable. |

## Sentence 2: "Vivek Mav contributed to the study's development and interpretation and played a substantial role in drafting and revising the manuscript."

- Rating: Partly. Understated on the scientific side and not verifiable on drafting.
- Repo roles for Vivek that the text omits: assay-review reviewer 1 (all 65 endpoints; `results/assay_review_student_original.csv`, `fd9eea1`); compatibility reviewer 2 and sole adjudicator; adjudicator of all 22 endpoint disagreements (`cf055c4`; Log 63); verifier of the 9 AI-flagged CAS-name rows plus a random 10 (AI_USAGE.md); "Vivek lookup" on identity-audit resolutions (`results/identity_audit_v2_final.csv`); steps 22-23 and Amendment O commits.
- Drafting: no Vivek commit changes the manuscript text except one edit to `paper/manuscript.md` in `b60067a`. Chloe's commit `67ffc18` left a Discussion skeleton "for Vivek to write". There is no repo record of what he wrote. AI_USAGE.md says the authors "state they rewrote" the Discussion, without naming who. Not verifiable.

## Sentence 3: "Both authors contributed to the research design, reviewed the findings, and approved the final manuscript."

- Design: Supported in general (Log 251-264 names both; Section 7 says "The authors designed the study"). Several amendments record "Not yet reviewed or approved by Vivek or Chloe" (Log 259-271, Amendment L; Vivek's review was pending).
- Reviewed the findings / approved the final manuscript: Not verifiable. The log says repeatedly that the revised paper and the conference version were "not yet reviewed" by the authors (Log 774, 789). Only the authors can attest to the current text.

## Sentence 4: "AI assistance with coding and initial manuscript drafting is described separately in Section 7."

- Rating: Partly. Accurate but too narrow. AI_USAGE.md lists also running scripts, designing four analyses (21a-21d), writing amendments L/N/P/Q, 11 validation checks, identity desk screens, a PubChem lookup and Dashboard pull, figures/tables, reformatting and copy-editing. Section 7 itself says this, so a pointer is acceptable, but the "coding" in sentence 1 then needs rewording.

## Specific flags

**(a) Coding and computational analysis.** Contradicted as worded. "Chloe led ... coding ... computational analysis" reads as human-written. The repo says the opposite: the assistant drafted and ran the scripts. AI_USAGE.md also states "No separate human line-by-line audit of all code is claimed." Defensible wording: Chloe directed and ran the pipeline and decided which analyses to keep. Do not say she wrote the code unless she can show it.

**(b) Reviews and adjudication.**
- Endpoint review (65 endpoints): reviewer 1 = Vivek, reviewer 2 = Chloe; Vivek adjudicated all 22 disagreements (Log 63, 353-354; `01_methodology_summary.md` 95-96). The order is unreconciled: Chloe states she reviewed first (Log 386, 396, 658); the file says reviewer 1 = Vivek. ATAD5 (aeid 781) is also open (Log 363).
- Class review (19 classes): reviewer 1 = Chloe, reviewer 2 = Vivek (blind), adjudicator = Vivek (`compatibility_rationale.md`).
- 60-chemical audit: two human reviewers, not named in the CSV; notes say "Chloe lookup", "Vivek lookup". No adjudicator is named.
- 50-chemical Dashboard check: C.L. only (`results/audit_forms/identity_audit_reviewer1_completed.xlsx`; Log 663, 675-677).
- 30-chemical spot check: script pull only, no human.
- Result: crediting Chloe alone with "assay and relationship-compatibility reviews" contradicts the shared, two-reviewer design that Section 2.3 and Limitation 10 describe. The text also never mentions that Vivek adjudicated everything.
- Possible overclaim: the authors' statements about order and the ATAD5 case conflict with the committed labels, and the 2026-11-23 log entries named an AI model as reviewer 1 until corrected on 2026-11-27 (Log 43, 63, 353-363). This history is the main risk to this paragraph.

**(c) Data collection and processing by a person.** Supported for downloads (Chloe, CL in `data_versions.csv`) and for the 22 hand-moved CAS numbers (author-reported only). Not supported for processing in general (scripts drafted/run by AI) and not exclusively Chloe's (Vivek: ER/AR files, initial tiering).

**(d) Conflicts with Section 7 or Limitation 10.**
- Section 7 says the authors "conducted all manual reviews and adjudications" and the AI "drafted and ran analysis scripts". Sentence 1 conflicts with the second half.
- Limitation 10 says "Both assay reviewers are authors, one of whom adjudicated". Sentence 1 attributes the reviews to Chloe alone and omits the adjudication, so the two cannot be read consistently.
- The 50-chemical check was single-reviewer (Chloe). Sentence 3 ("both authors ... reviewed the findings") does not cover this.
- "Led ... interpretation" conflicts with the AI-drafted Discussion unless the authors confirm the rewrite.

## Suggested wording (repo-true; bracketed items for authors to confirm)

"C.L. and V.M. jointly designed the study and set the research question and hypothesis. C.L. obtained the ToxCast, CTD and FDA data [confirm V.M.'s ER/AR downloads], directed and ran the analysis pipeline, and made the identity-cleanup decisions. The two authors independently reviewed the 65 sampled assay endpoints and labelled the 19 assay classes (C.L. and V.M. each as one reviewer; V.M. adjudicated all disagreements [confirm who reviewed first]); C.L. checked the 50-chemical sample on the CompTox Dashboard, and both took part in the 60-chemical identity audit. [V.M. verified the AI-flagged CAS-name rows; C.L. verified the flagged rescue rows.] Both authors interpreted the results, [V.M. rewrote the Discussion: confirm who], reviewed the final manuscript and take responsibility for it. An AI assistant (Claude, Anthropic) drafted and ran the analysis scripts and drafted initial text under their direction (Section 7)."

Authors must confirm themselves (repo cannot): who wrote which scripts in steps 3-16; reviewer order; ATAD5; who rewrote the Discussion; each author's drafting role; that both approved the current text; Chloe's "led" role (she is first author per Log 356, but no repo statement defines leadership); the AI model/version (not recorded).
