"""
Step 2.5 - Apply docs/assay_eligibility_rules.md (v1) to every assay endpoint.

Usage (from project root, .venv active):
    python scripts/05_assay_eligibility.py \
        --ann data/raw/toxcast/assay_annotations_invitrodb_v4_3_AUG2025.xlsx

Inputs : data/processed/assay_endpoints_all.csv, data/processed/assay_annotation.csv (from Step 2.4)
Outputs:
    data/processed/assay_eligibility_draft.csv   one row per endpoint: category, category_reason, flags
    results/assay_category_rule_counts.csv       endpoints assigned by each rule (all / tested on Tier 1)
    results/assay_review_sheet.csv               endpoints for the two-reviewer check (Decision 4)
    results/assay_c6_malformed.csv               malformed annotation rows for manual check

Rules are applied in order; the first match decides. Only EPA annotation columns are used,
never activity outcomes. Nothing enters Category A by default (catch-all rule Z -> C).
"""
import argparse
import pandas as pd

SEED = 20261123        # fixed seed for the review sample (Decision 4) - recorded in the decision log
REVIEW_ALL_MAX = 100
REVIEW_SAMPLE_N = 60

KNOWN_DESIGN = {
    "inducible reporter", "binding reporter", "enzyme reporter", "viability reporter", "background reporter",
    "morphology reporter", "functional reporter", "biochemical reporter", "growth reporter",
    "cytokine quantitation reporter", "membrane potential reporter", "migration reporter",
    "differentiation reporter", "conformation reporter", "respirometric reporter", "ratiometric",
    "distribution reporter", "apoptosis reporter",
}
C3_TARGET = {"cellular", "organism"}
C4_DESIGN = {"morphology reporter", "growth reporter", "membrane potential reporter", "migration reporter",
             "differentiation reporter", "apoptosis reporter", "respirometric reporter", "distribution reporter"}
C5_SUB = {"electrical activity", "neurite outgrowth", "synaptogenesis and neurite maturation", "cell phenotype",
          "tubulogenesis", "embryo development", "atp content", "cell number", "dna content", "nuclei count",
          "living cells", "dead cells", "metabolic activity", "real-time cell-growth kinetics", "protein content",
          "dehydrogenase activity determination", "caspase activity"}
B2_TARGET = {"pathway", "rna", "extracellular", "molecular messenger", "hormone", "chemical", "dna"}
B3_SUB = {"immunoassay: elisa", "cytokine-specific antibody bead-based method", "hormone induction",
          "metabolite detection", "camp measurement", "intracellular calcium"}
A_DESIGN = {"binding reporter", "enzyme reporter", "biochemical reporter", "conformation reporter",
            "inducible reporter", "functional reporter", "ratiometric"}
COMPAT_DESIGN = {"binding reporter", "enzyme reporter", "biochemical reporter", "conformation reporter",
                 "inducible reporter"}


def norm(x):
    return "" if pd.isna(x) else str(x).strip().lower()


def classify(r):
    d, sub, tt = norm(r.design_type), norm(r.design_type_sub), norm(r.intended_target_type)
    ms, fmt, name = norm(r.mapping_status), norm(r.assay_format_type), str(r.assay_endpoint_name or "")
    multi = norm(r.multi_gene) == "true"
    # Step 1: QC-only
    if norm(r.cell_viability_assay) == "1":
        return "C", "Q1 cell_viability_assay=1", True
    if norm(r.burst_assay) == "1":
        return "C", "Q2 burst_assay=1", True
    if d == "viability reporter":
        return "C", "Q3 viability reporter", True
    if d == "background reporter":
        return "C", "Q4 background reporter (artifact detection)", True
    # Step 1b: exclusion
    if ms == "non_human_only":
        return "excluded", "E1 non_human_target", False
    # Step 2: Category C
    if ms == "no_entrez_gene_mapping":
        return "C", "C1 no verified human gene (mapping unresolved)", False
    if fmt == "organism":
        return "C", "C2 whole-organism format", False
    if tt in C3_TARGET:
        return "C", f"C3 intended_target_type={tt}", False
    if d in C4_DESIGN:
        return "C", f"C4 {d}", False
    if sub in C5_SUB:
        return "C", f"C5 {sub}", False
    if d and d not in KNOWN_DESIGN:
        return "C", "C6 malformed/unrecognized design_type", False
    # Step 3: Category B
    if multi:
        return "B", "B1 multi-gene endpoint", False
    if tt in B2_TARGET:
        return "B", f"B2 intended_target_type={tt}", False
    if sub in B3_SUB:
        return "B", f"B3 downstream readout ({sub})", False
    if d == "cytokine quantitation reporter":
        return "B", "B4 cytokine quantitation", False
    if "_CIS" in name.upper():
        return "B", "B5 Attagene cis response-element reporter", False
    # Step 4: Category A
    if ms == "human_gene" and not multi and tt == "protein" and d in A_DESIGN:
        return "A", f"A single human gene, protein target, {d}", False
    # Step 5: catch-all
    return "C", "Z unresolved_no_rule_matched", False


def main(a):
    ep = pd.read_csv("data/processed/assay_endpoints_all.csv", dtype=str)
    ann = pd.read_csv("data/processed/assay_annotation.csv", dtype=str)

    out = ep.copy()
    res = out.apply(classify, axis=1, result_type="expand")
    out["category"], out["category_reason"], out["qc_only"] = res[0], res[1], res[2]
    out["rule_id"] = out["category_reason"].str.split().str[0]

    d = out["design_type"].map(norm)
    cell = out["assay_format_type"].map(norm) == "cell-based"
    isA = out["category"] == "A"
    out["review_needed"] = isA & ((d == "inducible reporter") & cell | d.isin({"functional reporter", "ratiometric"}))
    out["compat_candidate_provisional"] = isA & d.isin(COMPAT_DESIGN) & out["signal_direction"].notna()

    single = ann[ann["multi_gene"].map(norm) == "false"][["aeid", "ncbi_gene_id", "intended_target_name"]]
    out = out.merge(single.drop_duplicates("aeid"), on="aeid", how="left")
    out.loc[~isA.values, ["ncbi_gene_id", "intended_target_name"]] = pd.NA
    out["tested_tier1"] = out["n_tier1_chems_tested"].fillna("0").astype(int) > 0
    out["reviewed_by"] = ""

    out.to_csv("data/processed/assay_eligibility_draft.csv", index=False)

    counts = (out.groupby(["rule_id", "category"]).agg(n_all=("aeid", "size"), n_tested_tier1=("tested_tier1", "sum"))
              .reset_index().sort_values("rule_id"))
    counts.to_csv("results/assay_category_rule_counts.csv", index=False)
    out[out["rule_id"] == "C6"][["aeid", "assay_endpoint_name", "design_type"]].to_csv(
        "results/assay_c6_malformed.csv", index=False)

    # Review sheet (tested-on-Tier-1 endpoints only)
    rv = out[out["review_needed"] & out["tested_tier1"]]
    must = rv[rv["design_type"].map(norm).isin({"functional reporter", "ratiometric"})]
    if len(rv) <= REVIEW_ALL_MAX:
        sheet, mode = rv, f"all {len(rv)}"
    else:
        rest = rv.drop(must.index)
        samp = rest.sample(n=min(REVIEW_SAMPLE_N, len(rest)), random_state=SEED)
        sheet = pd.concat([samp, must])
        mode = f"random sample {len(samp)} (seed {SEED}) + {len(must)} functional/ratiometric, of {len(rv)}"
    if a.ann:
        x = pd.read_excel(a.ann, sheet_name="annotations_combined", dtype=str)
        x["aeid"] = pd.to_numeric(x["aeid"], errors="coerce").astype("Int64").astype(str)
        sheet = sheet.merge(x[["aeid", "assay_desc", "assay_component_target_desc"]].drop_duplicates("aeid"),
                            on="aeid", how="left")
    cols = [c for c in ["aeid", "assay_endpoint_name", "assay_source", "design_type", "design_type_sub",
                        "intended_target_name", "ncbi_gene_id", "measurement_description",
                        "assay_component_target_desc", "assay_desc"] if c in sheet.columns]
    sheet = sheet[cols].assign(reviewer1_call="", reviewer1_reason="", reviewer2_call="", reviewer2_reason="",
                               final_call="", final_reason="")
    sheet.to_csv("results/assay_review_sheet.csv", index=False)

    t = out[out["tested_tier1"]]
    print(f"endpoints classified: {len(out)} | tested on Tier 1: {len(t)}")
    print("\nCategory (tested on Tier 1):"); print(t["category"].value_counts().to_string())
    print(f"  of which qc_only: {int(t['qc_only'].sum())}")
    print(f"\nCategory A tested on Tier 1: {int((t['category']=='A').sum())} endpoints, "
          f"{t.loc[t['category']=='A','ncbi_gene_id'].nunique()} genes")
    print(f"review_needed (tested): {len(rv)} -> review sheet: {mode}")
    print(f"compat_candidate_provisional (tested A): {int(t['compat_candidate_provisional'].sum())}")
    print("\nRule counts:"); print(counts.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--ann", default=None, help="annotation xlsx (adds assay descriptions to the review sheet)")
    main(p.parse_args())
