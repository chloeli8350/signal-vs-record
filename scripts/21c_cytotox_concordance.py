"""Step 21C: cytotoxicity-burst concordance (Amendment N, post hoc exploratory).
Groups (Primary+Related, analyzable_strict only, i.e. A_strict not NaN):
  a = gene-specific active (A_strict>0); b = burst-flagged only (A_strict==0 & n_flagged_active>0);
  c = not active (A_strict==0 & n_flagged_active==0).
Outcomes: y, y_studied=(y==1)|(identifier_only==1). Seed 20261127."""
import json
import numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import fisher_exact
from statsmodels.stats.proportion import proportion_confint

SEED = 20261127; NBOOT = 2000
d = pd.read_csv('data/processed/obs_table_v1.csv')
d = d[(d.scope == 'primary_related') & d.A_strict.notna()].copy()
d['grp'] = np.where(d.A_strict > 0, 'a_specific_active',
            np.where(d.n_flagged_active > 0, 'b_burst_flagged', 'c_not_active'))
d['y_studied'] = ((d.y == 1) | (d.identifier_only == 1)).astype(int)
G = ['a_specific_active', 'b_burst_flagged', 'c_not_active']
OUT = ['y', 'y_studied']
n_tests = 0
rows = []
for o in OUT:
    for g in G:
        s = d[d.grp == g][o]; k, n = int(s.sum()), len(s)
        lo, hi = proportion_confint(k, n, method='beta')
        rows.append(dict(outcome=o, group=g, n=n, k=k, rate=k/n, ci_lo=lo, ci_hi=hi,
                         n_chemicals=d[d.grp == g].dtxsid.nunique()))
rates = pd.DataFrame(rows); rates.to_csv('results/step21c_rates.csv', index=False)

# cluster bootstrap by chemical
rng = np.random.default_rng(SEED)
chem = d.dtxsid.unique(); idx = {c: np.flatnonzero(d.dtxsid.values == c) for c in chem}
gv = d.grp.values; Y = {o: d[o].values for o in OUT}
contrasts = [('b_burst_flagged', 'c_not_active'), ('a_specific_active', 'c_not_active'), ('b_burst_flagged', 'a_specific_active')]
boot = {(o, c): [] for o in OUT for c in contrasts}
for _ in range(NBOOT):
    ii = np.concatenate([idx[c] for c in rng.choice(chem, len(chem))])
    g = gv[ii]
    for o in OUT:
        r = {k: Y[o][ii][g == k].mean() if (g == k).any() else np.nan for k in G}
        for c in contrasts:
            boot[(o, c)].append(r[c[0]] - r[c[1]])
rd = []
for o in OUT:
    for c in contrasts:
        r = lambda k: d[(d.grp == k)][o].mean()
        b = np.array(boot[(o, c)]); b = b[~np.isnan(b)]
        k1, n1 = d[d.grp == c[0]][o].agg(['sum', 'count']); k2, n2 = d[d.grp == c[1]][o].agg(['sum', 'count'])
        orr, p = fisher_exact([[k1, n1-k1], [k2, n2-k2]]); n_tests += 1
        rd.append(dict(outcome=o, contrast=f'{c[0]} - {c[1]}', rd=r(c[0])-r(c[1]),
                       boot_lo=np.percentile(b, 2.5), boot_hi=np.percentile(b, 97.5), n_boot_valid=len(b),
                       fisher_or=orr, fisher_p=p))
rd = pd.DataFrame(rd); rd.to_csv('results/step21c_risk_differences.csv', index=False)

# literature-adjusted logistic, chemical-clustered SE (form fixed a priori)
d['lit'] = (d.log_pubmed - d.log_pubmed.mean()) / d.log_pubmed.std()
d['logN'] = np.log1p(d.N_strict); d['logN'] = (d.logN - d.logN.mean()) / d.logN.std()
X = pd.get_dummies(d[['grp', 'relationship']], drop_first=False)
X = X.drop(columns=['grp_c_not_active', 'relationship_activity'] if 'relationship_activity' in X else ['grp_c_not_active'])
X['lit'] = d.lit; X['logN'] = d.logN
X = sm.add_constant(X.astype(float))
grpid = pd.factorize(d.dtxsid)[0]
mrows = []
for o in OUT:
    m = sm.Logit(d[o], X).fit(disp=0, maxiter=200, cov_type='cluster', cov_kwds={'groups': grpid})
    names = X.columns
    P = np.asarray(m.params); SE = np.asarray(m.bse); PV = np.asarray(m.pvalues)
    for i, nm in enumerate(names):
        mrows.append(dict(outcome=o, term=nm, log_or=P[i], se=SE[i], OR=np.exp(P[i]),
                          ci_lo=np.exp(P[i]-1.96*SE[i]), ci_hi=np.exp(P[i]+1.96*SE[i]), p=PV[i]))
    # contrast b vs a: Wald on (b - a)
    ia, ib = list(names).index('grp_a_specific_active'), list(names).index('grp_b_burst_flagged')
    L = np.zeros(len(names)); L[ib] = 1; L[ia] = -1
    t = m.t_test(L); est = float(np.squeeze(t.effect)); se = float(np.squeeze(t.sd)); pv = float(np.squeeze(t.pvalue))
    n_tests += 1
    mrows.append(dict(outcome=o, term='CONTRAST b_burst_flagged - a_specific_active', log_or=est, se=se, OR=np.exp(est),
                      ci_lo=np.exp(est-1.96*se), ci_hi=np.exp(est+1.96*se), p=pv))
    n_tests += 2  # b-vs-c and a-vs-c Wald coefficients
pd.DataFrame(mrows).to_csv('results/step21c_adjusted_model.csv', index=False)

pd.set_option('display.width', 200)
print(rates.round(4)); print(rd.round(4)); print(pd.DataFrame(mrows).round(4)); print('n_tests', n_tests)

# conclusion (rule fixed: direction from b vs c; nonzero only if bootstrap CI of RD excludes 0 for y_studied
# AND adjusted b-vs-c coefficient p<0.05 for y_studied; otherwise 0)
r = rd[(rd.outcome == 'y_studied') & (rd.contrast == 'b_burst_flagged - c_not_active')].iloc[0]
a = pd.DataFrame(mrows); a = a[(a.outcome == 'y_studied') & (a.term == 'grp_b_burst_flagged')].iloc[0]
sig = (r.boot_lo > 0 or r.boot_hi < 0) and a.p < 0.05
direction = int(np.sign(r.rd)) if sig else 0
rb = rates[(rates.outcome == 'y_studied')].set_index('group').rate
ry = rates[(rates.outcome == 'y')].set_index('group').rate
st = (f"Burst-flagged-only observations (n={int(rates[(rates.outcome=='y')&(rates.group=='b_burst_flagged')].n.iloc[0])}) have y_studied rate {rb['b_burst_flagged']:.3f} "
      f"vs {rb['a_specific_active']:.3f} for gene-specific active and {rb['c_not_active']:.3f} for not active "
      f"(RD vs not active {r.rd:+.3f}, chemical-cluster bootstrap CI {r.boot_lo:+.3f} to {r.boot_hi:+.3f}; literature-adjusted OR {a.OR:.2f}, CI {a.ci_lo:.2f}-{a.ci_hi:.2f}, p={a.p:.3f}); "
      f"y rates are {ry['b_burst_flagged']:.3f}, {ry['a_specific_active']:.3f}, {ry['c_not_active']:.3f}.")
json.dump(dict(id='21C', quantity='cytotox_flag_vs_ctd', direction=direction, statement=st, n_tests_run=n_tests),
          open('results/step21c_conclusion.json', 'w'))
print(st, direction)
