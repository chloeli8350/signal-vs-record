"""Step 17 (Amendment L, post hoc): hurdle model inputs + evidence-gap priority table.

Run from the project root:  python3 scripts/17_posthoc_extension.py
Reads  data/processed/obs_table_v1.csv
Writes results/step17_obs_work.csv (model input), results/step17_hurdle_model.csv,
       results/step17_hurdle_diagnostics.csv, results/step17_hurdle_feasibility.csv (via 17_hurdle_models.R),
       results/step17_evidence_gap_priority.csv
Post hoc: proposed after the step 13/14 results were known. Exploratory, descriptive; no confirmatory claim.
"""
import subprocess
import pandas as pd

obs = pd.read_csv("data/processed/obs_table_v1.csv", dtype={"gid": str})

# y_studied: any curated human CTD record for the chemical-gene pair (relationship-matched y, or identifier-only).
obs["y_studied"] = ((obs["y"] == 1) | (obs["identifier_only"] == 1)).astype(int)
assert ((obs["y"] == 1) & (obs["identifier_only"] == 1)).sum() == 0, "y and identifier_only should be disjoint"
# y_confirmed: among studied pairs, the Amendment H outcome y.
obs["y_confirmed"] = obs["y"].where(obs["y_studied"] == 1)

# Part 1 input: Primary+Related level, same restriction as step 14.
work = obs[(obs["scope"] == "primary_related") & (obs["N_strict"] > 0)].copy()
work.to_csv("results/step17_obs_work.csv", index=False)
print(f"Model input: {len(work)} observations, y_studied={work.y_studied.sum()}, y_confirmed={int(work.y_confirmed.sum())}")
subprocess.run(["Rscript", "scripts/17_hurdle_models.R"], check=True)

# Part 2: evidence-gap priority table (descriptive). A > 0 (strict activity) and y_studied == 0.
gap = obs[(obs["A_strict"] > 0) & (obs["y_studied"] == 0)].copy()
gap["scope_label"] = gap["scope"].map({"primary": "strict", "primary_related": "primary_related"})
gap = gap.sort_values(["scope_label", "A_strict", "N_strict", "n_pubmed_ids"], ascending=[True, False, False, True])
gap["rank_within_scope"] = gap.groupby("scope_label").cumcount() + 1
gap["top25"] = gap["rank_within_scope"] <= 25
cols = ["scope_label", "rank_within_scope", "top25", "dtxsid", "gid", "relationship", "A_strict", "N_strict",
        "n_endpoints", "n_pubmed_ids", "classes"]
gap[cols].to_csv("results/step17_evidence_gap_priority.csv", index=False)
print(gap.groupby("scope_label").size().rename("qualifying observations"))
