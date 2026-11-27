"""Step 24 (post hoc, descriptive): how large a risk difference could this design detect?

Design kept as observed: Primary + Related scope, strict activity (A > 0), analyzable observations only (6,115 rows,
523 chemicals). Not-active observations keep their observed CTD outcome (about 1.0% positive). The CTD outcome of
active observations is re-drawn so that the true active rate is base + RD, with chemical-level clustering of the
outcome (intra-chemical correlation rho; rho = 0 is optimistic, 0.3 is a cautious assumption).
Detection = the 95% percentile cluster-bootstrap CI (resampling chemicals) of the risk difference excludes 0, the
same CI method as step 13. Run from the project root:  python scripts/24_power_simulation.py
Output: results/step24_power.csv. This is not a power calculation for the observed result; it describes the design."""
import numpy as np, pandas as pd
rng = np.random.default_rng(20261127)
d = pd.read_csv('data/processed/obs_table_v1.csv')
d = d[(d.scope == 'primary_related') & d.analyzable_strict.astype(bool)].copy()
d['act'] = (d.A_strict > 0).astype(int)
g = d.groupby('dtxsid')
na = g.act.sum().values                                   # active obs per chemical
nn = g.act.count().values - na                            # not-active obs per chemical
yn = d[d.act == 0].groupby('dtxsid').y.sum().reindex(g.size().index).fillna(0).values
C = len(na); base = yn.sum() / nn.sum()
R, B = 400, 400
def draw_active(p, rho):
    if rho == 0 or p <= 0: return rng.binomial(na, p)
    a = p * (1 / rho - 1); b = (1 - p) * (1 / rho - 1)
    return rng.binomial(na, rng.beta(a, b, C))
def boot_rd(ya):
    idx = rng.integers(0, C, (B, C))
    A, YA, N, YN = na[idx].sum(1), ya[idx].sum(1), nn[idx].sum(1), yn[idx].sum(1)
    ok = (A > 0) & (N > 0)
    return np.percentile(YA[ok] / A[ok] - YN[ok] / N[ok], 2.5)
rows = []
for rho in (0.0, 0.3):
    for rd in (0.0, 0.02, 0.03, 0.04, 0.05, 0.067, 0.08, 0.10, 0.15):
        hit = sum(boot_rd(draw_active(base + rd, rho)) > 0 for _ in range(R))
        rows.append(dict(rho=rho, true_risk_difference=rd, power=hit / R, sims=R, boot=B,
                         chemicals=C, active_obs=int(na.sum()), notactive_obs=int(nn.sum()), base_rate=round(base, 4)))
        print(rows[-1])
pd.DataFrame(rows).to_csv('results/step24_power.csv', index=False)
