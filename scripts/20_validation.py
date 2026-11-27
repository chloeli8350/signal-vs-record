"""Methodology section 9: computational (9.1), biological annotation (9.2), ER/AR case study (9.3), statistical (9.4) validation.
Run from project root: python3 scripts/20_validation.py
Outputs: results/step20_computational_checks.csv, step20_annotation_agreement.csv, step20_er_ar_case_study.csv,
         step20_influence.csv.  Only committed processed data are used (raw ToxCast/CTD files are not in the repository)."""
import numpy as np, pandas as pd
from sklearn.metrics import cohen_kappa_score

o = pd.read_csv("data/processed/obs_table_v1.csv", dtype={"gid": str})
pt = pd.read_csv("data/processed/pair_table_v1.csv", dtype={"gid": str})
x = pd.read_csv("data/processed/dsstox_ctd_chem_crosswalk_v2.csv", dtype=str)
t = pd.read_csv("data/processed/chemicals_tiered_all_clean.csv", dtype=str)
g2 = pd.read_csv("results/step13_2x2.csv")

# ---- 9.1 computational checks -------------------------------------------------
chk = []
def check(name, ok, detail=""): chk.append({"check": name, "passed": bool(ok), "detail": detail})
pr = o[o.scope == "primary_related"]
check("population is 523 chemicals", o.dtxsid.nunique() == 523, o.dtxsid.nunique())
check("no duplicated observation (scope, chemical, gene, relationship)", not o.duplicated(["scope", "dtxsid", "gid", "relationship"]).any())
check("activity proportions within [0,1]", o.A_strict.dropna().between(0, 1).all())
check("y and identifier_only never both 1", ((o.y == 1) & (o.identifier_only == 1)).sum() == 0)
check("A_within + A_chem_mean reproduces A_strict", ((o.A_within + o.A_chem_mean) - o.A_strict).abs().dropna().max() < 1e-6)
check("strict observations are a subset of Primary+Related (same chemical-gene-relationship)",
      set(map(tuple, o[o.scope == "primary"][["dtxsid", "gid", "relationship"]].values)) <=
      set(map(tuple, pr[["dtxsid", "gid", "relationship"]].values)))
check("every analysed chemical has an accepted CTD link", set(o.dtxsid) <= set(x[x.decision == "accepted"].dtxsid))
check("every analysed chemical is Tier 1", set(o.dtxsid) <= set(t[t.tier == "Tier 1"].dtxsid))
check("no CTD match_basis missing", o.match_basis.notna().all())
# independent reproduction of the frozen 2x2 table from the observation table
for scope, sc in [("primary", "primary"), ("primary_related", "primary_related")]:
    d = o[(o.scope == sc) & o.A_strict.notna()]; a = d.A_strict > 0; y = d.y == 1
    ref = g2[(g2.scope == scope) & (g2.activity_variant == "strict") & (g2.outcome == "y") & (g2.subset == "all")].iloc[0]
    got = (int((y & a).sum()), int((~y & a).sum()), int((y & ~a).sum()), int((~y & ~a).sum()))
    exp = (int(ref.active_y1), int(ref.active_y0), int(ref.notactive_y1), int(ref.notactive_y0))
    check(f"step 13 2x2 reproduced independently ({scope})", got == exp, f"got {got}, frozen {exp}")
pd.DataFrame(chk).to_csv("results/step20_computational_checks.csv", index=False)

# ---- 9.2 biological annotation validation: reviewer agreement ---------------------
ag = []
ca = pd.read_csv("results/compat_agreement.csv", dtype=str)
r1, r2 = ca.reviewer1_decision.str.strip(), ca.reviewer2_decision.str.strip()
ag.append({"review": "assay-class compatibility (reviewer 1 vs 2)", "n": len(ca), "raw_agreement": round((r1 == r2).mean(), 3),
           "kappa": round(cohen_kappa_score(r1, r2), 3)})
aa = pd.read_csv("results/assay_review_agreement.csv").iloc[0]
ag.append({"review": "assay category review (Category A vs not)", "n": int(aa.n_reviewed), "raw_agreement": aa.pct_agree / 100, "kappa": aa.cohen_kappa})
ia = pd.read_csv("results/identity_audit_v2_final.csv", dtype=str)
l1, l2 = ia.label_reviewer1_first_pass.str.strip(), ia.label_reviewer2_first_pass.str.strip()
ag.append({"review": "identity audit first pass (reviewer 1 vs 2)", "n": len(ia), "raw_agreement": round((l1 == l2).mean(), 3),
           "kappa": round(cohen_kappa_score(l1, l2), 3) if l1.nunique() > 1 or l2.nunique() > 1 else np.nan})
ag.append({"review": "identity audit final labels equal to 'ok'", "n": len(ia), "raw_agreement": round((ia.final_label == "ok").mean(), 3), "kappa": np.nan})
pd.DataFrame(ag).to_csv("results/step20_annotation_agreement.csv", index=False)

# ---- 9.3 ER/AR case study (descriptive; not independent validation of the CTD association) ----
rows = []
for gene, gid in [("ESR1", "2099"), ("AR", "367")]:
    d = o[(o.scope == "primary_related") & (o.gid == gid)]
    rows.append({"gene": gene, "gid": gid, "observations": len(d), "chemicals": d.dtxsid.nunique(),
                 "active_observations": int((d.A_strict > 0).sum()), "ctd_positive_y": int(d.y.sum()),
                 "ctd_any_record": int(((d.y == 1) | (d.identifier_only == 1)).sum()),
                 "active_with_ctd_record": int(((d.A_strict > 0) & (d.y == 1)).sum()),
                 "active_without_any_ctd_record": int(((d.A_strict > 0) & (d.y == 0) & (d.identifier_only == 0)).sum())})
refs = ["BISPHENOL", "ESTRADIOL", "ESTRONE", "GENISTEIN", "DAIDZEIN", "ZEARALENONE", "FLUTAMIDE", "VINCLOZOLIN", "LINURON", "TESTOSTERONE"]
inpop = t[t.dtxsid.isin(set(o.dtxsid))]
found = inpop[inpop.canonical_name.str.contains("|".join(refs), na=False)].canonical_name.tolist()
er = pd.DataFrame(rows); er["standard_reference_chemicals_in_population"] = "; ".join(found) if found else "none found"
er.to_csv("results/step20_er_ar_case_study.csv", index=False); print(er.to_string(index=False))

# ---- 9.4 statistical validation: influence and weighting ------------------------
def rd(d, col="A_strict"):
    a = d[col] > 0; y = d.y == 1
    return y[a].mean() - y[~a].mean() if a.sum() and (~a).sum() else np.nan
d = pr[pr.A_strict.notna()]
full = rd(d); infl = []
for c, gdf in d.groupby("dtxsid"):
    infl.append({"dtxsid": c, "rd_without": rd(d[d.dtxsid != c]), "n_obs": len(gdf), "ctd_positive": int(gdf.y.sum())})
inf = pd.DataFrame(infl); inf["delta"] = inf.rd_without - full
inf = inf.reindex(inf.delta.abs().sort_values(ascending=False).index)
def mean_gap(col):  # continuous check: mean activity among CTD-positive minus CTD-negative observations
    v = d[col].fillna(0); return v[d.y == 1].mean() - v[d.y == 0].mean()
summary = pd.DataFrame([
    {"dtxsid": "FULL (binary active, family-balanced A>0)", "rd_without": full, "n_obs": len(d), "ctd_positive": int(d.y.sum()), "delta": 0.0},
    {"dtxsid": "mean A gap y=1 minus y=0, family-balanced A", "rd_without": mean_gap("A_strict"), "n_obs": len(d), "ctd_positive": int(d.y.sum()), "delta": np.nan},
    {"dtxsid": "mean A gap y=1 minus y=0, endpoint-level A", "rd_without": mean_gap("A_endpoint_strict"), "n_obs": len(d), "ctd_positive": int(d.y.sum()), "delta": np.nan}])
pd.concat([summary, inf.head(15)]).to_csv("results/step20_influence.csv", index=False)
print(f"\nRD full {full:.4f}; range leaving one chemical out {inf.rd_without.min():.4f} to {inf.rd_without.max():.4f}; "
      f"mean-A gap family-balanced {summary.rd_without[1]:.4f}, endpoint-level {summary.rd_without[2]:.4f}")
print(pd.DataFrame(chk).to_string(index=False)); print(pd.DataFrame(ag).to_string(index=False))
