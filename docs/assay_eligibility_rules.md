# Assay eligibility rules (Step 2.5) — v1

Status: v1. Draft v0 written 2026-11-23 from the actual annotation values of the 1,321 endpoints tested on ≥1 Tier 1 chemical; decisions below settled and reviewed with the mentor 2026-11-23, BEFORE coding and BEFORE any CTD results were viewed.
Reviewed by: Chloe and Vivek  Date approved: 11/23/26

Inputs: data/processed/assay_endpoints_all.csv (one row per endpoint) and data/processed/assay_annotation.csv (endpoint × human gene).
Columns used (all from EPA annotation files, never from activity outcomes): `mapping_status`, `multi_gene`, `intended_target_type`, `design_type`, `design_type_sub`, `assay_format_type`, `cell_viability_assay`, `burst_assay`, `assay_endpoint_name`, `signal_direction`.

## How the rules are applied
Rules are applied **in order; the first rule that matches decides** the category. Every endpoint gets exactly one outcome and a one-line `category_reason` naming the rule (e.g. `Q1 cell_viability_assay=1`). Anything that matches no rule ends up in **C-unresolved** (rule Z) — nothing passes into Category A by default.

---

## Step 1. QC-only list (Category C, `qc_only` = TRUE)
Used only for quality control, never as evidence of gene-specific activity (Sec. 4.1). Applied first, so viability assays stay on the QC list whatever their target species.
| Rule | Condition | Why |
|---|---|---|
| Q1 | `cell_viability_assay` = 1 | EPA flags it as a viability assay |
| Q2 | `burst_assay` = 1 | Used in EPA's cytotoxicity burst calculation |
| Q3 | `design_type` = viability reporter | Measures cell health, not a target |
| Q4 | `design_type` = background reporter (`design_type_sub` = artifact detection) | Detects assay interference (e.g. autofluorescence, reporter inhibition) — Decision 2 |

## Step 1b. Exclusion (not categorized)
| Rule | Condition | Outcome |
|---|---|---|
| E1 | `mapping_status` = non_human_only | Excluded, reason `non_human_target` (no ortholog guessing, Sec. 4.1) |

## Step 2. Category C — nonspecific or ambiguous
| Rule | Condition | Why |
|---|---|---|
| C1 | `mapping_status` = no_entrez_gene_mapping | No verified human gene → mapping unresolved |
| C2 | `assay_format_type` = organism | Whole-organism readout (e.g. zebrafish) |
| C3 | `intended_target_type` ∈ {cellular, organism} | Target is a cell/organism state, not a gene product |
| C4 | `design_type` ∈ {morphology, growth, membrane potential, migration, differentiation, apoptosis, respirometric, distribution} reporter | Phenotypic / general-stress / mitochondrial readouts (plan list) |
| C5 | `design_type_sub` ∈ {electrical activity, neurite outgrowth, synaptogenesis and neurite maturation, cell phenotype, tubulogenesis, embryo development, ATP content, cell number, dna content, nuclei count, living cells, dead cells, metabolic activity, real-time cell-growth kinetics, protein content, dehydrogenase activity determination, caspase activity} | Network-level, viability-like or phenotypic readouts |
| C6 | `design_type` not a recognized EPA value (malformed cell) | Annotation unresolved; list for manual check (1 such endpoint seen: text containing "THRA") |

## Step 3. Category B — pathway or target-family
| Rule | Condition | Why |
|---|---|---|
| B1 | `multi_gene` = TRUE | Endpoint maps to >1 gene (plan: multi-gene → B or C) |
| B2 | `intended_target_type` ∈ {pathway, rna, extracellular, molecular messenger, hormone, chemical, dna} | Readout is a pathway, expression level or downstream product, not one target's activity |
| B3 | `design_type_sub` ∈ {immunoassay: elisa, cytokine-specific antibody bead-based method, hormone induction, metabolite detection, cAMP measurement, intracellular calcium} | Quantifies a downstream product or second messenger — Decision 3 |
| B4 | `design_type` = cytokine quantitation reporter | Downstream secreted product |
| B5 | `assay_endpoint_name` contains `_CIS` (Attagene cis-factorial) | Response-element reporter: any factor binding that element can drive it — Decision 1 |

## Step 4. Category A — gene-specific
An endpoint is Category A only if ALL hold:
1. `mapping_status` = human_gene and `multi_gene` = FALSE (exactly one verified human NCBI Gene ID),
2. `intended_target_type` = protein,
3. `design_type` ∈ {binding reporter, enzyme reporter, biochemical reporter, conformation reporter, inducible reporter, functional reporter, ratiometric},
4. it was not caught by any rule above.

Typical A: radioligand binding to one receptor (e.g. NVS), enzyme activity on one purified enzyme, single-receptor transactivation (e.g. GAL4–ligand-binding-domain reporters, Attagene `_TRANS`), single-receptor β-lactamase/luciferase reporters (Tox21).

`review_needed` = TRUE (Category A kept, but checked by hand before freezing) when:
- `design_type` = inducible reporter AND `assay_format_type` = cell-based (confirm it reads one receptor, not a response element), or
- `design_type` ∈ {functional reporter, ratiometric}.

## Step 5. Catch-all
| Rule | Condition | Outcome |
|---|---|---|
| Z | Anything not matched above | Category C, reason `unresolved_no_rule_matched` |

---

## Second requirement: CTD compatibility (Sec. 4.1) — provisional
`compat_candidate` = TRUE (provisional) for Category A endpoints whose measurement implies a direction or type that a CTD interaction category could match (binding; enzyme activity increase/decrease; receptor agonist/antagonist — from `signal_direction` and endpoint name). Final decision after Part 5 Step 5.2.

## Manual review (quality control of the rules themselves)
- Every `review_needed` endpoint is checked against EPA's assay description (`assay_component_endpoint_desc`, `assay_desc`) by **two reviewers working independently**; record each reviewer's call and the agreed final call.
- Report agreement (number and % of endpoints where both reviewers agreed before discussion).
- A reviewer may move an endpoint **down** (A→B or A→C) with a one-line reason; moving an endpoint **up** into A is not allowed by review alone.
- Reviewers see only annotation text, never activity or CTD results.

## Recording
For each endpoint: `category` (A/B/C/excluded), `category_reason` (rule ID + one line), `qc_only`, `review_needed`, `compat_candidate`, `reviewed_by`.
Report in the paper: number of endpoints assigned by each rule (table), so readers can see which rules drove the classification.

## Decisions (settled 2026-11-23)
1. **Attagene `_CIS` → Category B; `_TRANS` → Category A** (with `review_needed`, as cell-based reporters). A cis reporter responds to any factor binding its DNA response element; a trans reporter reads one receptor.
2. **Background reporters (artifact detection) → QC-only.** They detect assay interference, not target biology.
3. **cAMP and intracellular calcium → Category B.** Second messengers are downstream of the named target, matching the plan's definition of B.
4. **Review scope:** if `review_needed` endpoints ≤ 100, both reviewers review all of them. If > 100, both review a random sample of 60 (fixed random seed, recorded) **plus every functional reporter and ratiometric endpoint**; agreement and the down-classification rate in the sample are reported as estimates for the whole set.
5. **Sensitivity analysis:** primary analysis uses Category A only; a pre-specified sensitivity analysis repeats it with Category A + B.
