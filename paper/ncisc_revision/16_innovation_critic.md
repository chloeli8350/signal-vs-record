# Innovation critic: contributions, innovation passage, Author Contributions

Read-only review of `11_conference_paper.md` (full) with `12_critic_second_pass.md` for context. Nothing else was edited. Any wording below that adds no number is a proposal for the authors to accept or reject.

## 1. Is the advice valid for this paper?

Mostly yes, with three corrections.

- **(i) Relationship-level compatibility: valid, but call it what it is.** The criterion is a two-way mapping (binding or activity) of 19 assay classes, made by two author-reviewers. It does not test direction, mechanism or dose. It is a sound design choice, not a new method. Its cost is visible: 6 events at the strict level. The paper never shows that the criterion changes the answer relative to simple overlap, except indirectly through the "record of another relationship type only" category in Fig. 2 (14 of 222). Point to that figure as the only evidence for "rather than overlap".
- **(ii) Attention-adjusted within/between analysis: valid as an application, weak as "separating".** Within/between decomposition is standard (Mundlak-type); the new part is applying it to ToxCast-vs-CTD and replacing the circular CTD-derived volume with PubMed measures. The paper's own evidence limits the claim. The decomposition was exploratory, the attention analyses were post hoc, the within-chemical OR is 1.10 (0.97-1.23) with 58% of genes on one endpoint, clustered ORs fall to 0.95-0.96 under CTD volume, and the AUC gain's interval includes zero after use-class adjustment. Use "estimate separately" and "examine whether it persists", never "separate/resolve/account for".
- **(iii) Reproducible framework for screening-active observations without curated evidence: the most defensible as a deliverable, the weakest as a "framework".** It is a scripted workflow plus a ranked list. The list is not validated (no co-mention baseline for not-active pairs, Table 5 is dominated by single-endpoint hits, curcumin may be assay interference). "Reproducible" has caveats in Section 8: R packages not pinned in renv.lock, CTD raw file not distributed, two AUC checks live only in a script. Say "rerunnable, checksum-logged", not "framework" or "reproducible framework".
- **Correction A.** The current contribution 2 (pre-specified plan in a public log) is not in the advice. Dropping it from the headline list is right: batched freeze tags, AI-drafted amendments, and a plan that was demoted from model to description (12, items 3 and 5 of Fresh review) make "pre-specification" the easiest innovation claim to attack. Keep it in Methods only, with the batched-tag disclosure.
- **Correction B.** All three contributions are methodological, yet none was benchmarked. The innovation section must not imply validated methods. Frame them as design choices and a workflow demonstrated on one data set.
- **Correction C.** "Independence" is ambiguous. If it means independence from CTD (attention measures), the Intro is the right place. If it means independence of the students' work, the Intro is the wrong place and the claim is hazardous (see Section 5).

## 2. Defensible versus overclaimed novelty

| Claim | Verdict | Reason |
|---|---|---|
| Applying a same-relationship criterion to ToxCast vs CTD for FDA food chemicals | Defensible, hedged | Kosnik 2019 and Hu 2015 did overlap and coverage; "we did not identify" is correct and must keep "search was limited". |
| Attention measured independently of CTD, avoiding circularity | Defensible, strongest point | Table 3 vs Table 4 shows the circular measure absorbs the association and the independent one does not. Note attention is measured with error. |
| Within/between decomposition as a method | Overclaim | Standard technique; here exploratory, weak power, unstable models. |
| "First", "novel framework", "benchmark" | Overclaim | Search limited; the Conclusion's "reproducible benchmark" is also unsupported (no benchmark was defined or scored). |
| Ranked list and two-way triage (no co-mention vs co-mentioned not curated) | Defensible as a practical output | Unvalidated; 75% may over- or under-estimate; no baseline. |
| "Identifies evidence gaps" / "missing literature" | Overclaim unless hedged | Gap could be assay artifact; keep "compatible with". |
| Pre-specification as innovation | Avoid | See Correction A. |

Net: the honest innovation is a careful, hedged combination (relationship-matched outcome + CTD-independent attention + triage list) applied to a population nobody appears to have compared, with an informative mostly-null result. A skeptical judge will reward that more than a framework claim that Section 5 then undercuts.

## 3. Where Intro 1.1/1.2 already state contributions, and what is buried or missing

- **Already present:** gap statement (1.1, last paragraph: "None of these studies asked, relationship by relationship ..."); rationale for modelling attention (1.1, paragraph 2); the within/between and independent-PubMed design (1.2, first paragraph); three "methodological contributions" (end of 1.2).
- **Buried:** contribution list sits after the question and hypothesis, so a judge meets it last. The attention-adjusted decomposition, which is the paper's subtitle, is not in that list at all; it appears only mid-paragraph. The gap statement is the tail of a citation-heavy paragraph.
- **Missing:** a one-line difference from Kosnik et al. 2019 (the closest work); a statement that contributions are design choices, not validated methods; an explicit "what we do not claim"; the abstract has no contribution sentence. Optional: cite the literature on research-attention bias in gene annotation (for example Stoeger et al. 2018, PLoS Biology; Haynes et al. 2018, Scientific Reports). Verify both references before citing; I have not checked them against a source here.
- **Order suggestion for 1.1/1.2:** gap, innovation passage (below), research question, hypothesis, contributions. Replace the current final paragraph of 1.2.

## 4. Proposed wording (no new numbers; all hedges kept)

**Three contributions (about 116 words).** Replace the last paragraph of 1.2.

> This study makes three contributions. (1) Relationship-level compatibility: a CTD record counts as agreeing with a ToxCast hit only if it describes the same kind of relationship (binding or activity) as the assay, as mapped by two reviewers, not merely the same chemical and gene. (2) Attention adjustment: we estimate within-chemical and between-chemical associations separately and re-estimate them with PubMed-based attention measures that are not derived from CTD; these analyses are exploratory or post hoc. (3) A rerunnable gap list: a scripted, checksum-logged workflow lists screening-active observations without a compatible CTD record and sorts them by whether a PubMed co-mention was found; it shows where evidence is thin, not which chemicals are hazardous.

**Innovation and independence (about 98 words).** Place after the 1.1 prior-work paragraph, or as the first paragraph of 1.2.

> Earlier studies integrated ToxCast and CTD to describe overlap, coverage, or disease links (Hu et al., 2015; Kosnik et al., 2019). We ask a narrower question for FDA-listed food-use chemicals: is screening activity associated with a same-relationship curated record once research attention is considered? Our attention measures come from PubMed and are not derived from CTD, which avoids using the database to predict itself. We did not identify an earlier comparison of this kind, though our search was limited. The findings are largely descriptive; the strict-level comparison, the within-chemical test, and the predictive gain are weak or exploratory.

Notes: "independence" here means independence of the attention measure from CTD. The passage makes no claim about who did what. If the word count needs room, cut the last sentence, since Section 1.2 and the Abstract carry those hedges, but I advise keeping it for a skeptical judge. Add one clause to the Abstract only if the abstract limit allows: "attention measured independently of CTD".

## 5. Could the contributions or authorship text hurt the paper?

Yes, in four ways.

1. **Contradiction with Section 7.** The authors' draft says Chloe Li led "computational analysis" and "coding". Section 7 says the AI assistant "drafted and ran analysis scripts" and the log (per 12) records AI-drafted amendments and AI-designed exploratory analyses. As written, Section 9 overstates human coding. A judge who opens the public repo and `CLAUDE.md` ("work autonomously") will see it.
2. **"Data collection".** All data are public downloads and scripted API pulls. Use "data acquisition and processing".
3. **"Reviews" and "led".** If Chloe "led reviews" but Vivek adjudicated disagreements (per 12), say so or use "both authors performed the reviews", to match Limitation 10. Do not use "independent" or "blinded" in Sections 1 or 9; 12 flagged those words already.
4. **Perception of an AI-heavy pipeline.** The danger is not disclosure but an apparent attempt to minimise it. A grader rewarding innovation will ask whether the innovation is the students' or the tool's. The safest answer is to credit the authors with what the paper supports (question, compatibility criterion, review and adjudication, choice of analyses to keep, interpretation, verification), and to state the AI's role in the same paragraph, not only by pointer.

**Safer Author Contributions wording (replace the whole Section 9 paragraph; remove the bracketed placeholder).**

> C.L. led the project: she acquired and processed the public data, specified and ran the analyses and checked their outputs, performed assay and identity reviews, and interpreted the results. V.M. contributed to study development, interpretation, and the drafting and revision of the manuscript. Both authors designed the study, reviewed the findings, and approved the final version. An AI assistant (Claude, Anthropic; [model and version as recorded in the decision log]) drafted and ran analysis scripts, screened candidate identity links, and drafted initial text under the authors' direction (Section 7). Dr. Jayasundara provided mentorship. A graduate student in statistics independently re-ran the model code (Acknowledgments).

Authors must confirm each sentence against the decision log. If C.L. wrote some code herself, add "and wrote part of the code". If V.M. adjudicated the assay-class disagreements, add that. Use CRediT labels only for people, never for the AI; the AI goes in Section 7 and in the Acknowledgments, never as an author. Section 7 should also name the model version (12 flagged this).

## 6. Residual risks to fix alongside

- The Conclusion's "reproducible benchmark" should become "a rerunnable workflow", to match contribution 3.
- The abstract's closing "candidates for follow-up" is fine; keep it, and keep the Section 4.2 triage split.
- Keep every existing "post hoc", "exploratory", and "descriptive" label next to the contributions; a bare list of three innovations without them would contradict Sections 3.2 to 5.
