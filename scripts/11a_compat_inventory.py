#!/usr/bin/env python3
"""Step 5 inventory (association-blind): Category A assay classes and CTD interaction-type vocabulary."""
import pandas as pd

STATES = "data/processed/toxcast_endpoint_states_v1.csv"
IXN = "data/processed/ctd_human_ixns_v1.parquet"
OUT1 = "results/compat_assay_class_inventory.csv"
OUT2 = "results/compat_ctd_vocab_counts.csv"

st = pd.read_csv(STATES, dtype=str, keep_default_na=False,
                 usecols=["aeid", "category", "ncbi_gene_id", "assay_source", "design_type",
                          "measurement_type", "mode", "signal_direction"])
a = st[(st.category == "A")].drop_duplicates("aeid")
cls = (a.groupby(["assay_source", "design_type", "measurement_type", "mode", "signal_direction"])
         .agg(n_endpoints=("aeid", "nunique"), n_genes=("ncbi_gene_id", "nunique"))
         .reset_index().sort_values("n_endpoints", ascending=False))
cls.to_csv(OUT1, index=False)
print(f"Category A endpoints: {a.aeid.nunique()}; genes: {a.ncbi_gene_id.nunique()}; classes: {len(cls)}")
print(cls.to_string(index=False))

ixn = pd.read_parquet(IXN, columns=["ChemicalID", "GeneID", "Interaction", "ctd_action", "ctd_type"])
ixn["compound"] = ixn.Interaction.str.contains(r"\[", regex=True)
print(f"\nCTD human interaction rows: {len(ixn):,}; with bracketed (compound) interactions: {ixn.compound.mean():.1%}")
v = (ixn.groupby(["ctd_type", "compound"]).size().unstack(fill_value=0)
       .rename(columns={False: "simple", True: "compound"}))
v["total"] = v.sum(axis=1)
v = v.sort_values("total", ascending=False)
v.to_csv(OUT2)
print(v.to_string())
