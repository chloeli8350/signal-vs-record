"""
Steps 2.5 (final) + 2.6 + 2.7 - Apply reviewed final calls, assign assay families, write the frozen table.

Usage (from project root, .venv active):
    python scripts/05b_finalize_eligibility.py --review results/assay_review_final.csv --reviewed-by "Student initials; AI reviewer (Claude)"

Inputs
    data/processed/assay_eligibility_draft.csv   (Step 2.5 rules output)
    data/processed/assay_annotation.csv          (Step 2.4; target species)
    results/assay_review_final.csv               (aeid, reviewer1_call, reviewer2_call, final_call, final_reason)
Outputs
    data/processed/assay_eligibility_v1.csv      frozen eligibility table (Step 2.7)
    results/assay_family_counts.csv              endpoints per family (Category A and B)
    results/assay_review_agreement.csv           agreement summary for the paper

Rules
  - Review may only move an endpoint DOWN (A -> B -> C, or to excluded). An upward move stops the script.
  - Family = assay_source | design_type (docs/assay_families.md), from annotation columns only.
  - review_needed endpoints not in the review sample keep their rule-based category, marked review_status = not_sampled.
"""
import argparse
import pandas as pd

RANK = {"A": 3, "B": 2, "C": 1, "excluded": 0}


def kappa(a, b):
    labels = sorted(set(a) | set(b))
    n = len(a)
    po = (a == b).mean()
    pe = sum((a == l).mean() * (b == l).mean() for l in labels)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def main(x):
    d = pd.read_csv("data/processed/assay_eligibility_draft.csv", dtype=str, keep_default_na=False)
    ann = pd.read_csv("data/processed/assay_annotation.csv", dtype=str, keep_default_na=False)
    rv = pd.read_csv(x.review, dtype=str, keep_default_na=False)
    for c in ["reviewer1_call", "reviewer2_call", "final_call"]:
        rv[c] = rv[c].str.strip()
    rv["final_call"] = rv["final_call"].replace({"EXCLUDED": "excluded", "Excluded": "excluded"})

    bad = rv[~rv["final_call"].isin(RANK)]
    if len(bad):
        raise SystemExit(f"final_call missing/invalid for aeid: {bad['aeid'].tolist()}")

    # --- agreement (before discussion) ---
    both = rv[(rv["reviewer1_call"] != "") & (rv["reviewer2_call"] != "")]
    agree = (both["reviewer1_call"] == both["reviewer2_call"])
    k = kappa(both["reviewer1_call"], both["reviewer2_call"])
    down = (rv["final_call"] != "A").sum()
    pd.DataFrame([dict(n_reviewed=len(both), n_agree=int(agree.sum()), pct_agree=round(100 * agree.mean(), 1),
                       cohen_kappa=round(k, 3), n_final_moved_down_from_A=int(down),
                       pct_moved_down=round(100 * down / len(rv), 1))]).to_csv(
        "results/assay_review_agreement.csv", index=False)

    # --- apply final calls (down only) ---
    d = d.merge(rv[["aeid", "final_call", "final_reason"]], on="aeid", how="left")
    reviewed = d["final_call"].fillna("") != ""
    up = reviewed & (d["final_call"].map(RANK) > d["category"].map(RANK))
    if up.any():
        raise SystemExit(f"Review cannot move endpoints UP: {d.loc[up, 'aeid'].tolist()}")
    d.loc[reviewed, "category_reason"] = "REVIEW: " + d.loc[reviewed, "final_reason"] + \
        " (rule: " + d.loc[reviewed, "category_reason"] + ")"
    d.loc[reviewed, "category"] = d.loc[reviewed, "final_call"]
    d["review_status"] = "not_required"
    d.loc[d["review_needed"] == "True", "review_status"] = "not_sampled"
    d.loc[reviewed, "review_status"] = "reviewed"
    # Amendment (option 2): unsampled flagged Category A endpoints -> Category B (conservative)
    if x.unsampled_to_b:
        mv = (d["review_status"] == "not_sampled") & (d["category"] == "A")
        d.loc[mv, "category_reason"] = "AMENDMENT: flagged for review, not sampled; 68% of sampled flagged " \
            "endpoints failed Category A, so reassigned to B as unverified cell-based reporter (rule: " + \
            d.loc[mv, "category_reason"] + ")"
        d.loc[mv, "category"] = "B"
        d.loc[mv, "review_status"] = "not_sampled_moved_to_B"
        print(f"Amendment: {int(mv.sum())} unsampled flagged Category A endpoints reassigned to B")
    d["reviewed_by"] = ""
    d.loc[reviewed, "reviewed_by"] = x.reviewed_by
    d = d.drop(columns=["final_call", "final_reason"])

    # endpoints no longer A lose their gene-specific fields
    notA = d["category"] != "A"
    d.loc[notA, "compat_candidate_provisional"] = "False"

    # --- families (Step 2.6) ---
    inAB = d["category"].isin(["A", "B"])
    d["family"] = ""
    d.loc[inAB, "family"] = d.loc[inAB, "assay_source"].str.strip() + " | " + d.loc[inAB, "design_type"].str.strip()

    # --- species (human gene rows from Step 2.4) ---
    sp = ann.drop_duplicates("aeid")[["aeid", "target_species"]]
    d = d.merge(sp, on="aeid", how="left")
    d.loc[d["category"] != "A", ["ncbi_gene_id", "intended_target_name"]] = ""

    keep = ["aeid", "assay_endpoint_name", "assay_source", "design_type", "design_type_sub", "category",
            "category_reason", "rule_id", "qc_only", "review_needed", "review_status", "reviewed_by", "family",
            "ncbi_gene_id", "intended_target_name", "target_species", "compat_candidate_provisional",
            "signal_direction", "tested_tier1", "n_tier1_chems_tested"]
    d = d[[c for c in keep if c in d.columns]]
    d.to_csv("data/processed/assay_eligibility_v1.csv", index=False)

    fam = (d[inAB.values].groupby(["family", "category"]).size().unstack(fill_value=0).reset_index())
    fam.to_csv("results/assay_family_counts.csv", index=False)

    t = d[d["tested_tier1"] == "True"]
    print(f"Review: {len(both)} endpoints, agreement {agree.sum()}/{len(both)} ({100*agree.mean():.1f}%), "
          f"Cohen's kappa {k:.2f}; moved down from A: {down}")
    print("\nFinal categories (tested on Tier 1):"); print(t["category"].value_counts().to_string())
    a = t[t["category"] == "A"]
    print(f"\nCategory A: {len(a)} endpoints, {a['ncbi_gene_id'].nunique()} genes, {a['family'].nunique()} families")
    print(f"review_status of Category A: {a['review_status'].value_counts().to_dict()}")
    print("\nCategory A endpoints per family:")
    print(a["family"].value_counts().to_string())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--review", default="results/assay_review_final.csv")
    p.add_argument("--reviewed-by", default="")
    p.add_argument("--unsampled-to-b", action="store_true",
                   help="reassign flagged-but-unsampled Category A endpoints to Category B")
    main(p.parse_args())
