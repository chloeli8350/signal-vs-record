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

## Steps for the person running the review (about one hour)

Use a fresh copy of the repository. The scripts overwrite files in `results/`, so
after running them, `git diff --stat results/` shows whether anything changed
(there should be no differences, or only the last decimals).

1. Set up. Clone the repository and check out the paper release:
   `git clone https://github.com/chloeli8350/signal-vs-record && cd signal-vs-record && git checkout v1.0`.
   Needs R 4.3 or newer with `lme4`, `survival` and `sandwich`
   (`renv::restore()` installs them), and Python 3 with `numpy` and `pandas`.
   Run every command from the project root.
2. Main models: `Rscript scripts/14_exploratory_model.R`.
   Expect: within-chemical OR 1.10 (0.97 to 1.23), between-chemical OR 1.87
   (1.48 to 2.37) in the mixed model, 1.32 (1.20 to 1.45) in the clustered
   logistic, and gene variance about 58 against about 2.6 for chemicals.
   Look at `results/step14_models.csv` and `results/step14_diagnostics.csv`.
3. Alternative specifications: `Rscript scripts/19_model_spec_sensitivity.R`.
   Expect within-chemical OR 1.10 (crossed mixed), 1.04 (conditional logistic) and
   1.04 (two-way clustered); output `results/step19_model_spec.csv`.
4. Attention models and cross-validated AUC: `Rscript scripts/26_attention_models.R`.
   Expect AUC 0.710 (activity), 0.687 (attention), 0.730 (both), gain 0.043
   (0.009 to 0.077); output `results/step26_auc.csv`.
5. Use-class adjustment: `Rscript scripts/27_class_adjusted.R`.
   Expect gain 0.037 (-0.003 to 0.078); output `results/step27_auc.csv`.
6. Independent re-implementation: `python3 scripts/35_auc_replication_check.py`.
   Expect an average gain of about 0.041 over 100 fold assignments (range 0.024
   to 0.061) and a refit-bootstrap interval of about 0.007 to 0.135 (it uses
   random numbers, so the last digits vary).

### Optional extra checks to suggest

Report any result next to the original, and do not pick a model because of its
result. Anything that changes an analysis is post hoc and goes in the decision
log first.

- Fit the mixed model with another optimizer or more quadrature points and
  check for convergence warnings and singular fits.
- Fit a penalized or bias-reduced logistic model (for example Firth) and a
  Bayesian model with a weakly informative prior on the gene variance.
- Drop the gene random effect, or drop genes with very few observations, and see
  whether the between-chemical odds ratio moves.
- Repeat the cross-validation with the whole procedure inside each bootstrap
  resample (or nested cross-validation), and look at calibration.
- Leave out the most active chemical (curcumin) and refit (see
  `results/step20_influence.csv`).

### What to ask them to send back

Five lines or fewer: for each of the six questions above, whether they agree
with the analysis and the wording, and anything they would change.

## Reproduction result from an independent run (2026-11-30)

An independent person re-ran steps 2 to 6 from a copy of the `v1.0` archive and
reported the following. This confirms that the numbers can be reproduced. It is
not a review of whether the models are appropriate.

| Step | Reported value | Reproduced |
|---|---|---|
| 2 | within 1.10, between 1.87, clustered 1.32; gene variance about 58, chemical about 2.6 | 1.095, 1.873, 1.319; gene variance 58.2, chemical variance 2.62 |
| 3 | conditional logistic and two-way clustered logistic, within-chemical 1.04 | 1.04 and 1.04 (between-chemical 1.32), consistent with step 2 |
| 4 | AUC 0.710, 0.687, 0.730; gain 0.043 (0.009 to 0.077) | identical |
| 5 | gain 0.037 (-0.003 to 0.078) | identical |
| 6 | average gain about 0.041 | 0.041, positive in all 100 fold assignments |

Conditions: the archive has no git history, so results were compared against a
backup copy of `results/`; the R scripts were run without the project's renv
setup on system R 4.3.3 with lme4 1.1.35, survival 3.5.8 and sandwich 3.1.0,
which are not the versions pinned in `renv.lock`. Three files changed on re-run
(`results/step14_models.csv`, `step14_diagnostics.csv` and
`step26_repro_check.csv`), by at most about 0.1%, which is optimizer or version
noise; no reported number moves.

Still to obtain from a person: a judgment on the six questions above.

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
