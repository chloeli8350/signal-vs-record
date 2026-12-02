"""Figure 1 for the revised paper: the authors' workflow figure (scripts/31_workflow_figure.py) with the
result box changed to the headline statistic used in the text (92% of active observations lack a compatible CTD record).
Run from the repo root:  python3 paper/ncisc_revision/make_fig1.py   Output: paper/ncisc_revision/media/fig1_workflow.png"""
import os
src = open('scripts/31_workflow_figure.py', encoding='utf-8').read()
old = "86% of active pairs have no CTD record (evidence gaps)"
assert src.count(old) == 1
src = src.replace(old, "92% of active observations lack a compatible CTD record")
src = src.replace("plt.savefig('figures/fig0_workflow.png'", "plt.savefig('paper/ncisc_revision/media/fig1_workflow.png'")
src = src.replace("; plt.savefig('figures/fig0_workflow.pdf',bbox_inches='tight')", "")
assert "savefig('figures/" not in src
os.makedirs('paper/ncisc_revision/media', exist_ok=True)
exec(compile(src, 'scripts/31_workflow_figure.py', 'exec'))
