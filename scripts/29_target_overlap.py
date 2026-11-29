#!/usr/bin/env python3
"""Step 29 (exploratory proof of concept for the mixtures idea): overlap of active ToxCast genes between chemicals.
Plan in docs/decision_log.md (2026-11-27 step 29). Writes results/step29_target_overlap.csv."""
import itertools, pandas as pd
from scipy.stats import hypergeom
o = pd.read_csv('data/processed/obs_table_v1.csv', dtype={'gid': str}); d = o[(o.scope == 'primary_related') & (o.N_strict > 0)]
nm = pd.read_csv('data/processed/chemicals_tiered_all_clean.csv', dtype=str)[['dtxsid', 'canonical_name']].drop_duplicates('dtxsid').set_index('dtxsid').canonical_name
g = d.groupby(['dtxsid', 'gid']).A_strict.max().reset_index(); g['act'] = g.A_strict > 0
tested = g.groupby('dtxsid').gid.apply(set); active = g[g.act].groupby('dtxsid').gid.apply(set)
def pair(a, b):
    T = tested[a] & tested[b]; A = active.get(a, set()) & T; B = active.get(b, set()) & T; ov = A & B
    N = len(T); K = len(A); n = len(B); k = len(ov)
    p = float(hypergeom.sf(k - 1, N, K, n)) if N and K and n else float('nan')
    jac = k / len(A | B) if (A | B) else float('nan')
    return dict(chem_a=nm[a].title(), chem_b=nm[b].title(), genes_tested_both=N, active_a=K, active_b=n, active_both=k, jaccard=round(jac, 3), p_hypergeom=p, shared_genes=';'.join(sorted(ov)))
rows = []
within = [('DTXSID4022523', 'DTXSID3020209', 'paraben pair'), ('DTXSID4040713', 'DTXSID0048189', 'gallate pair')]
for a, b, lab in within: r = pair(a, b); r['group'] = lab; rows.append(r)
many = [x for x, s in active.items() if len(s) >= 3]
ctx = [pair(a, b) for a, b in itertools.combinations(many, 2)]
for r in ctx: r['group'] = 'all pairs of chemicals with >=3 active genes'
out = pd.DataFrame(rows + ctx); out.to_csv('results/step29_target_overlap.csv', index=False)
ctxd = pd.DataFrame(ctx); ok = ctxd[ctxd.genes_tested_both > 0]
print(pd.DataFrame(rows)[['group', 'chem_a', 'chem_b', 'genes_tested_both', 'active_a', 'active_b', 'active_both', 'jaccard', 'p_hypergeom']].to_string(index=False))
print(f"\ncontext: {len(ctxd)} pairs, {len(ok)} with shared tested genes; p<0.05 in {(ok.p_hypergeom < 0.05).sum()} ({(ok.p_hypergeom < 0.05).mean():.0%}); median Jaccard {ok.jaccard.median():.2f}")
