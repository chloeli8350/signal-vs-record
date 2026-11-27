"""Step 21A: literature-adjusted expected CTD representation (exploratory, Amendment N).
Activity-free logistic model: outcome ~ log_pubmed + log1p(n_human_genes) + relationship.
Surprise = observed - expected. Seed 20261127. Form fixed before results were seen."""
import json, numpy as np, pandas as pd, statsmodels.api as sm
SEED = 20261127; NB = 2000
d = pd.read_csv('data/processed/obs_table_v1.csv')
d = d[(d.scope == 'primary_related') & (d.N_strict > 0)].reset_index(drop=True)
d['y_studied'] = ((d.y == 1) | (d.identifier_only == 1)).astype(int)
d['active'] = (d.A_strict > 0).astype(int)
d['lg'] = np.log1p(d.n_human_genes)
X = pd.get_dummies(d[['log_pubmed', 'lg', 'relationship']], columns=['relationship'], drop_first=True).astype(float)
X = sm.add_constant(X)
rng = np.random.default_rng(SEED)
chems = d.dtxsid.unique(); idx = {c: np.where(d.dtxsid.values == c)[0] for c in chems}
summ = []; coefs = []
for out in ['y_studied', 'y']:
    m = sm.GLM(d[out], X, family=sm.families.Binomial()).fit()
    coefs.append(pd.DataFrame({'outcome': out, 'term': m.params.index, 'coef': m.params.values, 'se': m.bse.values}))
    d['p_' + out] = m.predict(X); d['surprise_' + out] = d[out] - d['p_' + out]
    r = d['surprise_' + out].values; a = d.active.values
    def stat(ii):
        ra, aa = r[ii], a[ii]
        return ra[aa == 1].mean(), ra[aa == 0].mean()
    ma, mn = stat(np.arange(len(d)))
    bs = []
    for _ in range(NB):
        ii = np.concatenate([idx[c] for c in rng.choice(chems, len(chems))])
        x, z = stat(ii); bs.append((x, z, x - z))
    bs = np.array(bs); lo, hi = np.percentile(bs[:, 2], [2.5, 97.5])
    summ.append(dict(outcome=out, n_obs=len(d), n_chem=len(chems), n_active=int(a.sum()),
        obs_rate_active=d.loc[a == 1, out].mean(), exp_rate_active=d.loc[a == 1, 'p_' + out].mean(),
        mean_resid_active=ma, mean_resid_inactive=mn, diff=ma - mn, diff_ci_lo=lo, diff_ci_hi=hi,
        ci_active_lo=np.percentile(bs[:, 0], 2.5), ci_active_hi=np.percentile(bs[:, 0], 97.5)))
pd.DataFrame(summ).to_csv('results/step21a_surprise_summary.csv', index=False)
pd.concat(coefs).to_csv('results/step21a_model_coefs.csv', index=False)
act = d[d.active == 1].copy()
cols = ['dtxsid', 'gid', 'relationship', 'A_strict', 'N_strict', 'log_pubmed', 'n_human_genes', 'y', 'y_studied', 'p_y_studied', 'surprise_y_studied', 'p_y', 'surprise_y']
act.sort_values(['surprise_y_studied', 'A_strict', 'log_pubmed'], ascending=[True, False, False])[cols].head(25).assign(rank=range(1, 26)).to_csv('results/step21a_top25_undercurated.csv', index=False)
act.sort_values(['surprise_y_studied'], ascending=False)[cols].head(25).assign(rank=range(1, 26)).to_csv('results/step21a_top25_overcurated.csv', index=False)
s = summ[0]
dirn = 1 if s['diff_ci_lo'] > 0 else (-1 if s['diff_ci_hi'] < 0 else 0)
st = (f"Given literature volume, genes and relationship, active observations (n={s['n_active']}) have observed y_studied rate {s['obs_rate_active']:.3f} vs expected {s['exp_rate_active']:.3f}; "
      f"mean residual difference active minus inactive {s['diff']:.4f} (95% chemical-cluster bootstrap CI {s['diff_ci_lo']:.4f} to {s['diff_ci_hi']:.4f}); "
      f"for y the difference is {summ[1]['diff']:.4f} ({summ[1]['diff_ci_lo']:.4f} to {summ[1]['diff_ci_hi']:.4f}).")
json.dump({"id": "21A", "quantity": "ctd_record_given_literature", "direction": dirn, "statement": st, "n_tests_run": 2}, open('results/step21a_conclusion.json', 'w'))
print(pd.DataFrame(summ).T); print(st)
