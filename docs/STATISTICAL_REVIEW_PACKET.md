# Packet for an independent statistical review

Give this page, the paper and the repository link to someone with statistics
experience (a statistics teacher, your mentor, a university statistician or a
graduate student). Ask for written comments, even a few lines. Do not change any
result because of a comment without writing a dated entry in
`docs/decision_log.md` that marks it post hoc.

## What the study did, in plain words

- Unit: one chemical-gene-relationship observation (6,115 of them; 523
  chemicals, 183 genes; 76 have a matching CTD record, so the outcome is rare).
- Outcome: 1 if CTD has a record of the same relationship type, else 0.
- Main predictor: share of evaluable assay endpoints that were active ("A"),
  split into a within-chemical part (the observation's A minus the chemical's
  mean A) and a between-chemical part (the chemical's mean A).
- Strict level (6 CTD-positive observations, 3 informative chemicals): too sparse
  for a model, so only descriptive tables, bootstrap intervals and a permutation
  test were used.

## Questions to ask the reviewer

1. **Mixed model.** `y ~ A_within + A_chem_mean + logN + rel + (1|chemical) +
   (1|gene)`, fitted with `lme4::glmer` (`scripts/14_exploratory_model.R`). The
   fitted gene variance is very large (58 to 75 on the logit scale, against 1.6
   to 2.6 for chemicals; `results/step14_diagnostics.csv`). Is this a
   separation-like problem? Are the odds ratios (1.10 within, 1.87 between)
   trustworthy, and would a penalized or Bayesian model be more appropriate?
2. **Mixed versus clustered logistic.** The two disagree (between-chemical odds
   ratio 1.87 versus 1.32; binary-active model 3.64 versus 1.08;
   `results/step14_models.csv`). Which should be treated as the primary
   estimate, and is it right to report both?
3. **Cross-validation.** Ten folds assigned by chemical, one fold assignment,
   logistic models, AUC from pooled out-of-fold predictions
   (`scripts/26_attention_models.R`). Is pooling predictions across folds
   acceptable? Genes were not held out; does the paper state that clearly enough?
4. **Bootstrap intervals.** Chemicals are resampled but the models are not
   refitted, so the intervals do not include fitting or fold-assignment
   uncertainty. Is that adequate, or should the whole procedure be repeated
   inside each resample (or nested cross-validation used)?
5. **The central claim.** AUC gain from adding activity to independent
   attention: 0.043 (0.009 to 0.077); after use-class adjustment 0.037 (-0.003 to
   0.078). Is "modest, exploratory, not robust" the right wording?
6. **Multiplicity and power.** Many exploratory and post hoc analyses were run
   and none was corrected. A simulation (`results/step24_power.csv`) shows 80%
   power only for a true risk difference of about 0.035 to 0.08. Is the framing
   in the Limitations fair?

## What was already checked (so the reviewer does not repeat it)

- All endpoint states and observations were rebuilt from the raw files with no
  mismatches (`results/step22_reproduction_check.csv`).
- An independent Python re-implementation reproduced the AUC point estimates;
  across 100 random fold assignments the AUC gain averaged 0.041 (range 0.024
  to 0.061, always positive), and a bootstrap that repeated the cross-validation
  inside each of 300 resamples gave 0.007 to 0.135 for the unadjusted gain
  (`scripts/35_auc_replication_check.py`). It was not repeated for the
  use-class-adjusted comparison.
- Scripts were drafted with AI assistance; see `docs/AI_USAGE.md`.

## Where things are

- Paper: `paper/manuscript_revised.docx`; sections 2.7, 2.8, 3.5, 3.8, 3.9, 4.3.
- Model code: `scripts/14_exploratory_model.R`, `scripts/19_model_spec_sensitivity.R`,
  `scripts/26_attention_models.R`, `scripts/27_class_adjusted.R`.
- Input table: `data/processed/obs_table_v1.csv`; column guide in
  `docs/data_dictionary.csv`.
- Results: `results/step14_*`, `step26_*`, `step27_*`.

## Short message you can send

> We are two high-school students submitting a computational toxicology study
> comparing EPA ToxCast screening results with curated CTD records. Could you
> spend about 30 minutes on the statistics (a mixed logistic model with a very
> large gene variance, a clustered-logistic comparison, and a cross-validated AUC
> with a bootstrap interval)? The one-page guide is `docs/STATISTICAL_REVIEW_PACKET.md`
> in the repository. Even a few written comments would help, and we will report
> what we change and what we do not.

## When comments come back

Record the reviewer's name or role, the date and each comment in
`docs/decision_log.md`. If you change wording, say so. If a comment would change
an analysis, write it as a dated post hoc amendment first and report the original
result as well. The paper currently discloses that no independent statistical
review has been done; change that sentence only if one happens.
