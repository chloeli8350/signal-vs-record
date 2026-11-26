#!/usr/bin/env python3
"""Step 12c (association-blind feasibility assessment, methodology 7.3 / 7.6 / 11).

Reads data/processed/obs_table_v1.csv. Reports structure, outcome variation, activity variation WITHIN chemicals and the
assay-opportunity diagnostics. It deliberately never relates activity (A) to the CTD outcome (y): no cross-tab of A by y,
no correlation of A with y, no model. Opportunity (N, F) vs y is reported because 7.3 requires it.

Run: python scripts/12c_feasibility.py       Writes results/feasibility_v1.csv
"""
import os

import numpy as np
import pandas as pd

OBS = os.environ.get("OBS_IN", "data/processed/obs_table_v1.csv")
OUT = os.environ.get("FEAS_OUT", "results/feasibility_v1.csv")


def informative(df, by):
    t = df.groupby(by).y.agg(["min", "max"])
    return int(((t["min"] == 0) & (t["max"] == 1)).sum())


def main():
    o = pd.read_csv(OBS)
    o = o[o.analyzable_strict]
    rows = []
    for scope, d in o.groupby("scope"):
        r = {"scope": scope, "observations": len(d), "chemicals": d.dtxsid.nunique(), "genes": d.gid.nunique(),
             "pairs": d.pair_id.nunique(), "pairs_multi_relationship": int((d.groupby("pair_id").size() > 1).sum()),
             "y1": int(d.y.sum()), "y0": int((d.y == 0).sum()), "prevalence_y": round(d.y.mean(), 4),
             "chemicals_with_any_y1": int(d.groupby("dtxsid").y.max().sum()),
             "genes_with_any_y1": int(d.groupby("gid").y.max().sum()),
             "informative_chemicals": informative(d, "dtxsid"), "informative_genes": informative(d, "gid"),
             "informative_pairs": informative(d, "pair_id"),
             "genes_in_multiple_chemicals": int((d.groupby("gid").dtxsid.nunique() > 1).sum()),
             "identifier_only": int(d.identifier_only.sum())}
        for rel, dd in d.groupby("relationship"):
            r[f"obs_{rel}"] = len(dd)
            r[f"y1_{rel}"] = int(dd.y.sum())
        # activity variation within chemicals (marginal, not related to y)
        r["share_A_zero"] = round(float((d.A_strict == 0).mean()), 4)
        r["share_A_positive"] = round(float((d.A_strict > 0).mean()), 4)
        r["chemicals_with_within_A_variation"] = int((d.groupby("dtxsid").A_strict.nunique() > 1).sum())
        # assay-opportunity diagnostics
        r["spearman_A_N"] = round(float(d.A_strict.rank().corr(d.N_strict.rank())), 4)
        r["spearman_A_F"] = round(float(d.A_strict.rank().corr(d.F_strict.rank())), 4)
        r["spearman_N_F"] = round(float(d.N_strict.rank().corr(d.F_strict.rank())), 4)
        r["N_median_y1"] = float(d[d.y == 1].N_strict.median()) if r["y1"] else np.nan
        r["N_median_y0"] = float(d[d.y == 0].N_strict.median())
        r["F_median_y1"] = float(d[d.y == 1].F_strict.median()) if r["y1"] else np.nan
        r["F_median_y0"] = float(d[d.y == 0].F_strict.median())
        rows.append(r)
    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False)
    print(out.T.to_string(header=False))
    print(f"Wrote {OUT}. Activity was not related to the CTD outcome in this script.")


if __name__ == "__main__":
    main()
