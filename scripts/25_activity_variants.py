"""Step 25 (post hoc, methodology 8.1 and 9.4): remaining activity-definition variants and redundancy check.

Primary + Related scope, analyzable rows of data/processed/obs_table_v1.csv. Risk difference = P(CTD record | active)
minus P(CTD record | not active), 95% percentile cluster bootstrap over chemicals (2,000 resamples, seed 20261127).
Variants: strict (primary); endpoint-weighted (A_endpoint_strict > 0); stricter (at least 2 active endpoints, H_strict >= 2).
Also reports how many observations have more than one redundancy group (the 9.4 redundancy adjustment).
Run from the project root: python scripts/25_activity_variants.py   Output: results/step25_activity_variants.csv"""
import numpy as np, pandas as pd
rng = np.random.default_rng(20261127)
d = pd.read_csv('data/processed/obs_table_v1.csv')
d = d[(d.scope == 'primary_related') & d.analyzable_strict.astype(bool)].copy()
variants = {'strict (primary)': d.A_strict > 0, 'endpoint-weighted': d.A_endpoint_strict > 0, 'stricter: >=2 active endpoints': d.H_strict >= 2}
chem = d.dtxsid.values; ids = pd.factorize(chem)[0]; C = ids.max() + 1; rows = []
for name, act in variants.items():
    a = act.values.astype(int); y = d.y.values.astype(int)
    na = np.bincount(ids, a, C); ya = np.bincount(ids, a * y, C)
    nn = np.bincount(ids, 1 - a, C); yn = np.bincount(ids, (1 - a) * y, C)
    rd = ya.sum() / na.sum() - yn.sum() / nn.sum()
    idx = rng.integers(0, C, (2000, C)); A = na[idx].sum(1); N = nn[idx].sum(1)
    b = ya[idx].sum(1) / np.maximum(A, 1) - yn[idx].sum(1) / np.maximum(N, 1)
    lo, hi = np.percentile(b[A > 0], [2.5, 97.5])
    rows.append(dict(variant=name, n=len(d), active=int(na.sum()), active_y1=int(ya.sum()), notactive_y1=int(yn.sum()),
                     risk_diff=round(rd, 4), ci_lo=round(lo, 4), ci_hi=round(hi, 4)))
    print(rows[-1])
red = int((d.n_redundancy_groups > 1).sum())
print('observations with more than one redundancy group:', red, 'of', len(d))
pd.DataFrame(rows).assign(obs_with_multiple_redundancy_groups=red).to_csv('results/step25_activity_variants.csv', index=False)
