# Literature review notes (2026-11-27)

**Status: UNVERIFIED.** Built from web-search result summaries only. The pages themselves could not be opened from this environment (PMC, ScienceDirect and NCBI hosts are blocked), so author lists, years, journals and DOIs below are NOT confirmed and nothing here has been added to `paper/references.bib`. Before citing any item, open it and copy the full citation. Searches: 5 (ToxCast vs CTD; literature bias; ToxCast vs in vivo/literature; food chemicals in ToxCast). No systematic database search (PubMed/Scopus) was possible.

## 1. Closest prior work (threatens a "first comparison" claim)
- **Integration of curated and high-throughput screening data to elucidate environmental influences on disease pathways** (PMC6709694; ScienceDirect S2468111319300155; about 2019). Merged CTD curated chemical-gene associations with Tox21/ToxCast HTS data; reported CTD contributed 14,735 (41%) and HTS 17,313 (49%) distinct chemical-gene associations, with about 10% overlap (per search summary; check the numbers in the paper). This is the most direct precedent.
- **2016 SOT meeting abstract** (toxicology.org/pubs/docs/Tox/2016Tox.pdf): compared a ToxCast bioactivity network with a CTD literature network; literature network far larger (reported about 140x more associations).
- **Computational Construction of Toxicant Signaling Networks** (PMC10445288): only 26 of 198 toxicants had at least one protein with CTD signaling evidence (per summary).
- **Gene Target Prediction of Environmental Chemicals using Coupled Matrix-Matrix Completion** (PMC11131040): related use of both resources.

**Implication:** do not claim this is the first ToxCast-CTD comparison. A defensible, narrower claim (to be confirmed once these papers are read): a pair-level, relationship-matched agreement analysis for FDA food-use chemicals, with explicit assay-opportunity and cytotoxicity handling and a test of whether literature volume explains the overlap. No source found tests literature volume as a predictor of CTD representation, but absence in 5 searches is not proof.

## 2. Food-chemical ToxCast work
- **Evaluation of food-relevant chemicals in the ToxCast high-throughput screening program** (Karmaus et al., Food and Chemical Toxicology, 2016; PMID/DOI to confirm): 8,659 food-relevant chemicals, 1,530 in ToxCast (616 direct additives, 371 food contact, 543 pesticides).
- Immunotoxicity screening of chemicals added to food with ToxCast (PMC8036665, 2021); FDA-certified food colors and neurodevelopment (ScienceDirect S0278691520301988); a structural-grouping study of 556 direct additives (LJMU eprint 12270). All details to confirm.
- No study found that compares ToxCast with curated literature for the FDA *Substances Added to Food* inventory.

## 3. Literature/attention bias in CTD-type data
- **Underexplored Molecular Mechanisms of Toxicity** (J. Xenobiotics 14(3):52, 2024; PMC11270369; DOI 10.3390/jox14030052): research attention concentrated on few genes over about 20 years, using CTD-derived data.
- **Avoiding Regrettable Substitutions: Green Toxicology for Sustainable Chemistry** (ACS Sustainable Chem. Eng. 9(23):7749, 2021): a few chemicals dominate CTD mechanistic papers; top 10 have over 1,000 papers each, over 5,000 chemicals have fewer than 5 (per summary; check).
- CTD coverage dominated by pharmaceuticals and retrospective (PMC12858531, cumulative assessment groups paper); publication bias toward adverse findings (ScienceDirect S0273230024001041, QSAR datasets).
- CTD update papers (already cited: update 2025; "update 2027" entry unverified).

## 4. ToxCast hits vs in vivo/literature (limitations support)
- Endosulfan/methidathion case study (PubMed 26017137): discordance mostly in vitro false negatives; absence of ToxCast hits is not absence of toxicity; metabolism gap.
- In vitro vs in vivo points of departure poorly correlated (R-squared at most 0.12 in one analysis); ToxCast/Tox21 perspective-and-limitations paper (ResearchGate 362382380).
- These support the paper's "no record is not evidence of safety" framing.

## 5. Suggested next steps
1. Open items in section 1 and copy exact citations and the overlap numbers.
2. Ask a librarian or run PubMed searches for: ToxCast AND CTD; "literature bias" AND toxicogenomics; food additives AND ToxCast.
3. Only then rewrite the Introduction's novelty sentence and add entries to `references.bib`.
