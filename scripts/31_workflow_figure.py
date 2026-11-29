"""Figure 1: study workflow and population funnel (numbers from Table 1 / results). Writes figures/fig0_workflow.png/pdf."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
BLUE,ORG,GREY,INK='#2780e0','#f47530','#c9c9c9','#222'
fig,ax=plt.subplots(figsize=(11,6.6)); ax.set_xlim(0,100); ax.set_ylim(0,62); ax.axis('off')
def box(x,y,w,h,txt,fc='white',ec=INK,fs=8.6,bold=False):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.25,rounding_size=0.8',fc=fc,ec=ec,lw=1.2))
    ax.text(x+w/2,y+h/2,txt,ha='center',va='center',fontsize=fs,color=INK,fontweight='bold' if bold else 'normal',linespacing=1.25)
def arr(x1,y1,x2,y2): ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=11,color=INK,lw=1.1))
ax.text(1,60,'A. Chemicals (FDA inventories)',fontsize=10,fontweight='bold',color=INK)
fun=[('3,885 FDA records with a CAS number',56.5),('3,495 unique chemicals',49.5),('2,941 defined chemicals matched to one\nDSSTox record (complex materials removed)',42.5),('2,720 Tier 1 chemicals (exact identity)\n221 Tier 2 kept for sensitivity analysis',35.5),('786 with an eligible ToxCast gene-specific\nassay (831 had any ToxCast data)',28.5),('523 chemicals also linked to CTD\n= analysis population',21.5)]
for i,(t,y) in enumerate(fun):
    box(1,y-2.4,31,4.8,t,fc='#e8f1fc' if i<5 else BLUE,fs=8.2,bold=(i==5)); 
    if i<5: arr(16.5,y-2.4,16.5,fun[i+1][1]+2.4)
ax.text(38,60,'B. Two sources, compared per chemical-gene pair',fontsize=10,fontweight='bold',color=INK)
box(38,50,29,8,'ToxCast (EPA): 292 gene-specific\nassays, 198 human genes. Active or\nnot active per pair\n(cytotoxicity-burst filtered)',fc='#e8f1fc',fs=8)
box(70,50,29,8,'CTD (curated literature): human\nchemical-gene records,\ntyped as binding or activity',fc='#fdeee5',fs=8)
box(38,38.5,61,8,'6,115 chemical-gene-relationship observations\n(454 at the strict level): same relationship type on both sides',fc='white',bold=True)
arr(52,50,60,46.5); arr(84,50,76,46.5)
box(38,27,61,8,'Outcome: is there a CTD record of the same relationship?\nCompared between ToxCast-active and not-active observations',fc='white')
arr(68.5,38.5,68.5,35)
ax.text(38,24.2,'C. Checks',fontsize=10,fontweight='bold',color=INK)
chk=[('Strict-level\ndescriptive test',38),('Permutation and\nbootstrap by chemical',52.5),('Sensitivity and\nvalidation (11 checks)',67),('Independent PubMed\nattention (post hoc)',81.5)]
for t,x in chk: box(x,14,13.6,7,t,fc='#f2f2f2',fs=7.8)
arr(68.5,27,68.5,22)
box(38,3.5,61,7,'Result: weak agreement, mostly at the chemical level;\n86% of active pairs have no CTD record (evidence gaps)',fc=ORG,bold=True,fs=8.6)
arr(68.5,14,68.5,10.5)
plt.savefig('figures/fig0_workflow.png',dpi=200,bbox_inches='tight'); plt.savefig('figures/fig0_workflow.pdf',bbox_inches='tight')
