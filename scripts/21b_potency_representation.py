#!/usr/bin/env python3
"""Step 21B (Amendment N, exploratory): potency vs CTD representation among ToxCast-active
Primary+Related observations (A_strict>0), adjusting for log_pubmed. Seed 20261127."""
import json, subprocess, tempfile, os, numpy as np, pandas as pd, statsmodels.api as sm
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
SEED = 20261127; NB = 2000
rng = np.random.default_rng(SEED)
tests = 0; out = []

obs = pd.read_csv(R('data/processed/obs_table_v1.csv'), low_memory=False)
obs = obs[(obs.scope == 'primary_related') & (obs.A_strict > 0)].copy()
obs['gid'] = pd.to_numeric(obs.gid, errors='coerce')

ep = pd.read_csv(R('data/processed/toxcast_endpoint_states_cytotox_v1.csv'), low_memory=False)
ep = ep[ep.strict_gene_specific_active.astype(bool) & ep.ncbi_gene_id.notna()].copy()
# Units: only conc_unit == 'uM' is used (ac50_um_median_active is in uM). 'mg/l', 'NA|uM' and
# missing-unit rows are excluded (no molecular weight available to convert); ac50 must be >0.
n_ep0 = len(ep)
ep = ep[(ep.conc_unit == 'uM') & (ep.ac50_um_median_active > 0)].copy()
ep['lac'] = np.log10(ep.ac50_um_median_active)
ep['gid'] = ep.ncbi_gene_id.astype(float)
pot = ep.groupby(['dtxsid', 'gid']).lac.agg(lac_min='min', lac_med='median', n_act_ep='size').reset_index()
d = obs.merge(pot, on=['dtxsid', 'gid'], how='left')
# Note: joined at dtxsid x gene; relationship-specific class membership of endpoints is not
# available in the endpoint file, so potency is shared across relationships of the same pair.

feas = {'n_active_obs': len(obs), 'n_active_obs_y1': int(obs.y.sum()),
        'n_with_potency': int(d.lac_min.notna().sum()),
        'n_with_potency_y1': int(d[d.lac_min.notna()].y.sum()),
        'n_with_potency_y0': int((d.lac_min.notna() & (d.y == 0)).sum()),
        'n_chem': int(d[d.lac_min.notna()].dtxsid.nunique()),
        'n_chem_y1': int(d[d.lac_min.notna() & (d.y == 1)].dtxsid.nunique()),
        'n_genes': int(d[d.lac_min.notna()].gid.nunique()),
        'n_active_endpoint_rows_before_unit_filter': n_ep0, 'n_endpoint_rows_uM': len(ep)}
pd.DataFrame([feas]).to_csv(R('results/step21b_feasibility.csv'), index=False)
print(feas)
m = d[d.lac_min.notna()].copy()
m['lit'] = (m.log_pubmed - m.log_pubmed.mean()) / m.log_pubmed.std()
m.to_csv(R('results/step21b_potency_obs.csv'), index=False)

# descriptive: median log AC50 by y, chemical-cluster bootstrap
chems = m.dtxsid.unique(); groups = {c: g for c, g in m.groupby('dtxsid')}
def stat(df, col):
    a, b = df[df.y == 1][col], df[df.y == 0][col]
    return (a.median() - b.median(), a.median(), b.median()) if len(a) and len(b) else (np.nan,)*3
rows = []
for col in ['lac_min', 'lac_med']:
    obsd = stat(m, col); bs = []
    for _ in range(NB):
        s = pd.concat([groups[c] for c in rng.choice(chems, len(chems))])
        bs.append(stat(s, col))
    bs = np.array(bs, float)
    ci = lambda k: np.nanpercentile(bs[:, k], [2.5, 97.5])
    rows.append(dict(variant=col, n=len(m), n_y1=int((m.y == 1).sum()), n_y0=int((m.y == 0).sum()),
                     median_y1=obsd[1], median_y0=obsd[2], diff=obsd[0],
                     diff_ci_lo=ci(0)[0], diff_ci_hi=ci(0)[1],
                     y1_ci_lo=ci(1)[0], y1_ci_hi=ci(1)[1], y0_ci_lo=ci(2)[0], y0_ci_hi=ci(2)[1],
                     n_boot=NB, n_boot_valid=int(np.isfinite(bs[:, 0]).sum())))
pd.DataFrame(rows).to_csv(R('results/step21b_descriptive.csv'), index=False)
print(pd.DataFrame(rows).T)

# clustered logistic
res = []
for col in ['lac_min', 'lac_med']:
    for adj in [False, True]:
        X = m[[col] + (['lit'] if adj else [])]; X = sm.add_constant(X)
        try:
            f = sm.Logit(m.y, X).fit(disp=0, maxiter=200)
            f = sm.Logit(m.y, X).fit(disp=0, maxiter=200, cov_type='cluster', cov_kwds={'groups': pd.factorize(m.dtxsid)[0]})
            b, se, p = f.params[col], f.bse[col], f.pvalues[col]
            res.append(dict(model='logit_cluster', variant=col, adjusted=adj, term=col, coef=b, se=se,
                            OR_per_log10_uM=np.exp(b), ci_lo=np.exp(b - 1.96*se), ci_hi=np.exp(b + 1.96*se), p=p, n=len(m), note=''))
        except Exception as e:
            res.append(dict(model='logit_cluster', variant=col, adjusted=adj, term=col, n=len(m), note='failed: %s' % e))
        tests += 1

# lme4 mixed model (chemical + gene intercepts), adjusted only
rcode = '''
suppressMessages(library(lme4)); a<-commandArgs(TRUE); d<-read.csv(a[1]); out<-list()
for (v in c("lac_min","lac_med")) {
  f<-as.formula(paste("y ~", v, "+ lit + (1|dtxsid) + (1|gid)"))
  r<-tryCatch({ m<-suppressWarnings(glmer(f,data=d,family=binomial,control=glmerControl(optimizer="bobyqa",optCtrl=list(maxfun=2e5))))
    s<-summary(m)$coefficients; vc<-as.data.frame(VarCorr(m))
    data.frame(variant=v,coef=s[v,1],se=s[v,2],p=s[v,4],singular=isSingular(m),conv=length(m@optinfo$conv$lme4$messages),
      var_chem=vc$vcov[vc$grp=="dtxsid"],var_gene=vc$vcov[vc$grp=="gid"],note="ok")},
    error=function(e) data.frame(variant=v,coef=NA,se=NA,p=NA,singular=NA,conv=NA,var_chem=NA,var_gene=NA,note=paste("failed:",conditionMessage(e))))
  out[[v]]<-r }
write.csv(do.call(rbind,out),a[2],row.names=FALSE)
'''
td = tempfile.mkdtemp(); rs = os.path.join(td, 'm.R'); open(rs, 'w').write(rcode)
mc = os.path.join(td, 'm.csv'); mo = os.path.join(td, 'o.csv'); m.to_csv(mc, index=False)
pr = subprocess.run(['Rscript', rs, mc, mo], capture_output=True, text=True)
if os.path.exists(mo):
    for _, r in pd.read_csv(mo).iterrows():
        ok = r.note == 'ok'
        res.append(dict(model='glmer_chem_gene', variant=r.variant, adjusted=True, term=r.variant, coef=r.coef, se=r.se,
                        OR_per_log10_uM=np.exp(r.coef) if ok else np.nan,
                        ci_lo=np.exp(r.coef - 1.96*r.se) if ok else np.nan, ci_hi=np.exp(r.coef + 1.96*r.se) if ok else np.nan,
                        p=r.p, n=len(m), note='%s; singular=%s; conv_msgs=%s; var_chem=%.3g; var_gene=%.3g%s' % (r.note, r.singular, r.conv, r.var_chem, r.var_gene, ' ; NOT ESTIMABLE: degenerate variances/convergence warnings (separation), do not interpret' if (r.var_chem > 50 or r.var_gene > 50 or r.conv > 0) else '') if ok else r.note))
        tests += 1
else:
    res.append(dict(model='glmer_chem_gene', note='R failed: ' + pr.stderr[-300:])); tests += 2
pd.DataFrame(res).to_csv(R('results/step21b_models.csv'), index=False)
print(pd.DataFrame(res).to_string())

# conclusion: pre-fixed rule on adjusted clustered-logit min-potency term (OR per +1 log10 uM)
pm = next((r for r in res if r.get('model') == 'logit_cluster' and r['variant'] == 'lac_min' and r['adjusted']), {})
d_row = rows[0]
ok = pm.get('p') is not None and np.isfinite(pm.get('p', np.nan))
if ok and pm['p'] < 0.05:
    direction = -1 if pm['coef'] > 0 else 1
else:
    direction = 0
st = ('Among %d ToxCast-active Primary+Related observations with a uM potency (%d with a CTD record, %d chemicals), the log_pubmed-adjusted '
      'OR per +1 log10 AC50 (less potent) was %.2f (95%% CI %.2f-%.2f, p=%.2f, chemical-clustered); median log10 AC50 was %.2f for y=1 vs %.2f for y=0 '
      '(difference %.2f, bootstrap CI %.2f to %.2f).') % (
      len(m), int(m.y.sum()), m.dtxsid.nunique(), pm.get('OR_per_log10_uM', np.nan), pm.get('ci_lo', np.nan), pm.get('ci_hi', np.nan),
      pm.get('p', np.nan), d_row['median_y1'], d_row['median_y0'], d_row['diff'], d_row['diff_ci_lo'], d_row['diff_ci_hi'])
if direction == 0: st += ' No clear association; small sample.'
json.dump({"id": "21B", "quantity": "potency_vs_ctd", "direction": direction, "statement": st, "n_tests_run": tests},
          open(R('results/step21b_conclusion.json'), 'w'))
print(st, tests)
