"""Figure 6 (evidence-coverage gap), rebuilt from saved results so every number traces to a file.
Run from the repo root:  python3 paper/ncisc_revision/make_fig6.py
Inputs : results/step13_identifier_only.csv  (panel A: 17 / 14 / 191 of 222 active observations)
         data/processed/obs_table_v1.csv + results/step28_text_comention.csv (panel B: the 205 active
         Primary+Related observations with no compatible record, split by title/abstract co-mention)
Output : paper/ncisc_revision/media/fig6_evidence_gap.png
"""
import os
import pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

a = pd.read_csv('results/step13_identifier_only.csv')
a = a[(a.scope == 'primary_related') & (a.strict_active == True)].iloc[0]
A = [int(a.ctd_same_relationship), int(a.identifier_only), int(a.no_ctd_record_for_pair)]
assert sum(A) == int(a.observations) == 222, A

o = pd.read_csv('data/processed/obs_table_v1.csv')
o = o[(o.scope == 'primary_related') & (o.A_strict > 0) & (o.y == 0)]
c = pd.read_csv('results/step28_text_comention.csv')[['dtxsid', 'gid', 'text_comention_n']]
m = o.merge(c, on=['dtxsid', 'gid'], how='left')
assert len(m) == 205 and m.text_comention_n.notna().all(), (len(m), m.text_comention_n.isna().sum())
n = m.text_comention_n
B = [int((n == 0).sum()), int(((n >= 1) & (n <= 4)).sum()), int((n >= 5).sum())]
print('A', A, 'B', B)

INK = '#222'
fig, axs = plt.subplots(2, 1, figsize=(9, 4.4))
def bar(ax, vals, cols, labs, total, xlabel, tag):
    left = 0
    for v, col, lab in zip(vals, cols, labs):
        ax.barh(0, v, left=left, color=col, edgecolor='white', height=0.6)
        ax.text(left + v / 2, 0, f'{v}', ha='center', va='center', fontsize=10, fontweight='bold',
                color='white' if col in ('#2166ac', '#d73027') else INK)
        left += v
    ax.set_xlim(0, total); ax.set_ylim(-0.5, 0.5); ax.set_yticks([])
    ax.set_xlabel(xlabel, fontsize=9)
    for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
    ax.text(-0.03, 1.05, tag, transform=ax.transAxes, fontsize=12, fontweight='bold')
bar(axs[0], A, ['#2166ac', '#92c5de', '#d73027'], None or ['', '', ''], 222,
    'ToxCast-active Primary + Related observations (n = 222)', 'A')
bar(axs[1], B, ['#f4a582', '#fddbc7', '#d6604d'], ['', '', ''], 205,
    'Active observations with no compatible CTD record (n = 205 = 14 + 191)', 'B')
from matplotlib.patches import Patch
h = [Patch(color='#2166ac', label='Compatible CTD record'), Patch(color='#92c5de', label='CTD record of other relationship type only'),
     Patch(color='#d73027', label='No CTD record for the pair'), Patch(color='#f4a582', label='No PubMed co-mention (title/abstract)'),
     Patch(color='#fddbc7', label='Co-mention in 1-4 papers'), Patch(color='#d6604d', label='Co-mention in 5 or more papers')]
fig.legend(handles=h, loc='lower center', ncol=3, fontsize=8, frameon=False)
fig.tight_layout(rect=(0, 0.14, 1, 1))
os.makedirs('paper/ncisc_revision/media', exist_ok=True)
fig.savefig('paper/ncisc_revision/media/fig6_evidence_gap.png', dpi=250)
