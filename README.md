# signal-vs-record

Reproducible analysis of EPA ToxCast bioactivity and CTD curated evidence for
FDA-source food-use chemicals.

## Question

For FDA-listed food-use chemicals (FoodSubstances, SCOGS, GRAS, colour
additives), to what extent is *in vitro* chemical-gene bioactivity measured by
EPA ToxCast (invitrodb v4.3) associated with a curated human chemical-gene
interaction record in the Comparative Toxicogenomics Database (CTD)? Pairs where
ToxCast shows activity but CTD has no record are marked.

The study treats disagreement as informative rather than as error. A chemical
with ToxCast activity and no CTD record may be understudied in the literature
rather than inactive, so the amount of published work on each chemical is
modelled as a variable and not only noted as a limitation.

Agreement between two databases does not establish that a chemical is or is not
harmful. This project makes no safety claim about any individual food chemical.

**Terminology.** "Assay coverage" means which chemicals and gene targets are
actually tested by ToxCast assays. It has nothing to do with sequencing depth.

## Study design and status

The analysis runs in a fixed order. The rules for each stage were written down,
and where possible frozen as git tags, before the next stage's results were
examined, so that the rules could not be tuned toward a result.

| Part | Stage | Status | Freeze tag(s) |
|---|---|---|---|
| 1 | Chemical identity resolution and tiering | complete | `tier1_v1`, `tier1_file_v1` |
| 2 | ToxCast load, assay classification (A/B/C), endpoint states | complete | `assay_elig_v1`, `assay_elig_v1.1` |
| 3 | Cytotoxicity handling | complete | `cytotox_v1` |
| 4 | CTD load and DSSTox-CTD chemical crosswalk (with DTXSID validation and rescue) | complete | `chem_link_v1`, `crosswalk_v1`, `chem_link_v2` |
| 5 | Identity audit v2, assay-to-CTD compatibility crosswalk, observation table, feasibility check | complete | `identity_audit_v2`, `compat_v1`, `pair_table_v1`, `analysis_plan_v1`, `obs_table_v1` |
| 6 | Descriptive analysis, exploratory model, figures, sensitivity analyses | complete | `step13_results_v1`, `step14_results_v1` |
| 7 | Post hoc and exploratory extensions: hurdle model, identity and model sensitivity, validation, Tier 2, power simulation, independent PubMed attention (Amendment P), use-class adjustment (Amendment Q), text co-mention check, audit checks, AUC replication check (steps 17-35) | complete; each is labelled post hoc or exploratory in the manuscript | `step17_results_v1` .. `step27_results_v1`, `amendmentP_prereg_v1`, `amendmentQ_prereg_v1` |

The order of decisions and what had been seen when each was made is recorded
in dated entries in [docs/decision_log.md](docs/decision_log.md) (Amendments
A–Q). Some tags were created together on one commit rather than at the moment
each stage was frozen; see the tagging integrity note in
[docs/FILE_MANIFEST.md](docs/FILE_MANIFEST.md).

## Headline counts

| Quantity | n | Source |
|---|---|---|
| FDA FoodSubstances records | 3,970 | `results/funnel.csv` |
| Unique CAS numbers across FDA lists | 3,495 | `results/funnel.csv` |
| Tier 1 chemicals (primary identity set) / Tier 2 / Tier 3 | 2,720 / 221 / 554 | `docs/FILE_MANIFEST.md` |
| Tier 1 chemicals with ToxCast hit calls | 831 | `results/funnel.csv` |
| Tier 1 chemicals with a Category A result | 786 | `results/funnel.csv` |
| Category A endpoints (after the ATAD5 correction) | 292, covering 198 human genes | `docs/FILE_MANIFEST.md` |
| Tier 1 chemicals with an accepted CTD link (v2, incl. 97 rescued) | 705 | `results/funnel_ctd_link_v2.csv` |
| Analysis population (Category A result and accepted CTD link) | 523 | `results/funnel_ctd_link_v2.csv` |
| ...of which have at least one curated human gene interaction | 250 | `results/funnel_ctd_link_v2.csv` |
| Analysable observations: strict (Primary classes) / Primary+Related | 454 / 6,115 | `results/obs_table_counts.csv` |

The v1 crosswalk population (n = 426) appears in older files and log entries;
it was replaced by the v2 crosswalk under Amendments D/E.

## Repository layout

```
scripts/          the pipeline, numbered in run order (R and Python)
  python/         identity cleanup helpers and review-merging utilities
  git-hooks/      shared pre-push hook and remote-watch script (see its README)
data/raw/         downloaded source files - NOT committed
data/interim/     intermediate files - NOT committed
data/processed/   derived tables built by the scripts
docs/             rules, decision log, provenance, manifest, change log
results/          funnels, counts, review sheets, audit samples, analysis tables
figures/          paper figures (PDF and PNG)
paper/            manuscript source, final conference PDF (conference_version.pdf), references
renv.lock         pinned R package versions
.claude/agents/   agent definitions (tool configuration)
```

### Where to look first

| If you want... | Read |
|---|---|
| which file is authoritative for each step | [docs/FILE_MANIFEST.md](docs/FILE_MANIFEST.md) |
| the overall analysis plan | [docs/methodology.md](docs/methodology.md) |
| every dated decision and amendment | [docs/decision_log.md](docs/decision_log.md) |
| how chemicals are assigned Tier 1/2/3 | [docs/identity_rules.md](docs/identity_rules.md) |
| how assays are assigned Category A/B/C | [docs/assay_rules.md](docs/assay_rules.md), [docs/assay_eligibility_rules.md](docs/assay_eligibility_rules.md) |
| how endpoint states and cytotoxicity are handled | [docs/endpoint_state_rules.md](docs/endpoint_state_rules.md), [docs/cytotox_crosswalk.md](docs/cytotox_crosswalk.md) |
| how assay classes map to CTD interaction types | [docs/compatibility_rationale.md](docs/compatibility_rationale.md), `results/compat_agreement.csv` |
| raw file versions and SHA-256 hashes | [docs/data_versions.csv](docs/data_versions.csv) |
| ToxCast field definitions | [docs/toxcast_fields.md](docs/toxcast_fields.md) |
| a plain-English log of every change | [docs/log.md](docs/log.md) |

The rule files are authoritative. If a note or guide conflicts with them, the
rule file wins and the conflict is reported, not silently resolved.

Nothing is deleted from this repository. Earlier versions are renamed with a
`superseded_` prefix and kept, so that older numbers can be traced.

## Data sources

Raw data is **not** committed (`data/raw/`, `data/interim/` and the large CTD
interaction parquet are in `.gitignore`). To reproduce the analysis, download:

| Source | Files | Where |
|---|---|---|
| FDA food substances, SCOGS, colour additives | `FoodSubstances.csv` and related lists | FDA |
| EPA DSSTox / CompTox Chemicals Dashboard | FDAFOODSUBS chemical list export | https://comptox.epa.gov/dashboard |
| EPA ToxCast invitrodb v4.3 | mc5-6 hit calls (AUG2024), assay annotations, target mappings, cytotox file, release note | https://www.epa.gov/comptox-tools/exploring-toxcast-data |
| CTD | `CTD_chem_gene_ixns`, `CTD_chemicals`, `CTD_genes` | https://ctdbase.org/downloads/ |

Every raw file is registered in `docs/data_versions.csv` with its version,
URL, download date and SHA-256 hash, so you can confirm you have the same
inputs. The ToxCast hit-calls file is named `AUG2024` while the other summary
files are `AUG2025`. This is EPA's own naming within the v4.3 release and is
documented in `docs/toxcast_fields.md`.

## Running the pipeline

All scripts run from the project root and use relative paths.

**Setup**

- R: open `signal-vs-record.Rproj` (renv activates through `.Rprofile`), then
  run `renv::restore()`. Uses tidyverse, readxl and lme4.
- Python 3: pandas, numpy, matplotlib, pyarrow (for parquet) and pypdf.

**Run order**

| Step | Script | Produces |
|---|---|---|
| 01 | `scripts/01_inspect_source_columns.R` | source column checks |
| 02 | `scripts/python/clean.py` (uses `detect.py`) | `data/processed/chemicals_tiered_all_clean.csv` |
| 03 | `scripts/03_load_toxcast.py`, `03a_toxcast_inventory.R` | ToxCast endpoints for Tier 1, file inventory |
| 04 | `scripts/04_assay_annotation.py` | `data/processed/assay_annotation.csv` |
| 05 | `scripts/05_assay_eligibility.py`, `05b_finalize_eligibility.py` | `data/processed/assay_eligibility_v1.csv` |
| 06 | `scripts/06_toxcast_endpoint_states.py` | endpoint states |
| 07 | `scripts/07_cytotox_classify.py`, `07a_assay_inventory.py` | cytotoxicity classes, assay inventory |
| 08 | `scripts/08_load_ctd.py` | CTD human interactions, PubMed counts |
| 09 | `scripts/09_chemical_crosswalk.py` | DSSTox-CTD crosswalk v1 |
| 10 | `scripts/10_ctd_rescue.py` | crosswalk v2 (DTXSID validation, rescue) |
| 11 | `scripts/11a_compat_inventory.py`, `11b_compat_counts.py`, `11c_evidence_sheet.py` | compatibility inventory and evidence sheet |
| 12 | `scripts/12_build_pair_table.py`, `12b_build_obs_table.py`, `12c_feasibility.py` | pair table, observation table, feasibility check |
| 13 | `scripts/13_descriptive_analysis.py` | `results/step13_*.csv` |
| 14 | `scripts/14_exploratory_model.R` | `results/step14_*.csv` |
| 15 | `scripts/15_figures.py` | `figures/` |
| 16 | `scripts/16_sensitivity_flagged.py` | `results/step16_flagged_sensitivity.csv` (post hoc) |
| 17 | `17_posthoc_extension.py`, `17_hurdle_models.R` | hurdle model, evidence-gap table (`results/step17_*`) |
| 18 | `18_identity_sensitivity.py`, `18_dashboard_pull.py` | identity sensitivity; live Dashboard spot check |
| 19-20 | `19_model_spec_sensitivity.R`, `20_validation.py` | model-specification sensitivity; computational checks |
| 21 | `21a_*` .. `21d_*`, `21_agent_loop_check.py` | four exploratory checks and their checker |
| 22 | `22_tier2_sensitivity.py`, `22_paper_tables.py` | Tier 2 sensitivity; manuscript tables |
| 23-25 | `23_er_ar_reference_check.py`, `24_power_simulation.py`, `25_activity_variants.py` | ER/AR reference check, power, activity variants |
| 26 | `26_pubmed_attention_fetch.py`, `26_attention_models.R`, `26_figure.py` | independent PubMed attention, models, figure 4 |
| 27 | `27_use_class.py`, `27_class_adjusted.R` | use-class adjustment |
| 28-30 | `28_text_comention_check.py`, `29_target_overlap.py`, `30_audit_sample_check.py` | text co-mention, target overlap, audit sample check |
| 31-33 | `31_workflow_figure.py`, `32_audit_forms.py`, `33_audit_agreement.py` | workflow figure; audit forms; agreement (33 not run, needs filled forms) |
| 34 | `34_pubchem_lookup_check.py` (`34_dashboard_lookup.py` was never run) | PubChem identity lookup |
| 35 | `35_auc_replication_check.py` | AUC replication check |

Script numbers 18, 22 and 34 are each used by two scripts; see `docs/FILE_MANIFEST.md` (housekeeping notes). Helper scripts: `scripts/log_ctd_data_versions.py`, and in `scripts/python/`: `clean.py`, `detect.py`, `find_flag_names.py`, `inspect_flags.py`, `merge_reviews.py`, `register_raw_files.py`.

Some steps include human review. Their outputs are committed CSVs (for example
`results/assay_review_final.csv`, `results/ctd_rescue_review.csv`,
`results/identity_audit_v2_final.csv`, `results/compat_agreement.csv`) that
later scripts read, so re-running a script does not redo the review.

Scripts with a `superseded_` prefix are kept for provenance and are not part of
the pipeline. `11c_evidence_sheet_py311.py` is a Python 3.11-compatible copy of
`11c_evidence_sheet.py` (not a separate step). `docs/methodology.md` is the
current methodology; `docs/superseded_methodology_v2.md` is an older export.

## Method notes

- **Identity.** Chemicals are matched across sources on CAS Registry Numbers,
  with DSSTox substance identifiers (DTXSID) linking the FDA list to ToxCast.
  Each chemical carries a confidence tier under deterministic rules. Salts,
  hydrates and isomers are never merged. Unmatched chemicals are kept as an
  explicit group, and the loss at each step is reported as a funnel.
- **Assay eligibility.** ToxCast endpoints are classified A, B or C by how
  directly the readout reflects a single named human gene product. Only
  Category A endpoints enter the comparison.
- **Cytotoxicity.** Activity near cytotoxic concentrations can reflect cell
  stress rather than a specific interaction. The primary analysis uses a
  burst-informed rule, with lenient and unfiltered definitions as
  pre-specified sensitivity analyses.
- **Compatibility.** Each Category A assay class is labelled Primary, Related or
  excluded with respect to CTD interaction types, by two independent reviewers
  with written resolution. The strict (Primary-only) level is the primary level.
  Related classes are secondary and exploratory.
- **Unit and outcome.** The unit is a chemical-gene-relationship observation
  (Binding or Activity). The outcome is a curated human CTD record of the same
  relationship type.
- **Missing is not inactive.** A chemical absent from ToxCast is "not measured."
  A pair with no CTD record is "no curated human evidence," never evidence of
  no effect. A chemical with no CTD match is kept separate from a matched
  chemical with no gene record. Pairs ToxCast did not test are not counted as
  disagreements.

## AI usage

See [docs/AI_USAGE.md](docs/AI_USAGE.md) for what was created with AI help and
what the authors checked themselves.

## Known open items

- The paper cites release `v1.0` (tag `v1.0`, archived on Zenodo, DOI
  10.5281/zenodo.24667058). The older tags `submission_v1` and `manuscript_v1`
  are not used by the paper.
- The final paper is `paper/conference/signal_vs_record_conference.pdf`. `paper/manuscript.md` is
  the longer working text and may differ in wording.
- The 30-chemical CompTox Dashboard spot check was a scripted CAS comparison
  (`scripts/18_dashboard_pull.py`, CAS matched 30 of 30; no human reviewer).
  The final paper says this; check `paper/manuscript.md` for older wording.
- The restricted-assay-universe sensitivity analysis was not performed.
- The AUC intervals come from bootstrapping pooled out-of-fold predictions and
  do not include refitting variation (see the paper's limitations and
  `scripts/35_auc_replication_check.py`).
- Tags created after the work was committed are described in
  `docs/FILE_MANIFEST.md` and `docs/decision_log.md`.

## Contributing

Work on a branch and commit with clear messages. Do not commit raw data. Do not
run `git tag`, `git push`, or any force operation on behalf of someone else: the
student tags and pushes. Install the shared pre-push hook from
`scripts/git-hooks/` (instructions in its README). After any change, add three
plain-English lines to `docs/log.md`: what changed, why, and what to check.
