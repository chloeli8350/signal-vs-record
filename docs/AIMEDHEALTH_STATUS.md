# AIMedHealth status (updated each run)

- Done: M0 step 36 first model. M1 ablations (step 37): GATE PASSED.
  - Sensitivity label (1,418 active cells): full 0.867 AUC vs gene-prior baseline 0.786 (diff 0.081, CI 0.050-0.128); cold start (no own Category A results) 0.828 (diff 0.041, CI 0.012-0.090).
  - Pathway features add little: +0.012 AUC (0.008-0.017) under sensitivity, about 0 under strict. Report as a small gain, not a headline.
  - Strict label (325 active cells): cold start 0.937 vs baseline 0.670, but actives sit in few chemicals (70), so the model may mostly detect chemical promiscuity. To check: within-gene discrimination (does the model rank chemicals within a gene, not only genes across chemicals).
- M2 pathways and mixtures (step 38): GATE MOSTLY FAILED (report as largely null).
  - Within-gene check passed: median within-gene AUC 0.81 over the 13 genes with >=10 active and >=10 inactive cells (92% above 0.5). The model ranks chemicals within a gene, not only chemicals overall. Only 13 genes qualify, so say so.
  - Only 5 FDA use terms have >=8 active chemicals. Same-class vs random mixtures: antioxidant clearly higher (27.7 vs 13.7, CI 12.2-15.9; 13 chemicals, likely driven by a few chemicals hitting many genes), flavoring agent/adjuvant and solvent not different, flavor enhancer no different, antimicrobial LOWER (11.0 vs 13.9).
  - Gene-label permutation null: observed 14.8 vs permuted 12.6, but only 6% of mixtures have p<0.05, about chance. Convergence beyond chance is not shown in general. The null is lenient (random genes spread over more pathways than the real active-gene universe).
  - Predicted vs observed convergence ranking: Spearman 0.68 (n=300); partly confounded by per-chemical hit count.
  - Reframe: mixtures become a framework plus worked example with the honest finding that convergence is not generally above chance; the central contribution is evidence-aware triage (M3) and held-out prediction.
- Next: step 39 three-assistant false-reassurance comparison (central), relaxed within-gene check, then figures and draft. See REVISION in the plan.
- Blockers: none. Fallback decision point 2026-12-07 12:00 UTC.
