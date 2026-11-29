# Post hoc check of the step 26 cross-validated AUC (unadjusted comparison). Independent Python re-implementation.
# Needs data/processed/obs_table_v1.csv and data/processed/pubmed_attention_v1.csv (the latter is on the step 26/27 branches, tag step27_results_v1).
import numpy as np,pandas as pd
rankdata=lambda v: pd.Series(v).rank().values
S='data/processed/'
o=pd.read_csv('data/processed/obs_table_v1.csv',dtype={'gid':str}); a=pd.read_csv(S+'pubmed_attention_v1.csv',dtype={'gid':str})
d=o[(o.scope=='primary_related')&(o.N_strict>0)].merge(a,on=['dtxsid','gid'],how='left')
assert d.chem_n.notna().all(); print(len(d),d.dtxsid.nunique(),d.y.sum())
z=lambda v:(v-v.mean())/v.std(ddof=1)
d['chem_z']=z(np.log1p(d.chem_n));d['gene_z']=z(np.log1p(d.gene_n));d['pair_z']=z(np.log1p(d.pair_n));d['logN']=np.log1p(d.N_strict)
d['rel']=(d.relationship==sorted(d.relationship.unique())[1]).astype(float)
F={'act':['A_within','A_chem_mean','logN','rel'],'att':['chem_z','gene_z','pair_z','logN','rel'],'both':['A_within','A_chem_mean','chem_z','gene_z','pair_z','logN','rel']}
y=d.y.values.astype(float)
def fit(X,y):
    b=np.zeros(X.shape[1])
    for _ in range(50):
        p=1/(1+np.exp(-X@b)); W=p*(1-p)+1e-9
        H=X.T@(X*W[:,None])+1e-6*np.eye(X.shape[1]); b2=b+np.linalg.solve(H,X.T@(y-p))
        if np.abs(b2-b).max()<1e-8: b=b2;break
        b=b2
    return b
def auc(y,p):
    r=rankdata(p);n1=y.sum();n0=len(y)-n1;return (r[y==1].sum()-n1*(n1+1)/2)/(n1*n0)
chems=d.dtxsid.unique(); Xs={k:np.column_stack([np.ones(len(d))]+[d[c].values for c in v]) for k,v in F.items()}
def cv(seed):
    rng=np.random.default_rng(seed); f=dict(zip(chems,rng.permutation(np.arange(len(chems))%10))); fold=d.dtxsid.map(f).values
    P={}
    for k,X in Xs.items():
        p=np.zeros(len(d))
        for j in range(10):
            tr=fold!=j; b=fit(X[tr],y[tr]); p[~tr]=1/(1+np.exp(-X[~tr]@b))
        P[k]=p
    return P
res=[]
for s in range(100):
    P=cv(s); A={k:auc(y,p) for k,p in P.items()}; res.append((A['act'],A['att'],A['both'],A['both']-A['att']))
r=np.array(res); print('over 100 fold assignments: mean',r.mean(0).round(3),'min',r.min(0).round(3),'max',r.max(0).round(3))
print('share of assignments with gain>0:',(r[:,3]>0).mean())
# fold-averaged gain + chemical bootstrap on pooled preds for seed 0 and the mean-over-seeds
P=cv(0);idx=pd.Series(np.arange(len(d))).groupby(d.dtxsid.values).apply(list).to_dict();keys=list(idx)
rng=np.random.default_rng(1);g=[]
for b in range(1000):
    ii=np.concatenate([idx[k] for k in rng.choice(keys,len(keys))])
    if y[ii].sum()==0: continue
    g.append(auc(y[ii],P['both'][ii])-auc(y[ii],P['att'][ii]))
print('bootstrap gain CI (no refit, seed0):',np.percentile(g,[2.5,97.5]).round(3))
# bootstrap WITH refit: resample chemicals, do 10-fold CV within resample (grouped by resampled copy)
def refit_gain(rng):
    pick=rng.choice(keys,len(keys)); ii=np.concatenate([idx[k] for k in pick]); lab=np.concatenate([[c]*len(idx[k]) for c,k in enumerate(pick)])
    if y[ii].sum()<10: return None
    fold=(rng.permutation(len(pick))%10)[lab]; out={}
    for k in ('att','both'):
        X=Xs[k][ii];yy=y[ii];p=np.zeros(len(ii))
        for j in range(10):
            tr=fold!=j; b=fit(X[tr],yy[tr]); p[~tr]=1/(1+np.exp(-X[~tr]@b))
        out[k]=auc(yy,p)
    return out['both']-out['att']
rng=np.random.default_rng(7);rg=[x for x in (refit_gain(rng) for _ in range(300)) if x is not None]
print('bootstrap gain with full refit+new folds (300):',np.percentile(rg,[2.5,97.5]).round(3),'mean',np.mean(rg).round(3))
