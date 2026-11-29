# Model Discussion (REFERENCE ONLY - not part of the manuscript)

> **SUPERSEDED 2026-11-27.** Written before the independent attention analysis (Amendment O). Its claims that attention explains the overlap are out of date. See `paper/manuscript.md` sections 3.6 and 4.1-4.5 for the current conclusions. Kept for the record.

Written on 2026-11-27 at the author's request (see docs/AI_USAGE.md), to show what a tightly argued Discussion can look like. It is not the paper's Discussion. The authors' own Discussion should be written in their own words; do not paste this. Numbers match `paper/manuscript.md` and `results/`.

---

## 4.1 What the comparison shows

Three results carry the paper. First, agreement between ToxCast activity and curated CTD evidence is weak. At the strict level, 6 of 104 active observations had a compatible CTD record, against 0 of 350 not-active ones; at the broader Primary + Related level the figures were 17 of 222 against 59 of 5,893 (risk difference 0.067, 95% CI 0.033 to 0.115). Second, the overlap that exists is mostly not about genes. Within a chemical, higher relative activity did not clearly predict a CTD record (OR 1.10, 0.97 to 1.23), while literature volume did (OR 3.19 per SD, 2.21 to 4.60), and the between-chemical activity effect shrank from 1.87 to 1.39 once literature volume was added. Third, the gap is large and spread widely: 84.6% of strict and 86.0% of Primary + Related active observations had no CTD record of any kind for the pair.

The hypothesis, that stronger ToxCast activity raises the probability of a compatible curated record, is therefore supported only at the level of chemicals and only weakly. It is not supported at the level the hypothesis was written for, which is the gene within a chemical.

## 4.2 Three readings of an uncurated hit

An active observation with no CTD record has three possible explanations: an understudied real effect, an assay artifact, or a real effect that exists in the literature but was not curated into a matching relationship. These data cannot separate them, and the paper does not claim to. What they can do is constrain the second reading. Observations flagged as near the cytotoxicity burst were represented like not-active observations, not like gene-specific hits (2.5% versus 2.3% for any record, against 14.0% for active observations), which is what one would expect if burst-region hits are partly non-specific. The gap is also not concentrated in any FDA technical-effect class (flavoring 90.3%, preservative 83.9%, emulsifier 93.3%, versus 86.0% overall), so it is unlikely to be a feature of one class of chemistry.

The two-part post hoc analysis sharpens the first reading. Whether a pair had any CTD record at all was driven by literature volume (OR about 5 per SD) and not by activity (OR 1.02). Only among pairs that had been studied did between-chemical activity relate to a matching record (OR 1.64, 1.07 to 2.50). One consistent account is that attention decides what gets studied, and activity matters only afterward, for what gets confirmed. This is a hypothesis: the second step rests on 164 studied observations and 14 informative chemicals, and it was proposed after the main results were known.

## 4.3 Relation to earlier work

Earlier studies combined these resources for different aims. Kosnik et al. (2019) integrated Tox21/ToxCast screening data with CTD to extend chemical-gene coverage for disease-pathway analysis, and Karmaus et al. (2016, 2017) assembled and curated food-relevant chemicals and profiled them in ToxCast. Our question differs: not how to merge the sources, but how often they agree on the same relationship for the same pair, and how much of that agreement is explained by publication volume. Arowolo and Suvorov (2024) show that research attention clusters on a small set of genes; our result is the chemical-side counterpart for food-use chemicals, in which attention predicts curated representation far better than measured bioactivity does. We are not aware of a prior test of this for FDA-listed food-use chemicals, though our literature search was limited (docs/literature_review.md).

## 4.4 Limitations that bear on inference

The main threats are about power and measurement, not about the direction of the result.
- *Few positives.* The strict level has only 6 CTD-positive observations and 3 informative chemicals, so a null there is a statement about sample size. The models are exploratory for this reason.
- *Thin assay coverage.* 115 of 198 genes (58%) are measured by one ToxCast endpoint, so activity cannot be separated from assay-specific artifact for most genes.
- *Unstable estimates.* The gene random-effect variance dwarfed the chemical variance, and some odds ratios differ sharply between mixed and clustered models (binary-active Model D: 3.64 versus 1.08). We report both.
- *Identity.* Tier 1 rests on CAS matching without a name check (about 1,570 of 2,720 names differ from DSSTox after normalization), and 18.5% of analysis chemicals entered through name-based CTD rescue. Restricting to identifier-confirmed links gave a similar estimate (0.055 versus 0.067).
- *Multiplicity and timing.* The extension analyses came after the primary results; 29 exploratory tests were run and none was significant.

None of these would plausibly turn a strong gene-level association into a null, because the within-chemical estimate is centered near 1 with a narrow interval. They do mean small effects cannot be excluded.

## 4.5 What would change this conclusion

The interpretation makes predictions that could fail. If attention explains the overlap, then (i) restricting to heavily studied chemicals should leave a visible activity effect, because attention is held roughly constant, and (ii) adding more assays per gene should raise agreement more for studied chemicals than for unstudied ones. A newer CTD release, or a curated source built independently of literature volume, would test whether the evidence gap closes with curation or persists. The evidence-gap table (88 strict and 191 Primary + Related active pairs with no CTD record) turns the finding into a concrete list: these are the pairs where ToxCast signals most deserve a curator's or experimentalist's attention.

## 4.6 Conclusion

For FDA-listed food-use chemicals, ToxCast bioactivity and curated CTD evidence overlap weakly, and what overlap there is tracks how much a chemical has been studied more than where its assays are active. A missing CTD record is therefore a statement about research attention, not about biology or safety, and a ToxCast hit with no record is a prompt to look, not a finding of harm.
