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
t1 = pd.DataFrame({'Stage': f.stage, 'In': f.n_in.map('{:,.0f}'.format), 'Retained': f.n_retained.map('{:,.0f}'.format),
                   'Excluded': f.n_excluded.map('{:,.0f}'.format)})

# Table 2: descriptive agreement (results/step13_2x2.csv)
d = pd.read_csv(R/'step13_2x2.csv')
d = d[(d.outcome == 'y') & (d.subset == 'all') & (d.activity_variant.isin(['strict', 'lenient', 'unfiltered']))]
lab = {'primary': 'Strict (Primary classes)', 'primary_related': 'Primary + Related (exploratory)'}
t2 = pd.DataFrame({'Level': d.scope.map(lab), 'Activity definition': d.activity_variant, 'Obs.': d.n.map('{:,}'.format),
                   'CTD record, active': d.active_y1.astype(str) + ' / ' + (d.active_y1 + d.active_y0).astype(str),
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
    rows.append({'Model': mod.replace('_', ' '), 'Term': names[term], 'Mixed model OR (95% CI)': cell.get('Mixed', ''),
                 'Logistic, clustered SE OR (95% CI)': cell.get('Clustered', '')})
t3 = pd.DataFrame(rows)


# Table 4: independent attention models (results/step23_models.csv)
m4 = pd.read_csv(R/'step23_models.csv'); m4 = m4[m4.set == 'main']
lab4 = {'M0_activity_only': 'M0: activity only', 'M1_plus_chem_attn': 'M1: + chemical attention', 'M3_plus_pair_attn': 'M3: + gene and pair attention'}
nm4 = {'A_within': 'Within-chemical activity (per 0.10)', 'A_chem_mean': 'Between-chemical activity (per 0.10)',
       'chem_z': 'Chemical attention (per SD)', 'gene_z': 'Gene attention (per SD)', 'pair_z': 'Pair attention (per SD)'}
rows4 = []
for mod in lab4:
    for term in nm4:
        g = m4[m4.model.str.startswith(mod) & (m4.term == term)]
        if g.empty: continue
        cell = {('Mixed' if 'mixed' in r.model else 'Clustered'): f'{r.OR:.2f} ({r.OR_lo:.2f}-{r.OR_hi:.2f})' for r in g.itertuples()}
        rows4.append({'Model': lab4[mod], 'Term': nm4[term], 'Mixed model OR (95% CI)': cell.get('Mixed', ''), 'Logistic, clustered SE OR (95% CI)': cell.get('Clustered', '')})
t4 = pd.DataFrame(rows4)

txt = f'''# Tables

**Table 1. Chemical identity and ToxCast funnel.** From `results/funnel.csv`. The 221 "excluded" at the tier split are Tier 2 (kept for sensitivity analysis), and the 23 regulatory-flagged chemicals are kept in the primary analysis (Amendment M). The final analysis population (523 chemicals) is described in section 3.1.

{md(t1)}

**Table 2. Agreement between ToxCast activity and a compatible CTD record.** From `results/step13_2x2.csv`. Cells show observations with a compatible CTD record over all observations in the group; confidence intervals are chemical-clustered bootstrap intervals.

{md(t2)}

**Table 3. Exploratory models of CTD representation (Primary + Related level).** From `results/step14_models.csv`. Odds ratios of a compatible CTD record. Model A: activity only; B adds literature volume; C adds literature volume and curated gene count; D uses binary activity. Estimates are unstable; see Limitations.

{md(t3)}

**Table 4. Models with attention measured independently of CTD (Primary + Related level; post hoc).** From `results/step23_models.csv`. Attention terms are log(1 + PubMed count), standardized: chemical (papers mentioning the chemical name), gene (papers linked to the gene) and pair (papers in both). Odds ratios of a compatible CTD record.\n\n{md(t4)}
'''
p = root/'paper'/'manuscript.md'; s = p.read_text()
a, b = '<!-- TABLES:START -->', '<!-- TABLES:END -->'
if a in s:
    s = s[:s.index(a)+len(a)] + '\n' + txt + '\n' + s[s.index(b):]
else:
    s = s.replace('# Figures', a + '\n' + txt + '\n' + b + '\n\n---\n\n# Figures', 1)
p.write_text(s); print('tables written')
