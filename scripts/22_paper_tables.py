"""Build the manuscript tables from committed results files and write them into
paper/manuscript.md between the TABLES:START / TABLES:END markers. No new analysis."""
import pandas as pd, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
R = root/'results'

def md(df):
    cols = list(df.columns)
    out = ['| ' + ' | '.join(cols) + ' |', '|' + '|'.join('---' for _ in cols) + '|']
    out += ['| ' + ' | '.join(str(v) for v in r) + ' |' for r in df.itertuples(index=False)]
    return '\n'.join(out)

# Table 1: identity and ToxCast funnel (results/funnel.csv, computed rows 1-9)
f = pd.read_csv(R/'funnel.csv'); f = f[f.step.astype(str).isin([str(i) for i in range(1, 10)])]
ret = f.n_retained.map('{:,.0f}'.format).tolist(); exc = f.n_excluded.map('{:,.0f}'.format).tolist(); stg = f.stage.tolist(); stp = f.step.astype(str).tolist()
for i, k in enumerate(stp):
    if k == '6': exc[i] = '221 to Tier 2 (kept for sensitivity analysis)'; stg[i] = 'Split defined, matched chemicals into identity tiers (Tier 1 primary, Tier 2 sensitivity)'
    if k == '7': ret[i] = '2,720'; exc[i] = '0 (23 flagged, kept)'; stg[i] = 'FDA regulatory-status flag (PROHIBITED, NLFG or DELISTED): flagged, not excluded'
    if k == '9': stg[i] = 'Tier 1 chemicals with at least one eligible gene-specific (Category A) ToxCast endpoint'
t1 = pd.DataFrame({'Stage': stg + ['Analysis population: eligible ToxCast result, accepted CTD link, no identity exclusion'],
                   'In': f.n_in.map('{:,.0f}'.format).tolist() + ['786'], 'Retained': ret + ['523'],
                   'Excluded': exc + ['263 (no accepted CTD link, or identity exclusion)']})

# Table 2: descriptive agreement (results/step13_2x2.csv)
d = pd.read_csv(R/'step13_2x2.csv')
d = d[(d.outcome == 'y') & (d.subset == 'all') & (d.activity_variant.isin(['strict', 'lenient', 'unfiltered']))]
lab = {'primary': 'Strict', 'primary_related': 'Primary + Related'}
t2 = pd.DataFrame({'Level': d.scope.map(lab), 'Activity definition': d.activity_variant, 'Obs.': d.n.map('{:,}'.format),
                   'CTD record, active': d.active_y1.astype(str) + ' / ' + (d.active_y1 + d.active_y0).map('{:,}'.format),
                   'CTD record, not active': d.notactive_y1.astype(str) + ' / ' + (d.notactive_y1 + d.notactive_y0).map('{:,}'.format),
                   'Risk difference': d.risk_diff.round(3), 'Bootstrap 95% CI': d.risk_diff_boot_ci,
                   'Cohen kappa': d.kappa.map('{:.2f}'.format)})

# Table 3: exploratory models (results/step14_models.csv)
m = pd.read_csv(R/'step14_models.csv')
names = {'A_within': 'Within-chemical activity (per 0.10)', 'A_chem_mean': 'Between-chemical activity (per 0.10)',
         'lit': 'Literature volume (per SD)', 'active': 'ToxCast-active (binary)'}
m = m[m.term.isin(names)]
rows = []
for (mod, term), g in m.groupby([m.model.str.split(' | ').str[0], 'term'], sort=False):
    cell = {}
    for _, r in g.iterrows():
        k = 'Mixed' if 'mixed' in r.model else 'Clustered'
        cell[k] = f'{r.OR:.2f} ({r.OR_lo:.2f}-{r.OR_hi:.2f})'
    rows.append({'Model': {'A_main': 'A: activity only', 'B_plus_literature': 'B: + CTD literature volume', 'C_plus_lit_genes': 'C: + literature volume and gene count', 'D_binary_active': 'D: binary activity + literature volume'}.get(mod, mod), 'Term': names[term], 'Mixed model OR (95% CI)': cell.get('Mixed', ''),
                 'Logistic regression OR (95% CI; chemical-clustered SE)': cell.get('Clustered', '')})
t3 = pd.DataFrame(rows)


# Table 4: independent attention models (results/step26_models.csv)
m4 = pd.read_csv(R/'step26_models.csv'); m4 = m4[m4.set == 'main']
lab4 = {'M0_activity_only': 'M0: activity only', 'M1_plus_chem_attn': 'M1: + chemical attention', 'M3_plus_pair_attn': 'M3: + gene and pair attention'}
nm4 = {'A_within': 'Within-chemical activity (per 0.10)', 'A_chem_mean': 'Between-chemical activity (per 0.10)',
       'chem_z': 'Chemical attention (per SD)', 'gene_z': 'Gene attention (per SD)', 'pair_z': 'Pair attention (per SD)'}
rows4 = []
for mod in lab4:
    for term in nm4:
        g = m4[m4.model.str.startswith(mod) & (m4.term == term)]
        if g.empty: continue
        cell = {('Mixed' if 'mixed' in r.model else 'Clustered'): f'{r.OR:.2f} ({r.OR_lo:.2f}-{r.OR_hi:.2f})' for r in g.itertuples()}
        rows4.append({'Model': lab4[mod], 'Term': nm4[term], 'Mixed model OR (95% CI)': cell.get('Mixed', ''), 'Logistic regression OR (95% CI; chemical-clustered SE)': cell.get('Clustered', '')})
t4 = pd.DataFrame(rows4)

# Table 5: top-ranked evidence-gap pairs (strict scope) with names and independent co-mention counts
eg = pd.read_csv(R/'step17_evidence_gap_priority.csv'); eg = eg[eg.scope_label == 'strict'].sort_values('rank_within_scope').head(10)
cn = pd.read_csv(root/'data/processed/chemicals_tiered_all_clean.csv', dtype=str)[['dtxsid', 'canonical_name']].drop_duplicates('dtxsid').set_index('dtxsid').canonical_name
ae = pd.read_csv(root/'data/processed/assay_eligibility_v1.csv', dtype=str)
gs = ae.dropna(subset=['ncbi_gene_id']).drop_duplicates('ncbi_gene_id').set_index('ncbi_gene_id').intended_target_name
pa = pd.read_csv(root/'results/step28_text_comention.csv', dtype={'gid': str}).set_index(['dtxsid', 'gid']).text_comention_n
t5 = pd.DataFrame({'Rank': eg.rank_within_scope.astype(int), 'Chemical': eg.dtxsid.map(cn).str.title(), 'Gene': eg.gid.astype(str).map(gs),
                   'Relationship': eg.relationship, 'Activity A': eg.A_strict.round(2), 'Endpoints': eg.n_endpoints.astype(int),
                   'PubMed papers mentioning both': [int(pa.get((d, str(g)), -1)) for d, g in zip(eg.dtxsid, eg.gid)]})

# Table 6: chemicals with the most ToxCast-active genes that have no CTD record (gene level)
o6 = pd.read_csv(root/'data/processed/obs_table_v1.csv', dtype={'gid': str})
o6 = o6[(o6.scope == 'primary_related') & (o6.N_strict > 0) & (o6.A_strict > 0) & (o6.y == 0)]
x6 = pd.read_csv(root/'results/step28_text_comention.csv', dtype={'gid': str})[['dtxsid', 'gid', 'text_comention_n']]
pr = o6[['dtxsid', 'gid']].drop_duplicates().merge(x6, on=['dtxsid', 'gid'])
ch6 = pr.groupby('dtxsid').agg(genes=('gid', 'nunique'), silent=('text_comention_n', lambda v: int((v == 0).sum()))).reset_index()
cf = pd.read_csv(root/'data/processed/chemicals_tiered_all_clean.csv', dtype=str)[['dtxsid', 'canonical_name', 'fda_status_flag']].drop_duplicates('dtxsid').set_index('dtxsid')
uc = pd.read_csv(root/'results/step27_use_class.csv').set_index('dtxsid').use3
ch6 = ch6.sort_values(['genes', 'silent'], ascending=False).head(10)
lab6 = {'flavoring': 'flavoring', 'other_known': 'other known use', 'unknown': 'unknown'}
t6 = pd.DataFrame({'Chemical': ch6.dtxsid.map(cf.canonical_name).str.title(), 'Active genes with no CTD record': ch6.genes,
                   'Of these, no PubMed paper mentioning both': ch6.silent, 'FDA use class': ch6.dtxsid.map(uc).map(lab6),
                   'FDA status flag': ch6.dtxsid.map(cf.fda_status_flag).fillna('none').str.replace('_', ' ').str.lower()})

txt = f'''# Tables

**Table 1. Chemical identity and ToxCast funnel.** The 221 "excluded" at the tier split are Tier 2 (kept for sensitivity analysis), and the 23 regulatory-flagged chemicals are kept in the primary analysis. The final analysis population (523 chemicals) is described in section 3.1.

{md(t1)}

**Table 2. Agreement between ToxCast activity and a compatible CTD record.** Cells show observations with a compatible CTD record over all observations in the group; Obs. = observations; CI = confidence interval (chemical-clustered bootstrap); kappa = Cohen's kappa, agreement beyond chance (0 = none, 1 = perfect).

{md(t2)}

**Table 3. Exploratory models of CTD representation (Primary + Related level).** Odds ratios of a compatible CTD record. Model A: activity only; B adds literature volume; C adds literature volume and curated gene count; D uses binary activity. OR = odds ratio; CI = confidence interval; SE = standard error; SD = standard deviation. Estimates are unstable; see Limitations.

{md(t3)}

**Table 4. Models with attention measured independently of CTD (Primary + Related level; post hoc).** Attention terms are log(1 + PubMed count), standardized: chemical (papers mentioning the chemical name), gene (papers linked to the gene) and pair (papers in both). Odds ratios (OR) of a compatible CTD record, with 95% confidence intervals (CI); SE = standard error; SD = standard deviation.\n\n{md(t4)}

**Table 5. Highest-ranked evidence-gap pairs at the strict level.** ToxCast-active chemical-gene observations with no CTD record of any kind, ranked by activity, number of endpoints and, for ties, little CTD literature. "PubMed papers mentioning both" counts PubMed titles and abstracts that contain both the chemical name and the gene symbol (0 means none found). The full ranked list is in the project repository.\n\n{md(t5)}

**Table 6. Chemicals with the most ToxCast-active genes that have no CTD record.** Counts are gene targets within this study's 198-gene panel; \"no PubMed paper mentioning both\" uses the direct title-and-abstract search. This is a list of where evidence is thinnest, not a ranking of hazard: broadly active chemicals such as curcumin may partly reflect assay interference, and activity is in vitro screening activity.\n\n{md(t6)}
'''
p = root/'paper'/'manuscript.md'; s = p.read_text()
a, b = '<!-- TABLES:START -->', '<!-- TABLES:END -->'
if a in s:
    s = s[:s.index(a)+len(a)] + '\n' + txt + '\n' + s[s.index(b):]
else:
    s = s.replace('# Figures', a + '\n' + txt + '\n' + b + '\n\n---\n\n# Figures', 1)
p.write_text(s); print('tables written')
