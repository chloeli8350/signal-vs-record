"""
Step 2.10 - Assay inventory and second funnel stage.

Usage (project root, .venv active):  python scripts/07a_assay_inventory.py
Inputs : data/processed/toxcast_endpoint_states_v1.csv, data/processed/chemicals_tiered_all_clean.csv
Outputs: results/assay_inventory.csv              (summary table: per chemical, gene, family, pair)
         results/assay_inventory_by_gene.csv      (one row per gene)
         results/assay_inventory_by_family.csv    (one row per family)
         results/funnel_stage2b.csv               (Tier 1 chemicals with >= 1 eligible Category A assay)
         results/pair_opportunity_distribution.csv (evaluable endpoints per chemical-gene pair; for Decision 2)
"""
import pandas as pd

d = pd.read_csv("data/processed/toxcast_endpoint_states_v1.csv", dtype=str, keep_default_na=False)
chems = pd.read_csv("data/processed/chemicals_tiered_all_clean.csv", dtype=str, keep_default_na=False)
n_t1 = int((chems["tier"] == "Tier 1").sum())

a = d[d["category"] == "A"].copy()
a["evaluable"] = a["activity_state"].isin(["active", "inactive_evaluable"])
a["is_active"] = a["activity_state"] == "active"


def describe(s):
    return dict(n=int(s.size), min=int(s.min()), median=float(s.median()), mean=round(float(s.mean()), 2),
                p90=float(s.quantile(0.9)), max=int(s.max()))


per_chem = a.groupby("dtxsid")["aeid"].nunique()
per_gene_chem = a.groupby("ncbi_gene_id")["dtxsid"].nunique()
per_fam = a.groupby("family")["aeid"].nunique()
pair = a.groupby(["dtxsid", "ncbi_gene_id"]).agg(n_endpoints=("aeid", "nunique"), n_evaluable=("evaluable", "sum"),
                                                n_active=("is_active", "sum"), n_families=("family", "nunique"))

rows = [dict(level="Category A endpoints per chemical", **describe(per_chem)),
        dict(level="Chemicals tested per gene", **describe(per_gene_chem)),
        dict(level="Category A endpoints per family", **describe(per_fam)),
        dict(level="Endpoints per chemical-gene pair", **describe(pair["n_endpoints"])),
        dict(level="Evaluable endpoints per chemical-gene pair", **describe(pair["n_evaluable"])),
        dict(level="Families per chemical-gene pair", **describe(pair["n_families"]))]
inv = pd.DataFrame(rows)
inv.to_csv("results/assay_inventory.csv", index=False)

g = a.groupby(["ncbi_gene_id", "intended_target_name"]).agg(
    n_endpoints=("aeid", "nunique"), n_chemicals=("dtxsid", "nunique"), n_families=("family", "nunique"),
    n_results=("aeid", "size"), n_active=("is_active", "sum")).reset_index().sort_values("n_chemicals", ascending=False)
g.to_csv("results/assay_inventory_by_gene.csv", index=False)
f = a.groupby("family").agg(n_endpoints=("aeid", "nunique"), n_genes=("ncbi_gene_id", "nunique"),
                            n_chemicals=("dtxsid", "nunique"), n_results=("aeid", "size"),
                            n_active=("is_active", "sum")).reset_index().sort_values("n_endpoints", ascending=False)
f.to_csv("results/assay_inventory_by_family.csv", index=False)

ev_any = pair[pair["n_evaluable"] >= 1]
fun = pd.DataFrame([
    dict(stage="2b_tier1_with_toxcast_categoryA_endpoint", n=int(a["dtxsid"].nunique()),
         note=f"of {n_t1} Tier 1 chemicals"),
    dict(stage="2b_tier1_with_evaluable_categoryA_result", n=int(a.loc[a["evaluable"], "dtxsid"].nunique()),
         note="at least one active or inactive_evaluable Category A result"),
    dict(stage="2b_chemical_gene_pairs_tested", n=len(pair), note="Category A"),
    dict(stage="2b_chemical_gene_pairs_evaluable_ge1", n=len(ev_any), note="Decision 2: enters primary analysis"),
    dict(stage="2b_chemical_gene_pairs_evaluable_ge2", n=int((pair["n_evaluable"] >= 2).sum()),
         note="Decision 2: can be called 'no activity observed under adequate opportunity'"),
    dict(stage="2b_genes_in_evaluable_pairs", n=int(ev_any.reset_index()["ncbi_gene_id"].nunique()), note=""),
    dict(stage="2b_chemicals_in_evaluable_pairs", n=int(ev_any.reset_index()["dtxsid"].nunique()), note=""),
])
fun.to_csv("results/funnel_stage2b.csv", index=False)
pair["n_evaluable"].value_counts().sort_index().rename("n_pairs").to_csv("results/pair_opportunity_distribution.csv")

print(inv.to_string(index=False))
print("\n" + fun.to_string(index=False))
print("\nEvaluable endpoints per chemical-gene pair (n pairs):")
print(pair["n_evaluable"].value_counts().sort_index().head(10).to_string())
print("\nTop 10 genes by chemicals tested:"); print(g.head(10).to_string(index=False))
