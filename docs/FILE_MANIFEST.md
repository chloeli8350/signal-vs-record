# File manifest

Which file is authoritative for each step, and which older files are kept only
as a record. Nothing in this repository has been deleted: superseded files carry
a `superseded_` prefix and stay in place so that earlier numbers can be traced.

Last updated: 2026-12-03.

## Live files, by analysis part

| Part | Step | Authoritative file | Produced by |
|---|---|---|---|
| 1 | Chemical identity, tiers | `data/processed/chemicals_tiered_all_clean.csv` (Tier 1 = 2,720; Tier 2 = 221; Tier 3 = 554) | `scripts/python/clean.py`, `scripts/python/detect.py` |
| 1 | Identity exclusions | `data/processed/identity_exclusions_v1.csv` | manual, CompTox Dashboard check |
| 1 | Identity funnel | `results/funnel.csv` | steps 0a-9 |
| 2 | ToxCast load, Tier 1 join | `data/processed/assay_endpoints_all.csv`, `results/funnel_stage2a.csv` | `scripts/03_load_toxcast.py` |
| 2 | Assay annotation | `data/processed/assay_annotation.csv` | `scripts/04_assay_annotation.py` |
| 2 | Assay eligibility, frozen | `data/processed/assay_eligibility_v1.csv` | `scripts/05_assay_eligibility.py`, `scripts/05b_finalize_eligibility.py` |
| 2 | Endpoint states | `data/processed/toxcast_endpoint_states_v1.csv`, `results/endpoint_state_counts.csv`, `results/funnel_stage2b.csv` | `scripts/06_toxcast_endpoint_states.py` |
| 2 | Assay inventory | `results/assay_inventory*.csv` | `scripts/07a_assay_inventory.py` |
| 3 | Cytotoxicity classification | `data/processed/toxcast_endpoint_states_cytotox_v1.csv` | `scripts/07_cytotox_classify.py` |
| 4 | CTD load | `results/funnel_ctd.csv`, `data/processed/ctd_pubmed_counts_v1.parquet` | `scripts/08_load_ctd.py` |
| 4 | DSSTox-CTD chemical crosswalk | `data/processed/dsstox_ctd_chem_crosswalk.csv`, `results/ctd_crosswalk_review.csv`, `results/funnel_ctd_link.csv` | `scripts/09_chemical_crosswalk.py` |
| 4 | CTD rescue, DTXSID validation (Amendments D/E) | `data/processed/dsstox_ctd_chem_crosswalk_v2.csv`, `results/crosswalk_dtxsid_validation.csv`, `results/ctd_rescue_review.csv`, `results/funnel_ctd_link_v2.csv` | `scripts/10_ctd_rescue.py` |
| 5 | Identity audit v2 (post-rescue population) | `results/identity_audit_v2_final.csv` | manual, CTD page checks |
| 5 | Compatibility inventory and counts | `results/compat_assay_class_inventory.csv`, `results/compat_ctd_vocab_counts.csv`, `results/compat_overlap_counts.csv` | `scripts/11a_compat_inventory.py`, `11b_compat_counts.py` |
| 5 | Compatibility decisions (final, all 19 classes) | `results/compat_agreement.csv` | finalized two-reviewer compatibility review |
| 5 | Pair-level dataset (superseded unit, kept for Amendment F/G provenance) | `data/processed/pair_table_v1.csv`, `results/pair_table_counts.csv` | `scripts/12_build_pair_table.py` |
| 5 | Observation table (current primary unit, per Amendment H) | `data/processed/obs_table_v1.csv`, `results/obs_table_counts.csv` | `scripts/12b_build_obs_table.py` |
| 5 | Association-blind feasibility assessment (Amendment I) | `results/feasibility_v1.csv` | `scripts/12c_feasibility.py` |
| 6 | Descriptive analysis (Amendment J spec) | `results/step13_2x2.csv`, `step13_family_tests.csv`, `step13_identifier_only.csv`, `step13_permutation.csv`, `step13_pubmed_strata.csv` | `scripts/13_descriptive_analysis.py` |
| 6 | Exploratory model, Primary+Related level (Amendment K spec) | `results/step14_models.csv`, `step14_diagnostics.csv` | `scripts/14_exploratory_model.R` |
| 6 | Figures | PDF figures referenced in the Methods/Results draft | `scripts/15_figures.py` |

## Frozen points (git tags)

| Tag | What it freezes |
|---|---|
| `tier1_v1`, `tier1_file_v1` | the identity file and Tier 1 population |
| `assay_elig_v1` | assay eligibility v1 (Tier 1 Category A = 293 endpoints, 199 genes) |
| `assay_elig_v1.1` | eligibility after the ATAD5 correction (Tier 1 Category A = 292 endpoints, 198 genes) |
| `cytotox_v1` | cytotoxicity handling |
| `chem_link_v1` | DSSTox-CTD chemical crosswalk and the analysis-plan freeze, part 1 |
| `crosswalk_v1` | the chemical crosswalk as used for the first-pass population |
| `chem_link_v2` | the DTXSID-validated, rescue-augmented crosswalk (Amendments D/E) |
| `identity_audit_v2`, `pair_table_v1` | identity audit v2 and the (now-superseded) pooled pair table |
| `analysis_plan_v1`, `compat_v1`, `obs_table_v1` | the compatibility crosswalk and the realigned observation-level analysis plan (Amendment H) |
| `step13_results_v1`, `step14_results_v1` | the descriptive analysis and exploratory model results |

Note: the file `data/processed/assay_eligibility_v1.csv` currently holds the
**v1.1** table (ATAD5, aeid 781, is Category C). The v1 table is reachable at
tag `assay_elig_v1`.

**Tagging integrity note (added 2026-11-26):** three of the tag sets above
were each created together, on one commit, at the exact same second, rather
than individually at the time each stage was actually frozen —
`identity_audit_v2`/`pair_table_v1` (both 2026-11-25 17:09:08),
`analysis_plan_v1`/`compat_v1`/`obs_table_v1` (all 2026-11-25 22:01:30), and
`step13_results_v1`/`step14_results_v1` (both 2026-11-25 23:25:54). As such
they don't independently demonstrate that each stage's rules were frozen
before the next stage's results were examined — the sequencing is instead
evidenced by the dated, "what had been viewed" language in
`docs/decision_log.md`'s own amendment entries (F through K), which is
actually the stronger record. **Decision (2026-11-26, Chloe):** leave these
existing tags as they are; every freeze point from here forward is tagged
individually, at the moment it's frozen. See `CLAUDE.md`.

## Superseded files, kept for provenance

| File | Why it is kept | What replaces it |
|---|---|---|
| `data/processed/superseded_chemicals_tier1_pre_cleanup.csv` | the 3,100-row Tier 1 list before the 2026-11-22 cleanup moved 380 complex materials to Tier 3 | `chemicals_tiered_all_clean.csv` |
| `results/superseded_funnel_stage1_pre_cleanup.csv` | first-pass tier funnel; reports Tier 1 = 3,100 | `results/funnel.csv` |
| `results/superseded_study_population_v0.csv` | first-pass population (3,276 rows) with `in_toxcast` / `in_ctd_catalog` flags | the frozen population, n = 426 (`results/funnel_ctd_link.csv`) |
| `scripts/superseded_02_tier_chemicals.R` | reads the renamed pre-cleanup list, so it no longer runs | `scripts/python/clean.py`, `detect.py` |
| `scripts/python/superseded_07_cytotox_classify_agent_draft.py` | earlier draft of the cytotoxicity classifier | `scripts/07_cytotox_classify.py` |
| `data/processed/chemicals_tiered_all.csv` | tiered file before cleanup | `chemicals_tiered_all_clean.csv` |
| `data/processed/assay_eligibility_draft.csv` | rule-based draft; still read by `05b_finalize_eligibility.py` | `assay_eligibility_v1.csv` |
| `data/processed/dsstox_ctd_chem_crosswalk_draft.csv` | pre-review crosswalk | `dsstox_ctd_chem_crosswalk.csv` |
| `data/processed/pair_table_v1.csv` (as an analytical unit, not as a file) | Amendment F's pooled chemical-gene-pair unit; Amendment H replaced it with the relationship-specific observation in `obs_table_v1.csv` | `data/processed/obs_table_v1.csv` |

| `paper/superseded_manuscript_current_with_audit.md`, `paper/superseded_manuscript_current_editable.docx` | earlier copies of the paper (from branch `claude/wonderful-brown-alnhw6`) | `paper/manuscript.md`, `paper/manuscript_revised.docx`, and the final `paper/conference/signal_vs_record_conference.pdf` |
| `paper/superseded_methods_results_draft.md` | early Methods/Results draft (2026-11-26) | `paper/manuscript.md` |
| `docs/superseded_methodology_v2.md` | Word-export copy of the methodology (same design, unwrapped text) | `docs/methodology.md` |

## Assay review trail (Part 2.5)

All four files are evidence for the review and none is superseded:

- `results/assay_review_sheet.csv` - the 65-endpoint sample (seed 20261123)
- `results/assay_review_student_original.csv` - the student's first independent calls, as committed in `fd9eea1`
- `results/assay_review_chloe.csv` - Chloe's independent calls
- `results/assay_review_reviewer2.csv` - Vivek's calls to check Chloe's
- `results/assay_review_final.csv` - merged, with the student's adjudication of the 22 disagreements
- `results/assay_review_agreement.csv` - agreement statistics

## Unresolved branch

`backup-untracked` (commit `edc764a`, pushed 2026-11-24, not merged into
`main`) holds, per `git show --stat edc764a`:

- `results/tier1_cas9_in_toxcast.csv`, `tier1_cas9_review.csv`,
  `tier1_clean_rule_flagged.csv`, `tier1_rule_flagged.csv` — not in `main`,
  not referenced by any committed script. Real review content or scratch
  output, unconfirmed.
- `results/compat_assay_class_inventory.csv`, `compat_ctd_vocab_counts.csv`,
  `compat_overlap_counts.csv` — the outputs `scripts/11a_compat_inventory.py`
  and `11b_compat_counts.py` are supposed to produce, which don't exist on
  `main`. Not blocking (the compatibility review that produced the tagged
  `compat_v1` worked from a human read of this inventory, not these files
  directly), but worth pulling in if they're still accurate against current
  inputs.
- `results/compat_evidence_sheet.md`, `compat_original_docs.md`, and three
  scripts (`11c_evidence_sheet_v3.py`, `11d_original_docs.py`,
  `03_cytotox_classify.py`) with no equivalent reference on `main` — likely
  superseded drafts, unconfirmed.
- `results/crosswalk_dtxsid_validation.csv` and `ctd_rescue_review.csv` —
  **already superseded**, don't need pulling: the versions on `main` are
  identical (`crosswalk_dtxsid_validation.csv`) or a completed, later
  version with reviewer decisions and rationale filled in
  (`ctd_rescue_review.csv`, confirmed by diff 2026-11-26) of what this
  branch holds.

**Decision (2026-11-26, Chloe):** reviewing the first three groups above and
merging whatever is real is assigned to the agent workflow, not done ad hoc
here — do not merge the branch wholesale (it predates scripts 12-15 and the
step13/14 results, so a full merge would roll back newer committed work).

## Known open items

- `docs/competition_rules.md` records that the competition publishes no rules
  beyond a research paper and an abstract.
- `results/assay_review_agreement.csv` reports 45 endpoints moved out of
  Category A; `docs/decision_log.md` reports 44 of 65. One is wrong, not yet
  reconciled.
- `docs/decision_log.md` has unfilled placeholders (`[REASON]`, `[DATE]`,
  `[HASH]`, `<hash>`, `[CONFIRM yes/no]`) and two corrupted sentences.
- ~~`docs/data_dictionary.csv` has never been committed~~ - resolved 2026-11-27
  (it is committed; it describes `obs_table_v1.csv`).
- Two DRAFT amendments (Tier 2 definition, oil rule), dated 2026-11-23, are
  still awaiting the student's approval.
- The `backup-untracked` branch disposition (see above).
- **`pipeline-audit` finding (2026-11-26, corrected same day):** the three
  `compat_*` inventory files `11a`/`11b` are supposed to produce aren't on
  `main` — but they do exist, on the `backup-untracked` branch (see above);
  they were never missing, just never merged. First audit pass reported
  "not in git history anywhere" before checking other branches, which was
  wrong — `pipeline-audit` now checks `git log --all` before reporting
  anything as missing, not just the working tree.
- **`pipeline-audit` finding (2026-11-26):** `scripts/16_sensitivity_flagged.py`
  (commit `2a74e30`, authored `chloeli8350`) was added, by its own docstring,
  "after step 13/14 results were generated." There is no corresponding entry
  in `docs/decision_log.md` — every other post-freeze addition in this
  project (Amendments A-K) has a dated entry stating explicitly what had and
  had not been viewed when it was written, and this one doesn't. This is
  exactly the situation `docs/methodology.md`'s pre-registration rule and
  `CLAUDE.md`'s "write a dated amendment... before continuing" rule exist
  for. This isn't something to silently fix (deciding whether the exclusion
  rule is sound, and whether it was influenced by already-seen results, is
  the kind of judgment call that belongs to the student) — flagging it here
  so it doesn't go unnoticed before the Dec 1 deadline.

## Added 2026-11-27

- `scripts/17_posthoc_extension.py`, `scripts/17_hurdle_models.R` -> `results/step17_hurdle_model.csv`, `step17_hurdle_diagnostics.csv`, `step17_hurdle_feasibility.csv`, `step17_evidence_gap_priority.csv` (`step17_obs_work.csv` is the model input). Tag `step17_results_v1`. Amendment L.
- `docs/data_dictionary.csv` (columns of `data/processed/obs_table_v1.csv`), `requirements.txt`, `tests/test_pipeline.py`.
- `results/compat_assay_class_inventory.csv`, `compat_ctd_vocab_counts.csv`, `compat_overlap_counts.csv` (from `backup-untracked`; outputs of 11a/11b; not re-run here), and `results/tier1_cas9_in_toxcast.csv`, `tier1_cas9_review.csv`, `tier1_clean_rule_flagged.csv`, `tier1_rule_flagged.csv` (tier 1 review files from `backup-untracked`).
- Steps 18-20: `scripts/18_identity_sensitivity.py`, `19_model_spec_sensitivity.R`, `20_validation.py` -> `results/step18_*`, `step19_*`, `step20_*`. Steps 21A-21D: `scripts/21a_*`..`21d_*` -> `results/step21a_*`..`step21d_*`; registry `docs/novel_analysis_registry.csv`; checker `scripts/21_agent_loop_check.py`.
- Step 22: `scripts/22_tier2_sensitivity.py` -> `results/step22_*`, `data/processed/obs_table_tier2_v1.csv` (tag `step22_results_v1`). Step 23: `scripts/23_er_ar_reference_check.py` -> `results/step23_*` (tag `step23_results_v1`). Raw inputs in `data/raw/toxcast/` (not committed).
- Housekeeping 2026-11-27: `results/tier1_spotcheck.csv` is the seeded sample (seed 20261127) of 30 Tier 1 chemicals for the CompTox Dashboard spot check; result columns are empty until the lookups are done. Tags `step21a_results_v1` .. `step21d_results_v1` (annotated, created after the work was committed). See the decision log entry "2026-11-27 - Housekeeping".
- Step 24: `scripts/24_power_simulation.py` -> `results/step24_power.csv` (post hoc detectable-effect simulation; decision log 2026-11-27).
- Step 25: `scripts/25_activity_variants.py` -> `results/step25_activity_variants.csv` (decision log 2026-11-27).
- Step 26 (Amendment P, post hoc): `scripts/26_pubmed_attention_fetch.py` -> `data/processed/pubmed_attention_v1.csv`, `pubmed_chem_counts_v1.csv`, `pubmed_gene_counts_v1.csv`, `pubmed_fetch_meta_v1.json`; `scripts/26_attention_models.R` -> `results/step26_models.csv`, `step26_diagnostics.csv`, `step26_descriptive.csv`, `step26_auc.csv`, `step26_repro_check.csv`; `scripts/26_figure.py` -> `figures/fig4_attention.(png|pdf)`; `scripts/22_paper_tables.py` writes manuscript Tables 1-4 and `paper/build_pdf.py` builds `paper/manuscript.pdf` (decision log 2026-11-27, Amendment P). Tag `amendmentP_prereg_v1` (plan, commit 3acf8d4) is local only; see the decision log.
- Step 27 (Amendment Q, post hoc): `scripts/27_use_class.py` -> `results/step27_use_class.csv`; `scripts/27_class_adjusted.R` -> `results/step27_models.csv`, `step27_auc.csv`, `step27_class_counts.csv` (decision log 2026-11-27, Amendment Q). Tags `amendmentQ_prereg_v1` (plan, e2b7018) and `step27_results_v1` are local only.
- Step 28 (post hoc validation): `scripts/28_text_comention_check.py` -> `results/step28_text_comention.csv` (direct PubMed title/abstract co-mention counts for the 205 active-uncurated observations; decision log 2026-11-27). Table 5 and the 75% figure use it. Tag `step28_results_v1` is local only.

## Added 2026-11-29

- Step 29 (exploratory, inconclusive): `scripts/29_target_overlap.py` -> `results/step29_target_overlap.csv` (decision log 2026-11-27). Not reported in the manuscript.
- Step 30: `scripts/30_audit_sample_check.py` -> `results/step30_audit_sample_check.csv` (desk review of the 28 name disagreements; see `docs/AI_USAGE.md` in `results/tier1_audit_sample_50.csv`: 21 equivalent, 4 now Tier 3, 2 polymers, 1 unsure). The human Dashboard review of the 50 chemicals by C.L. is recorded in the `reviewer1` and `note` columns of that file (48 ok, 2 unsure) and in `results/audit_forms/identity_audit_reviewer1_completed.xlsx` (added 2026-11-29); `reviewer2` is empty because there was no second reviewer.
- Step 31: `scripts/31_workflow_figure.py` -> `figures/fig0_workflow.*` (manuscript Figure 1).
- Steps 32-33: `scripts/32_audit_forms.py` -> `results/audit_forms/` (optional human review forms, unfilled); `scripts/33_audit_agreement.py` (needs the filled forms; not run).
- Step 34: `scripts/34_pubchem_lookup_check.py` -> `results/step34_pubchem_lookup.csv` (automated PubChem identity lookup of 80 chemicals: 70 confirmed, all 15 analysed chemicals). `scripts/34_dashboard_lookup.py` needs a CTX API key and was never run. `results/dashboard_fields_from_local_dsstox.csv` is an export from the study's own DSSTox dump, not a Dashboard lookup.
- Step 35 (post hoc): `scripts/35_auc_replication_check.py` independently re-implements the unadjusted cross-validated AUC comparison of step 26 and repeats it over 100 fold assignments and with a bootstrap that repeats the cross-validation (output printed; summarised in the decision log 2026-11-29 and manuscript section 4.3).
- Manuscript: `paper/manuscript.md` and `paper/abstract.md` are the sources (built by `paper/build_pdf.py` into `paper/manuscript.pdf` and `paper/manuscript.docx`). `paper/manuscript_revised.docx` is the authors' editable Word version after the 2026-11-29 review revision; the markdown source was regenerated from it on 2026-11-29 so the two have the same text.

- 2026-11-29: `results/tier1_dashboard_pull.csv` is the live Dashboard capture (name, CAS) for the 30 spot-check chemicals, made by `scripts/18_dashboard_pull.py`.

- Merged 2026-11-29 from branch `claude/wonderful-brown-alnhw6`: `scripts/18_dashboard_pull.py` (shares the number 18 with `scripts/18_identity_sensitivity.py`; it is the live Dashboard pull), `results/tier1_dashboard_pull.csv` (30-chemical spot check, CAS matched 30 of 30), `results/tier1_audit_sample_50_dashboard_pull.csv` and `results/tier1_audit_50_final.csv` (50-chemical sample: live Dashboard pull with CAS matched 50 of 50, combined with reviewer 1's labels: 48 ok, 2 unsure), `results/tier1_audit_sample_50_reviewer1.xlsx` (the completed form). `paper/manuscript_current_with_audit.md` and `paper/manuscript_current_editable.docx` are earlier copies of the paper from that branch; `paper/manuscript.md` and `paper/manuscript_revised.docx` are current.

- `docs/STATISTICAL_REVIEW_PACKET.md` (2026-11-30): one-page guide, questions and message for an independent statistical review. No review has been done.

- Conference-format paper (2026-12-01): `paper/conference/build_conference_paper.py` builds `paper/conference/signal_vs_record_conference.docx` and `.pdf` (two-column, 9 pages) from the competition Word file's text, using figures in `paper/conference/figures/` (`fig0_workflow.png` is the workflow figure with 87% instead of 86%; the others are copies of `figures/fig1-fig4` and the evidence-gap figure from the Word file). It lays out existing results and changes no number. `paper/manuscript.*` remains the full-length source.
- Conference paper additions (2026-12-01): `paper/conference/make_evidence_flow_figure.py` -> `paper/conference/figures/figure_evidence_flow.png` (Fig. 2 of the conference paper, built only from counts already in the manuscript: 236 / 17 / 14 / 205 and 154 / 33 / 18); `paper/conference/figures/fig_gap.png` is the earlier two-bar version and is no longer used in the paper (kept, not deleted). `CITATION.cff` at the repository root (authors, v1.0, Zenodo DOI; no license field).

## Added 2026-12-03

- `paper/conference/signal_vs_record_conference.pdf`: the final conference version of the paper ("A Missing Record Is Not Evidence of Absence", Li and Mav), a condensed rewrite of `paper/manuscript.md`. It is the reference for what the paper says. Its headline numbers (6,115 observations; 17/222 and 205/222; 6/104 vs 0/350 strict; AUC 0.687 / 0.730, gain 0.043) were re-checked against `results/obs_table_counts.csv`, `step13_2x2.csv`, `step26_auc.csv` and all match. `paper/manuscript.md` is the longer working text with an older title; it was not rewritten.
- Four older drafts were renamed with the `superseded_` prefix (see the superseded table above). Nothing was deleted.

## Housekeeping notes added 2026-12-03

**Script numbers used twice (both scripts are real; the number is just shared):**

| No. | Scripts |
|---|---|
| 18 | `18_identity_sensitivity.py` (identity sensitivity, Amendment M); `18_dashboard_pull.py` (live CompTox Dashboard pull) |
| 22 | `22_tier2_sensitivity.py` (Tier 2 sensitivity, step 22); `22_paper_tables.py` (builds manuscript tables, belongs with step 26) |
| 34 | `34_pubchem_lookup_check.py` (the one used in the paper); `34_dashboard_lookup.py` (needs a CTX API key, never run, kept for provenance) |

`33_audit_agreement.py` has not been run: it needs the filled audit forms (`results/audit_forms/`), which exist only for reviewer 1.

**Superseded in place (not renamed, because frozen tags or scripts still read these names):** `data/processed/chemicals_tiered_all.csv` (use `chemicals_tiered_all_clean.csv`), `data/processed/dsstox_ctd_chem_crosswalk.csv` (use `..._v2.csv`), `data/processed/pair_table_v1.csv` (use `obs_table_v1.csv`).

**Helper scripts not listed above:** `scripts/log_ctd_data_versions.py` (adds the three CTD files to `docs/data_versions.csv`); `scripts/python/find_flag_names.py` and `inspect_flags.py` (look up ToxCast QC flag meanings, used to write the endpoint-state rules); `scripts/python/merge_reviews.py` (merges two assay reviews into `results/assay_review_final.csv`); `scripts/python/register_raw_files.py` (adds raw files and SHA-256 hashes to `docs/data_versions.csv`).

**Other `results/` files, by producing script:** `assay_c6_malformed.csv`, `assay_category_rule_counts.csv`, `assay_excluded_nonhuman.csv`, `assay_family_counts.csv`, `assay_unmapped.csv` (`05_assay_eligibility.py`); `ctd_dropped.csv`, `ctd_unmatched_chemicals.csv` (`08_load_ctd.py`, `09_chemical_crosswalk.py`); `exclusion_log.csv`, `fda_dsstox_join.csv`, `toxcast_file_inventory.csv`, `toxcast_file_structure.csv`, `toxcast_version_check.csv` (`01_inspect_source_columns.R`, `03a_toxcast_inventory.R`); `pair_opportunity_distribution.csv` (`07a_assay_inventory.py`); `tier1_absent_from_toxcast.csv`, `tier1_material_flags_review.csv` (identity cleanup, `scripts/python/`); `compat_labels_reviewer1_filled.csv`, `compat_labels_reviewer2.csv` (the two compatibility reviewers' raw labels, merged into `compat_agreement.csv`). Producers were inferred from the code; check a script before relying on this.

**Other `docs/` files:** `data_log_raw.txt` (hashes of the FDA and DSSTox files), `data_sources.csv`, `ctd_action_vocabulary.csv` (CTD action terms used for the compatibility review), `assay_families.md`, `portfolio_index.md`, `tasks.md`, `video_concept.md`, `discussion_model_example.md`, `literature_review.md`, `HANDOFF.md` (earlier session notes; partly out of date). `docs/methodology_v2.md` is now `superseded_methodology_v2.md`.
