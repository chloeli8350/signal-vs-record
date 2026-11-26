#!/usr/bin/env python3
"""Step 12b (association-blind): observation-level table per Amendment H.

Unit = chemical x gene x relationship observation (relationship = CTD category of the endpoint's compatibility class:
'binding' or 'activity'). Built for two scopes:
  primary          endpoints in classes finally labelled Primary (strict compatibility)  -> primary analysis
  primary_related  Primary + Related classes (C18/C19 excluded)                           -> secondary / exploratory

Per observation (variants: strict = primary, lenient, unfiltered):
  evaluable endpoints = inactive_evaluable + endpoints counted active under that variant.
  Active endpoints NOT counted active under the variant are excluded from the denominator (not treated as inactive).
  Family-balanced activity A = unweighted mean over represented assay families (column `family`) of active/evaluable.
  Endpoint-weighted activity = active / evaluable overall.   N = evaluable endpoints.   F = families represented.
CTD outcome y = 1 if CTD has a curated human record for (chemical, gene) with ctd_type == relationship.
  y_simple ignores bracketed (compound) interactions. identifier_only = pair has CTD records, but none of this relationship.
Observations with no evaluable endpoint under the strict variant are kept but flagged analyzable_strict = False.

Run:  python scripts/12b_build_obs_table.py
Writes: data/processed/obs_table_v1.csv   results/obs_table_counts.csv
No activity-by-CTD cross-tabulation is produced.
"""
import math
import os
import sys

import pandas as pd

XW = "data/processed/dsstox_ctd_chem_crosswalk_v2.csv"
EX = ["data/processed/identity_exclusions_v1.csv", "data/processed/identity_exclusions_v2.csv"]
STATES = "data/processed/toxcast_endpoint_states_cytotox_v1.csv"
CLASSES = "results/compat_labels_reviewer1_filled.csv"
FINAL = os.environ.get("COMPAT_FINAL", "results/compat_agreement.csv")
IXN = os.environ.get("IXN_PATH", "data/processed/ctd_human_ixns_v1.parquet")
OUT = os.environ.get("OBS_OUT", "data/processed/obs_table_v1.csv")
OUT_COUNTS = os.environ.get("OBS_COUNTS", "results/obs_table_counts.csv")
KEY = ["assay_source", "design_type", "measurement_type", "mode", "signal_direction"]
EXCLUDED_CLASSES = {"C18", "C19"}
EXPECTED_POP = 523


def nid(x):
    x = str(x).strip()
    x = x[5:] if x.upper().startswith("MESH:") else x
    return x[:-2] if x.endswith(".0") else x


def istrue(s):
    return s.astype(str).str.strip().str.lower().isin(["true", "1", "yes"])


def summarize(g, act_col, n_col):
    """family-balanced and endpoint-weighted activity for one observation group."""
    fam = g.groupby("family").agg(H=(act_col, "sum"), N=(n_col, "sum"))
    fam = fam[fam.N > 0]
    if fam.empty:
        return pd.Series({"A": float("nan"), "A_endpoint": float("nan"), "N": 0, "F": 0, "H": 0})
    return pd.Series({"A": float((fam.H / fam.N).mean()), "A_endpoint": float(fam.H.sum() / fam.N.sum()),
                      "N": int(fam.N.sum()), "F": int(len(fam)), "H": int(fam.H.sum())})


def main():
    xw = pd.read_csv(XW, dtype=str, keep_default_na=False)
    ex = pd.concat([pd.read_csv(p, dtype=str, keep_default_na=False) for p in EX if os.path.exists(p)])
    pop = xw[(xw.decision == "accepted") & istrue(xw.in_toxcast_catA) & ~xw.dtxsid.isin(set(ex.dtxsid))].copy()
    pop["cid"] = pop.ctd_chemical_id.map(nid)
    pop["identifier_confirmed"] = pop.match_basis != "rescue_name"
    print(f"Population: {pop.dtxsid.nunique()} chemicals (expected {EXPECTED_POP})")
    if pop.dtxsid.nunique() != EXPECTED_POP or pop.cid.duplicated().any():
        sys.exit("Population check failed (size or duplicated CTD IDs). Stop.")

    fin = pd.read_csv(FINAL, dtype=str, keep_default_na=False)
    if (fin.final_decision.str.strip() == "").any():
        sys.exit("results/compat_agreement.csv has blank final_decision values.")
    cls = pd.read_csv(CLASSES, dtype=str, keep_default_na=False)[KEY + ["class_id"]]
    cmap = cls.merge(fin[["class_id", "candidate_ctd_category", "final_decision"]], on="class_id", how="left")
    cmap = cmap[~cmap.class_id.isin(EXCLUDED_CLASSES)].copy()
    cmap["rel"] = cmap.candidate_ctd_category.str.lower()
    scopes = {"primary": {"Primary"}, "primary_related": {"Primary", "Related"}}

    st = pd.read_csv(STATES, dtype=str, keep_default_na=False,
                     usecols=["dtxsid", "aeid", "category", "ncbi_gene_id", "activity_state", "family",
                              "redundancy_group", "strict_gene_specific_active",
                              "sensitivity_gene_specific_active", "unfiltered_active"] + KEY)
    st = st[(st.category == "A") & st.dtxsid.isin(set(pop.dtxsid)) & (st.ncbi_gene_id != "")].copy()
    st = st.merge(cmap[KEY + ["class_id", "rel", "final_decision"]], on=KEY, how="inner")
    st["gid"] = st.ncbi_gene_id.map(nid)
    inactive = st.activity_state == "inactive_evaluable"
    for tag, col in [("strict", "strict_gene_specific_active"), ("lenient", "sensitivity_gene_specific_active"),
                     ("unfiltered", "unfiltered_active")]:
        st[f"H_{tag}"] = istrue(st[col]).astype(int)
        st[f"N_{tag}"] = (inactive | istrue(st[col])).astype(int)
    st["flagged_active"] = ((st.activity_state == "active") & ~istrue(st.strict_gene_specific_active)).astype(int)
    st["inconclusive"] = (st.activity_state == "inconclusive").astype(int)

    cols = ["ChemicalID", "GeneID", "Interaction", "ctd_type", "PubMedIDs"]
    ixn = pd.read_csv(IXN, usecols=cols, dtype=str, keep_default_na=False) if IXN.endswith(".csv") else pd.read_parquet(IXN, columns=cols)
    ixn["cid"] = ixn.ChemicalID.map(nid)
    ixn["gid"] = ixn.GeneID.map(nid)
    ixn = ixn[ixn.cid.isin(set(pop.cid))].copy()
    ixn["compound"] = ixn.Interaction.str.contains(r"\[", regex=True)
    ixn["ctd_type"] = ixn.ctd_type.str.lower()
    ixn = ixn.merge(pop[["cid", "dtxsid"]], on="cid")
    pm = ixn[["dtxsid", "PubMedIDs"]].assign(p=ixn.PubMedIDs.str.split("|")).explode("p")
    pm = pm[pm.p.fillna("") != ""].drop_duplicates(["dtxsid", "p"])
    chem = pd.DataFrame({"dtxsid": pop.dtxsid.unique()})
    chem = chem.merge(ixn.groupby("dtxsid").gid.nunique().rename("n_human_genes"), on="dtxsid", how="left") \
               .merge(pm.groupby("dtxsid").p.nunique().rename("n_pubmed_ids"), on="dtxsid", how="left").fillna(0)
    chem["log_pubmed"] = (1 + chem.n_pubmed_ids).map(math.log)
    chem = chem.merge(pop[["dtxsid", "identifier_confirmed", "match_basis"]], on="dtxsid", how="left")
    g = ixn.groupby(["dtxsid", "gid", "ctd_type"]).agg(has_simple=("compound", lambda s: bool((~s).any()))).reset_index()
    ctd = {}
    for r in g.itertuples(index=False):
        ctd.setdefault((r.dtxsid, r.gid), {})[r.ctd_type] = r.has_simple

    frames = []
    for scope, tiers in scopes.items():
        s = st[st.final_decision.isin(tiers)]
        grp = s.groupby(["dtxsid", "gid", "rel"])
        rows = []
        for name, gg in grp:
            d = {"dtxsid": name[0], "gid": name[1], "relationship": name[2],
                 "n_endpoints": gg.aeid.nunique(), "n_inconclusive": int(gg.inconclusive.sum()),
                 "n_flagged_active": int(gg.flagged_active.sum()),
                 "n_redundancy_groups": gg.redundancy_group.nunique(),
                 "n_classes": gg.class_id.nunique(), "classes": "|".join(sorted(gg.class_id.unique()))}
            for tag in ["strict", "lenient", "unfiltered"]:
                sm = summarize(gg, f"H_{tag}", f"N_{tag}")
                for k, v in sm.items():
                    d[f"{k}_{tag}"] = v
            rows.append(d)
        o = pd.DataFrame(rows)
        o.insert(0, "scope", scope)
        frames.append(o)
    obs = pd.concat(frames, ignore_index=True)
    key = list(zip(obs.dtxsid, obs.gid))
    obs["y"] = [int(r in ctd.get(k, {})) for k, r in zip(key, obs.relationship)]
    obs["y_simple"] = [int(bool(ctd.get(k, {}).get(r, False))) for k, r in zip(key, obs.relationship)]
    obs["identifier_only"] = [int((k in ctd) and (r not in ctd[k])) for k, r in zip(key, obs.relationship)]
    obs["pair_id"] = obs.dtxsid + "|" + obs.gid
    obs["analyzable_strict"] = obs.N_strict > 0
    obs = obs.merge(chem, on="dtxsid", how="left")
    # chemical mean activity and within-chemical deviation, over analyzable observations in the scope
    a = obs[obs.analyzable_strict].groupby(["scope", "dtxsid"]).A_strict.mean().rename("A_chem_mean").reset_index()
    obs = obs.merge(a, on=["scope", "dtxsid"], how="left")
    obs["A_within"] = obs.A_strict - obs.A_chem_mean
    obs.to_csv(OUT, index=False)

    cnt = []
    for scope, o in obs.groupby("scope"):
        an = o[o.analyzable_strict]
        cnt.append(dict(scope=scope, observations=len(o), analyzable=len(an), chemicals=an.dtxsid.nunique(),
                        genes=an.gid.nunique(), pairs=an.pair_id.nunique(),
                        pairs_multi_relationship=int((an.groupby("pair_id").size() > 1).sum()),
                        y1=int(an.y.sum()), y0=int((an.y == 0).sum()), identifier_only=int(an.identifier_only.sum()),
                        informative_chemicals=int((an.groupby("dtxsid").y.agg(["min", "max"]).pipe(lambda t: (t["min"] == 0) & (t["max"] == 1))).sum()),
                        informative_genes=int((an.groupby("gid").y.agg(["min", "max"]).pipe(lambda t: (t["min"] == 0) & (t["max"] == 1))).sum()),
                        genes_in_multiple_chemicals=int((an.groupby("gid").dtxsid.nunique() > 1).sum())))
    out = pd.DataFrame(cnt)
    out.to_csv(OUT_COUNTS, index=False)
    print(out.T.to_string(header=False))
    print(f"Wrote {OUT} and {OUT_COUNTS}. No activity-by-CTD cross-tabulation was produced.")


if __name__ == "__main__":
    main()
