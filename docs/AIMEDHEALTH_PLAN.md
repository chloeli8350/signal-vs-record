# AIMedHealth submission plan (AAAI 2027 Bridge)

Hard deadline: 2026-12-09 08:00 UTC (OpenReview shows 9 Dec 03:00 EST; call page says 8 Dec AOE). Target: submit-ready by 2026-12-08 18:00 UTC.
Format: full paper, 6-8 pages excluding references, AAAI style, double-blind (no names, no school, no repo URL that names the authors).

## Problem
Clinicians, poison-control staff, occupational-health teams and AI assistants that draw on curated toxicology databases read a missing record as "no known effect". For food chemicals the lab data (ToxCast) show activity for most pairs that the curated record (CTD) lacks (92% of active pairs have no compatible record; about 75% of those have no PubMed co-mention). Real exposure is to mixtures, so the question that matters is which biological pathways several chemicals hit together, and how far the evidence can be trusted.

## Contribution (what the paper claims)
1. Explainable model that predicts gene-level activity for chemicals it has not seen (step 36), beating a gene-prior baseline.
2. Pathway roll-up (Reactome) and mixture convergence: which pathways are hit by two or more chemicals in a use-class mixture, observed vs predicted.
3. Evidence-aware human-in-the-loop triage: each prediction carries literature-attention and CTD-record flags; the system abstains and hands uncertain or unsupported cases to a person. Report coverage vs accuracy.
4. Clinician-facing explanation view (design + worked example), clearly marked as not clinically evaluated.
Limits stated up front: in vitro activity is not harm; mixtures defined by FDA use class, not real products; no clinician evaluation; small positive counts.

## Fit to the call
Human-in-the-loop systems (abstention/triage), explainability (logistic, pathway provenance), user-friendly interface (explanation view), data quality and trust (evidence gap), aligning AI with clinical needs (exposure and mixtures).

## Milestones and gates (do in order, commit and push after each)
- M1 Ablations for step 36 (script 37): B-profile-only cold start; no-pathway-feature; strict-activity labels; per-gene-family results. GATE: if cold-start AUC is not above the gene-prior baseline with CI excluding it, reframe the claim honestly as "within-chemical completion" and say so.
- M2 Pathway roll-up and mixtures (script 38): chem x pathway scores (observed and predicted), mixtures by FDA technical-effect use class, convergence counts vs random-mixture null. GATE: convergence must exceed the null; if not, report as a null result.
- M3 Evidence-aware triage (script 39): attention + CTD flags, abstention curves, human-review load at fixed precision, link to the 191 gap candidates. GATE: report honestly whatever the curve shows.
- M4 Figures and tables (script 40): workflow, performance, pathway convergence, coverage-vs-accuracy, explanation example.
- M5 Paper draft in AAAI style (paper/aimedhealth/), anonymised, 6-8 pages + references, AI-use statement, limitations. Reuse verified numbers from results/*.csv only.
- M6 Review pass: numbers match CSVs, no identifying text, no safety claims, references verified via PubMed/Europe PMC, page count checked.
- M7 FALLBACK (decide by 2026-12-07 12:00 UTC): if M1-M3 are not solid, write the 4-page extended abstract instead.

## Rules for automated runs
- Never state a number that is not in a results CSV. Label every post hoc step. Report failed gates plainly.
- Commit and push to `claude/eloquent-einstein-3kd12p` after each milestone. Do not open a PR. Do not submit to OpenReview: the user does that.
- Do not change permission settings or network allowlists without asking the user. If blocked, stop and write the blocker to docs/AIMEDHEALTH_STATUS.md.
- Keep docs/AIMEDHEALTH_STATUS.md updated each run: done, in progress, next, blockers.


## REVISION 2026-12-05 (after steps 37 and 38): reframe around false reassurance
Reason: pathway features add little (+0.012 AUC); mixture convergence is largely null (step 38). Central claim becomes evidence-aware abstention.
Working title: "When 'no record' is not 'no effect': evidence-aware abstention for AI use of curated toxicology databases".
Core experiment (script 39, replaces old M3): compare three assistants on the same chemical-gene pairs:
  (1) database lookup: no CTD record => "no known effect";
  (2) model only: step 36/37 logistic prediction, no evidence awareness;
  (3) evidence-aware: model + literature-attention and CTD-record flags, abstains and sends cases to a person.
Primary metric: false-reassurance rate = share of ToxCast-active pairs declared "no known effect". Also: coverage vs accuracy (abstention curve), human-review load at fixed precision, and what happens on the 191 no-record-of-any-kind candidates. Use chemical-held-out predictions only. Report CIs (chemical-clustered bootstrap).
Paper structure: problem and false reassurance; data and evidence gap (existing numbers); model (step 36/37, within-gene check with relaxed cutoff 5/5 added as robustness); three-assistant comparison (central); mixtures and pathways as a short, honest null/mixed result (step 38); explanation view (one worked example); limitations; AI-use statement.
Extra task: re-run within-gene AUC with a >=5 active and >=5 inactive cutoff and report how many genes qualify.
Gate for fallback (2026-12-07 12:00 UTC): if the evidence-aware assistant does not clearly lower false reassurance at acceptable review load, write the 4-page extended abstract.

Note after step 39: central claim is 'lookup falsely reassures 86-92%; a model with abstention cuts this to about 10% at about one third of pairs sent to a person'. The attention flag did not help beyond the record flag; report that honestly. Fallback gate reworded: if figures and draft cannot be made solid by 2026-12-07 12:00 UTC, write the 4-page abstract with this same central result.
