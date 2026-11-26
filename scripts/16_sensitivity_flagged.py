"""Post hoc sensitivity analysis: exclude Tier 1 chemicals with an FDA status flag.
Added 2026-11-26, after step 13/14 results were generated (see decision log)."""
import numpy as np, pandas as pd, sys

o = pd.read_csv("data/processed/obs_table_v1.csv")
o = o[o.A_strict.notna()]
t = pd.read_csv("data/processed/chemicals_tiered_all_clean.csv")
flagged = set(t[t.fda_status_flag.notna() & t.tier.astype(str).str.contains("1")].dtxsid)

need = {"dtxsid", "A_strict", "y"}
if not need <= set(o.columns) or "scope" not in o.columns:
    print("Unexpected columns:", list(o.columns)); sys.exit(1)

def stats(d, rng, B=2000):
    a = d.A_strict.fillna(0) > 0
    y = d.y == 1
    def rd(m):
        return y[m & a].mean() - y[m & ~a].mean()
    pa = y[a].mean() if a.sum() else np.nan
    pn = y[~a].mean() if (~a).sum() else np.nan
    chems = d.dtxsid.unique()
    groups = {c: d[d.dtxsid == c] for c in chems}
    boots = []
    for _ in range(B):
        samp = pd.concat([groups[c] for c in rng.choice(chems, len(chems))])
        sa = samp.A_strict.fillna(0) > 0; sy = samp.y == 1
        if sa.sum() and (~sa).sum():
            boots.append(sy[sa].mean() - sy[~sa].mean())
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return dict(n=len(d), chemicals=len(chems), active=int(a.sum()), y1_active=int((y & a).sum()),
                notactive=int((~a).sum()), y1_notactive=int((y & ~a).sum()),
                risk_active=pa, risk_notactive=pn, risk_diff=pa - pn, ci_lo=lo, ci_hi=hi)

rows = []
for scope, g in o.groupby("scope"):
    for label, d in [("all", g), ("excluding flagged", g[~g.dtxsid.isin(flagged)])]:
        rng = np.random.default_rng(20261125)
        rows.append(dict(scope=scope, population=label, **stats(d, rng)))
out = pd.DataFrame(rows)
out.to_csv("results/step16_flagged_sensitivity.csv", index=False)
print(out.round(4).to_string(index=False))
