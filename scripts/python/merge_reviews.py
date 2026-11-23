"""
Merge two independent assay reviews into results/assay_review_final.csv (input to 05b_finalize_eligibility.py).

Usage (project root, .venv active):
    python scripts/python/merge_reviews.py \
        --r1 results/assay_review_reviewer2_AI.csv          --r1-name "Claude (Anthropic)" \
        --r2 results/assay_review_reviewer2_filled.csv      --r2-name "NAME OF OTHER TOOL"

Each input must have aeid + reviewer2_call/reviewer2_reason (the column the reviewer filled).
Output columns used downstream: aeid, reviewer1_call, reviewer2_call, final_call, final_reason.
Agreements are pre-filled as final; disagreements are left blank for the student to adjudicate.
"""
import argparse
import pandas as pd


def calls(path):
    d = pd.read_csv(path, dtype=str, keep_default_na=False)
    col = "reviewer2_call" if (d.get("reviewer2_call", pd.Series([""])) != "").any() else "reviewer1_call"
    rcol = col.replace("_call", "_reason")
    out = d[["aeid", col, rcol]].rename(columns={col: "call", rcol: "reason"})
    out["call"] = out["call"].str.strip().str.upper()
    bad = out[~out["call"].isin(["A", "B", "C"])]
    if len(bad):
        raise SystemExit(f"{path}: missing/invalid calls for aeid {bad['aeid'].tolist()}")
    return d, out


def main(a):
    base, c1 = calls(a.r1)
    _, c2 = calls(a.r2)
    if set(c1["aeid"]) != set(c2["aeid"]):
        raise SystemExit("The two files do not cover the same assays")

    keep = [c for c in ["aeid", "assay_endpoint_name", "assay_source", "design_type", "design_type_sub",
                        "intended_target_name", "ncbi_gene_id", "measurement_description",
                        "assay_component_target_desc", "assay_desc"] if c in base.columns]
    m = base[keep].merge(c1.rename(columns={"call": "reviewer1_call", "reason": "reviewer1_reason"}), on="aeid") \
                  .merge(c2.rename(columns={"call": "reviewer2_call", "reason": "reviewer2_reason"}), on="aeid")
    m.insert(m.columns.get_loc("reviewer1_call"), "reviewer1_name", a.r1_name)
    m.insert(m.columns.get_loc("reviewer2_call"), "reviewer2_name", a.r2_name)
    m["agree"] = m["reviewer1_call"] == m["reviewer2_call"]
    m["final_call"] = m["reviewer1_call"].where(m["agree"], "")
    m["final_reason"] = m["agree"].map({True: "Both reviewers agreed", False: ""})
    m["adjudicated_by"] = ""
    m = m.sort_values(["agree", "assay_source", "assay_endpoint_name"]).reset_index(drop=True)  # disagreements first
    m.to_csv(a.out, index=False)

    po = m["agree"].mean()
    pe = sum((m["reviewer1_call"] == l).mean() * (m["reviewer2_call"] == l).mean() for l in "ABC")
    print(f"assays: {len(m)} | agree: {int(m['agree'].sum())} ({100*po:.1f}%) | Cohen's kappa: {(po-pe)/(1-pe):.2f}")
    print(pd.crosstab(m["reviewer1_call"], m["reviewer2_call"], rownames=[a.r1_name], colnames=[a.r2_name]))
    print(f"\nTo adjudicate (final_call blank): {int((~m['agree']).sum())} rows, listed first in {a.out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--r1", required=True); p.add_argument("--r1-name", required=True)
    p.add_argument("--r2", required=True); p.add_argument("--r2-name", required=True)
    p.add_argument("--out", default="results/assay_review_final.csv")
    main(p.parse_args())
