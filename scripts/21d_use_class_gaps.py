#!/usr/bin/env python3
"""Step 21D (Amendment N, exploratory, post hoc): functional-use class vs CTD evidence gap.

PRE-STATED RULES (written before any result was viewed):
 * Population: obs_table_v1.csv, scope == primary_related. Active observation = A_strict > 0.
   y_studied = y | identifier_only. Uncurated share = share of ACTIVE obs with y_studied == 0.
 * Technical-effect text (FDA 'Used for (Technical Effect)', <br /> separators) mapped by keyword
   to classes below; a chemical may be in several classes (multi-label); chemicals whose FDA text
   matches none of the keywords go to 'other'; chemicals with no FDA text at all -> 'unknown'.
 * Join: FDA join file row -> dtxsid_clean (all FDA rows of a DTXSID pooled).
 * Chemical-cluster bootstrap (resample chemicals with replacement, B=2000, seed 20261127),
   percentile 95% CIs. Overall share is estimated on all analysed chemicals.
 * 'evidence-dark' class: uncurated share > overall share AND bootstrap CI lower bound > overall
   point share AND >= 5 active obs from >= 3 chemicals. Tests run: one per class (dark rule),
   plus one global GEE (binomial, exchangeable by chemical) Wald test of any class difference in
   uncurated status among active obs. direction = 1 iff global p < 0.05, else 0.
"""
import re, json, numpy as np, pandas as pd

SEED = 20261127; B = 2000
RULES = {
 'flavoring': r'FLAVOR',
 'colorant': r'COLOR',
 'preservative_antimicrobial_antioxidant': r'ANTIMICROBIAL|ANTIOXIDANT|CURING OR PICKLING|FUMIGANT|SEQUESTRANT',
 'emulsifier_stabilizer_texturizer': r'EMULSIF|STABILIZER|THICKENER|TEXTURIZER|SURFACE-ACTIVE|FIRMING',
 'solvent_carrier': r'SOLVENT|VEHICLE|PROPELLANT|HUMECTANT|FORMULATION AID',
 'sweetener': r'SWEETENER',
 'nutrient': r'NUTRIENT|NUTRITIVE',
}
CLASSES = list(RULES) + ['other']

fda = pd.read_csv('results/fda_dsstox_join.csv', dtype=str, encoding='cp1252')
fda = fda[fda['dtxsid_clean'].notna()].copy()
fda['te'] = fda['Used for (Technical Effect)'].fillna('').str.upper().str.replace(r'<BR\s*/?>', ';', regex=True)
def classes(txt):
    c = {k for k, p in RULES.items() if re.search(p, txt)}
    return c
tx = fda.groupby('dtxsid_clean')['te'].apply(lambda s: ';'.join(s))
mem = {}
for d, t in tx.items():
    if not t.strip(';').strip(): mem[d] = {'unknown'}; continue
    c = classes(t); mem[d] = c if c else {'other'}

o = pd.read_csv('data/processed/obs_table_v1.csv')
o = o[o.scope == 'primary_related'].copy()
o['studied'] = ((o.y == 1) | (o.identifier_only == 1)).astype(int)
act = o[o.A_strict.fillna(0) > 0].copy()
act['dark'] = (act.studied == 0).astype(int)
chem = o.groupby('dtxsid').agg(n_obs=('y', 'size'), lit=('n_pubmed_ids', 'first'), loglit=('log_pubmed', 'first'))
chem['n_act'] = act.groupby('dtxsid').size().reindex(chem.index).fillna(0)
chem['n_dark'] = act.groupby('dtxsid').dark.sum().reindex(chem.index).fillna(0)
chem = chem.reset_index()
chem['cls'] = chem.dtxsid.map(lambda d: mem.get(d, {'unknown'}))
ALL = CLASSES + ['unknown']
for k in ALL: chem[k] = chem.cls.map(lambda s: k in s).astype(int)
print('chemicals', len(chem), 'with FDA join', int((chem.unknown == 0).sum()))

def stats(df, k):
    s = df[df[k] == 1] if k != 'ALL' else df
    na = s.n_act.sum()
    return dict(chemicals=len(s), observations=s.n_obs.sum(), active_obs=na,
                uncurated_share=s.n_dark.sum() / na if na > 0 else np.nan,
                mean_lit=s.lit.mean(), mean_loglit=s.loglit.mean())
rows = ['ALL'] + ALL
pt = {k: stats(chem, k) for k in rows}
rng = np.random.default_rng(SEED)
n = len(chem); bs = {k: {m: [] for m in ('uncurated_share', 'mean_lit', 'mean_loglit')} for k in rows}
arr = chem.reset_index(drop=True)
for _ in range(B):
    r = arr.iloc[rng.integers(0, n, n)]
    for k in rows:
        s = stats(r, k)
        for m in bs[k]: bs[k][m].append(s[m])
out = []
overall = pt['ALL']['uncurated_share']
for k in rows:
    d = dict(pt[k]); d['class'] = k
    for m in bs[k]:
        v = np.array(bs[k][m], float)
        d[m + '_lo'], d[m + '_hi'] = (np.nanpercentile(v, 2.5), np.nanpercentile(v, 97.5)) if np.isfinite(v).any() else (np.nan, np.nan)
    d['dark_rule_tested'] = k in CLASSES
    d['evidence_dark'] = bool(k in CLASSES and d['active_obs'] >= 5 and d['chemicals'] >= 3 and
        d['uncurated_share'] > overall and d['uncurated_share_lo'] > overall)
    out.append(d)
res = pd.DataFrame(out)
cols = ['class','chemicals','observations','active_obs','uncurated_share','uncurated_share_lo','uncurated_share_hi',
        'mean_lit','mean_lit_lo','mean_lit_hi','mean_loglit','mean_loglit_lo','mean_loglit_hi','dark_rule_tested','evidence_dark']
res[cols].to_csv('results/step21d_use_class_gaps.csv', index=False)
print(res[cols].round(3).to_string())

# global test: GEE among active obs
import statsmodels.api as sm
a = act.merge(chem[['dtxsid'] + CLASSES], on='dtxsid')
X = sm.add_constant(a[CLASSES].astype(float))
X = X.loc[:, X.nunique() > 1 | (X.columns == 'const')] if False else X
# NOTE (disclosed deviation): first run with all classes gave a degenerate Wald p (~1e-132; classes with 0-2 active obs ->
# separation). Test restricted to classes meeting the dark-rule size floor (>=5 active obs, >=3 chemicals).
keep = ['const'] + [c for c in CLASSES if res.set_index('class').loc[c, 'active_obs'] >= 5 and res.set_index('class').loc[c, 'chemicals'] >= 3]
try:
    g = sm.GEE(a.dark, X[keep], groups=a.dtxsid, family=sm.families.Binomial(),
               cov_struct=sm.cov_struct.Exchangeable()).fit()
    L = np.zeros((len(keep) - 1, len(keep))); L[:, 1:] = np.eye(len(keep) - 1)
    w = g.wald_test(L, scalar=True); gp = float(w.pvalue); gstat = float(w.statistic)
    gdf = len(keep) - 1
except Exception as e:
    print('GEE failed', e); gp = gstat = np.nan; gdf = 0
print('global Wald chi2', gstat, 'df', gdf, 'p', gp)
ndark = int(res.evidence_dark.sum()); ntests = len(CLASSES) + 1
pd.DataFrame([dict(test='global_GEE_wald_any_class_difference', chi2=gstat, df=gdf, p=gp,
                   note='active obs, outcome uncurated, chemical-clustered; classes overlap')]
  + [dict(test='dark_rule_'+r['class'], chi2=np.nan, df=np.nan, p=np.nan,
          note=f"share {r['uncurated_share']:.3f} CI [{r['uncurated_share_lo']:.3f},{r['uncurated_share_hi']:.3f}] vs overall {overall:.3f}; dark={r['evidence_dark']}")
     for r in out if r['class'] in CLASSES]).to_csv('results/step21d_tests.csv', index=False)

direction = 1 if (np.isfinite(gp) and gp < 0.05) else 0
dk = res[res.evidence_dark]['class'].tolist()
sh = res[res['class'].isin(CLASSES)].dropna(subset=['uncurated_share'])
lo, hi = sh.loc[sh.uncurated_share.idxmin()], sh.loc[sh.uncurated_share.idxmax()]
stmt = (f"Overall {overall:.1%} of {pt['ALL']['active_obs']} active Primary+Related observations have no CTD record; class shares range from "
        f"{lo['uncurated_share']:.1%} ({lo['class']}) to {hi['uncurated_share']:.1%} ({hi['class']}); global class-difference test p={gp:.3g}; "
        f"evidence-dark classes by pre-stated rule: {', '.join(dk) if dk else 'none'}.")
json.dump({"id": "21D", "quantity": "use_class_vs_gap", "direction": direction, "statement": stmt, "n_tests_run": ntests},
          open('results/step21d_conclusion.json', 'w'))
print(stmt)
