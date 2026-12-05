# AIMedHealth status (updated each run)

- Done: M0 step 36 first model. M1 ablations (step 37): GATE PASSED.
  - Sensitivity label (1,418 active cells): full 0.867 AUC vs gene-prior baseline 0.786 (diff 0.081, CI 0.050-0.128); cold start (no own Category A results) 0.828 (diff 0.041, CI 0.012-0.090).
  - Pathway features add little: +0.012 AUC (0.008-0.017) under sensitivity, about 0 under strict. Report as a small gain, not a headline.
  - Strict label (325 active cells): cold start 0.937 vs baseline 0.670, but actives sit in few chemicals (70), so the model may mostly detect chemical promiscuity. To check: within-gene discrimination (does the model rank chemicals within a gene, not only genes across chemicals).
- In progress: M2 pathways and mixtures (script 38).
- Next: M3 evidence-aware triage, M4 figures, M5 draft.
- Blockers: none. Fallback decision point 2026-12-07 12:00 UTC.
