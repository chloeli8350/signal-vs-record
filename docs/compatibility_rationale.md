# Compatibility rationale (crosswalk_v1)

## Who labeled what
- Reviewer 1: Chloe Li. Labeled the 19 assay classes first.
- Reviewer 2: Vivek Mav. Labeled the 19 classes before any AI-written labels existed. [Did he see Reviewer 1's labels first? Write "no, labeled blind" or "yes".] [Did any wording from AI-drafted rationales go into his file? Write "no" or describe it.]
- Adjudicator: Vivek Mav. Final decisions were made from the ToxCast assay documentation.
- AI use: Claude (an AI) produced a separate cross-check of the labels from Reviewer 1's file, and it also compared the two reviewers' files and drafted this document. It was not counted as a reviewer. [Add the exact disclosure wording required by the competition; `docs/ncisc_rules.md` is not in the repository, so this has not been checked.]

## Agreement between reviewers
- Decision: 18/19 classes agree (94.7%); Cohen's kappa = 0.88. Candidate CTD category: 19/19 agree.
- The only disagreement was C10 (Reviewer 1: Primary; Reviewer 2: Related).

## Adjudication findings
- C10: three of the four endpoint descriptions were confirmed as KINOMEscan binding assays. The fourth endpoint's description is missing, so binding was not confirmed for all four. Primary requires all endpoints to be confirmed, so the final label is Related.
- C01, C02, C05: all endpoints recorded as human test systems (91, 57 and 21), target species 9606. Primary retained.
- C03: 50 endpoints human, one pig test system. The pig endpoint cannot be identified from the documentation, so it cannot be split out. Related retained.
- C07: five endpoints, but documentation covers only three (AEID 2544 CYP3A4, 3186 CYP2C19, 3188 CYP1A2), all cell-free recombinant human CYP activity assays. The other two are unverified. Related retained.
- C16: AEID 3071 (HCAN_AUR_hTPO) uses Lenti-TPO from human Lenti-X 293T cells, measured with Amplex UltraRed. It is not the rat thyroid-microsome assay. Primary retained.
- C17: AEID 3182 documentation conflicts (cell-free versus cell-based; radioligand binding versus chemiluminescence). Related retained.
- C18 (AEID 2037, NIS iodide uptake) and C19 (AEID 3210, hERG thallium flux): labeled Related. CTD uptake/transport and channel-kinetics records were excluded from the overlap table, so both classes are marked `excluded` in `crosswalk_use` and do not contribute to the analysis.
- All other classes: reviewers agreed and no check applied; the agreed decision was kept.

## Final labels
| class | source | CTD category | Reviewer 1 | Reviewer 2 | Final | Use in crosswalk |
|---|---|---|---|---|---|---|
| C01 | NVS | Activity | Primary | Primary | Primary | included |
| C02 | ERF | Activity | Primary | Primary | Primary | included |
| C03 | NVS | Binding | Related | Related | Related | included |
| C04 | ERF | Binding | Related | Related | Related | included |
| C05 | ERF | Binding | Primary | Primary | Primary | included |
| C06 | ATG | Activity | Related | Related | Related | included |
| C07 | TOX21 | Activity | Related | Related | Related | included |
| C08 | TOX21 | Activity | Related | Related | Related | included |
| C09 | CCTE_GLTED | Activity | Primary | Primary | Primary | included |
| C10 | ERF | Binding | Primary | Related | Related | included |
| C11 | NVS | Activity | Related | Related | Related | included |
| C12 | NVS | Activity | Related | Related | Related | included |
| C13 | CCTE_GLTED | Binding | Primary | Primary | Primary | included |
| C14 | TOX21 | Activity | Related | Related | Related | included |
| C15 | CCTE_DEISENROTH | Binding | Related | Related | Related | included |
| C16 | HCAN | Activity | Primary | Primary | Primary | included |
| C17 | ERF | Binding | Related | Related | Related | included |
| C18 | CPHEA_STOKER | Activity | Related | Related | Related | excluded (no CTD category in overlap table) |
| C19 | TOX21 | Activity | Related | Related | Related | excluded (no CTD category in overlap table) |

Totals: 6 Primary (C01, C02, C05, C09, C13, C16), 13 Related.
