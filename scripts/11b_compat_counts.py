#!/usr/bin/env python3
"""Step 5 (association-blind): how many chemical-gene pairs in the analysis population have CTD records,
by CTD type and by simple vs compound interaction. Uses NO ToxCast activity values."""
import os
import pandas as pd

XW1 = "data/processed/dsstox_ctd_chem_crosswalk.csv"
XW2 = "data/processed/dsstox_ctd_chem_crosswalk_v2.csv"
EX = "data/processed/identity_exclusions_v1.csv"
STATES = "data/processed/toxcast_endpoint_states_v1.csv"
IXN = "data/processed/ctd_human_ixns_v1.parquet"
OUT = "results/compat_overlap_counts.csv"
TYPES = ["binding", "activity", "expression"]


def nid(x):
    x = str(x).strip()
    x = x[5:] if x.startswith("MESH:") else x
    return x[:-2] if x.endswith(".0") else x


xw = pd.read_csv(XW2 if os.path.exists(XW2) else XW1, dtype=str, keep_default_na=False)
print("Crosswalk used:", XW2 if os.path.exists(XW2) else XW1)
ex = pd.read_csv(EX, dtype=str, keep_default_na=False)
st = pd.read_csv(STATES, dtype=str, keep_default_na=False, usecols=["category", "ncbi_gene_id"])
genes = {nid(g) for g in st[(st.category == "A") & (st.ncbi_gene_id != "")].ncbi_gene_id}
pop = xw[(xw.decision == "accepted") & xw.in_toxcast_catA.str.lower().isin(["true", "1"]) & ~xw.dtxsid.isin(ex.dtxsid)].copy()
pop["cid"] = pop.ctd_chemical_id.map(nid)
print(f"Population: {pop.dtxsid.nunique()} chemicals; Category A genes: {len(genes)}")

ixn = pd.read_parquet(IXN, columns=["ChemicalID", "GeneID", "Interaction", "ctd_type"])
ixn["cid"] = ixn.ChemicalID.map(nid)
ixn["gid"] = ixn.GeneID.map(nid)
ixn = ixn[ixn.cid.isin(set(pop.cid)) & ixn.gid.isin(genes)].merge(pop[["cid", "dtxsid"]], on="cid")
ixn["compound"] = ixn.Interaction.str.contains(r"\[", regex=True)
print(f"CTD rows for these chemicals and genes: {len(ixn):,}; chemical-gene pairs with any CTD record: "
      f"{ixn.drop_duplicates(['dtxsid', 'gid']).shape[0]:,}")

rows = []
for t in TYPES:
    s = ixn[ixn.ctd_type == t]
    any_p = s.drop_duplicates(["dtxsid", "gid"])
    sim_p = s[~s.compound].drop_duplicates(["dtxsid", "gid"])
    rows.append(dict(ctd_type=t, pairs_any_record=len(any_p), pairs_with_simple_record=len(sim_p),
                     pairs_compound_only=len(any_p) - len(sim_p),
                     chemicals_any=any_p.dtxsid.nunique(), chemicals_simple=sim_p.dtxsid.nunique(),
                     genes_any=any_p.gid.nunique(), genes_simple=sim_p.gid.nunique()))
res = pd.DataFrame(rows)
res.to_csv(OUT, index=False)
print(res.to_string(index=False))
