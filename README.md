# signal-vs-record

Reproducible analysis of EPA ToxCast bioactivity and CTD curated evidence for
FDA-source food-use chemicals.

## Question

For FDA-listed food-use chemicals, how far does *in vitro* chemical-gene
bioactivity measured by EPA ToxCast agree with curated human chemical-gene
interactions recorded in the Comparative Toxicogenomics Database (CTD)?

The study treats disagreement as informative rather than as error. A chemical
with ToxCast activity and no CTD record may be understudied in the literature
rather than inactive, so the amount of published work on each chemical is
modelled as a variable and not only noted as a limitation.

Agreement between two databases does not establish that a chemical is or is not
harmful. This project makes no safety claim about any individual food chemical.

## Study design

The analysis runs in a fixed order, and the rules for each stage were written
and frozen as git tags before the ToxCast-versus-CTD comparison was examined, so
that the rules could not be tuned toward a result.

| Part | Stage | Status | Freeze |
|---|---|---|---|
| 1 | Chemical identity resolution and tiering | complete | `tier1_v1`, `tier1_file_v1` |
| 2 | ToxCast load, assay classification and endpoint states | complete | `assay_elig_v1`, `assay_elig_v1.1` |
| 3 | Cytotoxicity handling | complete | `cytotox_v1` |
| 4 | CTD load and DSSTox-CTD chemical crosswalk | complete | `chem_link_v1` |
| 5 | Assay-to-CTD compatibility crosswalk | not started | - |
| 6 | Comparison, models and figures | not started | - |

No ToxCast-versus-CTD association has been examined at the time of writing.

## Headline counts

| Quantity | n |
|---|---|
| FDA food-substance records | 3,970 |
| Unique CAS numbers | 3,495 |
| Tier 1 chemicals (primary population) | 2,720 |
| Tier 1 chemicals with ToxCast hit calls | 831 |
| Tier 1 chemicals with a Category A result | 786 |
| Category A assay endpoints (after the ATAD5 correction) | 292, covering 198 human genes |
| Tier 1 chemicals with an accepted CTD link | 608 |
| Primary analysis population | 426 |
| Sensitivity population (at least one human gene interaction) | 227 |

Full step-by-step counts are in `results/funnel.csv` and `results/funnel_ctd_link.csv`.

## Repository layout

```
data/processed/   derived tables built by the scripts (raw data is not committed)
docs/             rules, decision log, data dictionary and provenance
paper/            manuscript draft and references
results/          funnels, counts, review sheets and audit samples
scripts/          the pipeline, numbered in run order
renv.lock         pinned R package versions
```

`docs/FILE_MANIFEST.md` says which file is authoritative for each step, lists the
frozen tags, and explains every file carrying a `superseded_` prefix. Nothing is
deleted from this repository: earlier versions are renamed, never removed, so
that older numbers can be traced.

## Data sources

Raw data is **not** committed. `data/raw/` and the large CTD interaction file are
excluded by `.gitignore`. To reproduce the analysis, download these yourself:

| Source | Files | Where |
|---|---|---|
| FDA food substances, SCOGS, colour additives | `FoodSubstances.csv` and related lists | FDA |
| EPA DSSTox / CompTox Chemicals Dashboard | FDAFOODSUBS chemical list export | https://comptox.epa.gov/dashboard |
| EPA ToxCast invitrodb v4.3 | mc5-6 hit calls (AUG2024), assay annotations, target mappings, cytotox file, release note | https://www.epa.gov/comptox-tools/exploring-toxcast-data |
| CTD | chemical-gene interactions, chemicals, genes | https://ctdbase.org/downloads/ |

Every raw file is registered in `docs/data_versions.csv` with its version and a
SHA-256 hash, so a reader can confirm they have the same inputs. The ToxCast
hit-calls file is named `AUG2024` while the other summary files are `AUG2025`;
this is EPA's own file naming within the v4.3 release and is documented in
`docs/toxcast_fields.md`.

## Running the pipeline

Scripts run from the project root and use relative paths. R dependencies are
pinned with `renv`; restore them with `renv::restore()`. Python steps use pandas.

Run the numbered scripts in `scripts/` in order. Scripts prefixed `superseded_`
are kept for provenance and are not part of the pipeline.

## Method notes

- **Identity.** Chemicals are matched across sources on CAS Registry Numbers,
  with DSSTox substance identifiers (DTXSID) linking the FDA list to ToxCast.
  Each chemical carries a confidence tier. Unmatched chemicals are kept as an
  explicit group rather than dropped, and the loss at each step is reported as a
  funnel.
- **Assay eligibility.** ToxCast endpoints are classified A, B or C by how
  directly the readout reflects a single named human gene product. Only Category
  A endpoints enter the primary comparison.
- **Cytotoxicity.** Activity near cytotoxic concentrations can reflect cell
  stress rather than a specific interaction, so the primary analysis uses a
  burst-informed rule with two pre-specified sensitivity analyses.
- **Absence of evidence.** A chemical-gene pair with no CTD record is coded as
  "no curated human evidence", never as evidence of no effect. Pairs ToxCast
  could not test are not counted as disagreements.

The rules themselves, with their dates and rationale, are in `docs/identity_rules.md`,
`docs/assay_rules.md`, `docs/assay_eligibility_rules.md`,
`docs/endpoint_state_rules.md` and `docs/decision_log.md`.

## AI assistance

An AI model (Claude) was used as one disclosed reviewer in the Part 2.5 assay
classification review, alongside a human reviewer, with the student adjudicating
all disagreements; and as a desk screen of the CTD chemical crosswalk, where the
student verified the flagged rows and a random sample. Both uses, and their
limits, are recorded in `docs/decision_log.md`. The analysis decisions, the
adjudications and the written work are the student's own.

## Status

This is an active student research project. Results sections are incomplete
because Parts 5 and 6 have not been run.
