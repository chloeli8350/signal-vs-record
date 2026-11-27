"""Methodology 8.4: chemical identity sensitivity.
Primary population is Tier 1. Tier 2 may be added only if evidence is sufficient and rules documented; Tier 3 never.
Run from project root: python3 scripts/18_identity_sensitivity.py
Output: results/step18_identity_sensitivity.csv
Post hoc status: written after step 13/14 results were known; it applies no new selection rule to the primary result."""
import numpy as np, pandas as pd

o = pd.read_csv("data/processed/obs_table_v1.csv", dtype={"gid": str})
t = pd.read_csv("data/processed/chemicals_tiered_all_clean.csv", dtype=str)
x = pd.read_csv("data/processed/dsstox_ctd_chem_crosswalk_v2.csv", dtype=str)
st = pd.read_csv("data/processed/toxcast_endpoint_states_cytotox_v1.csv", dtype=str, usecols=["dtxsid"])
tier = dict(zip(t.dtxsid, t.tier))

def rd(d, rng, B=2000):
    d = d[d.A_strict.notna()]
    a = d.A_strict.fillna(0) > 0; y = d.y == 1
    est = y[a].mean() - y[~a].mean() if a.sum() and (~a).sum() else np.nan
    g = {c: v for c, v in d.groupby("dtxsid")}; ch = list(g)
    bs = []
    for _ in range(B):
        s = pd.concat([g[c] for c in rng.choice(ch, len(ch))])
        sa = s.A_strict > 0; sy = s.y == 1
        if sa.sum() and (~sa).sum(): bs.append(sy[sa].mean() - sy[~sa].mean())
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return dict(n=len(d), chemicals=len(ch), active=int(a.sum()), y1_active=int((y & a).sum()), y1_notactive=int((y & ~a).sum()),
                risk_diff=round(est, 4), ci_lo=round(lo, 4), ci_hi=round(hi, 4))

rng = np.random.default_rng(20261127)
rows = []
for scope in ["primary", "primary_related"]:
    d = o[o.scope == scope]
    rows.append({"analysis": "Tier 1 (primary population)", "scope": scope, **rd(d, rng)})
    flagged = set(t[t.fda_status_flag.notna() & (t.tier == "Tier 1")].dtxsid)
    rows.append({"analysis": "Tier 1 excluding FDA-flagged (PROHIBITED/NLFG/DELISTED)", "scope": scope, **rd(d[~d.dtxsid.isin(flagged)], rng)})
    rows.append({"analysis": "Tier 1, identifier-confirmed CTD links only", "scope": scope, **rd(d[d.identifier_confirmed.astype(str) == "True"], rng)})
out = pd.DataFrame(rows)

# Tier 2 feasibility: how far do Tier 2 chemicals get through the existing pipeline?
t2 = set(t[t.tier == "Tier 2"].dtxsid)
x2 = x[x.dtxsid.isin(t2)]
feas = pd.DataFrame([{
    "analysis": "Tier 2 feasibility (not an effect estimate)", "scope": "n/a",
    "n": len(t2), "chemicals": len(t2),
    "active": int(x2.decision.eq("accepted").sum()),
    "y1_active": int(st.dtxsid.isin(t2).sum()),
    "y1_notactive": np.nan, "risk_diff": np.nan, "ci_lo": np.nan, "ci_hi": np.nan}])
out = pd.concat([out, feas], ignore_index=True)
out.to_csv("results/step18_identity_sensitivity.csv", index=False)
print(out.to_string(index=False))
print(f"\nTier 2: {len(t2)} chemicals; {int(x2.decision.eq('accepted').sum())} with an accepted CTD link; "
      f"{int(st.dtxsid.isin(t2).sum())} ToxCast endpoint-state rows. Columns reuse: 'active' = accepted CTD links, 'y1_active' = ToxCast rows.")
print("Tier 2 ToxCast results were never built (endpoint states cover Tier 1 only); a Tier 2 effect estimate needs 03/06/07 rerun on raw data.")
