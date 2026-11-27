#!/usr/bin/env python3
"""Step 26 figure (Amendment P): Figure 4 from results/step26_descriptive.csv and results/step26_auc.csv (no new analysis).
Run from the project root: python3 scripts/26_figure.py     Writes figures/fig4_attention.(png|pdf)"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
BLUE, ORANGE, GREY, INK, INK2, GRID = "#257de0", "#f47230", "#c9c9c9", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 150, "savefig.dpi": 300, "savefig.bbox": "tight"})
d = pd.read_csv("results/step26_descriptive.csv"); a = pd.read_csv("results/step26_auc.csv")
bands = d[d.group.str.startswith("pair_n")].copy()
fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.5), gridspec_kw={"width_ratios": [1, 1.1]})
x = range(len(bands)); labels = ["None", "1-4", "5 or more"]
ax[0].bar(x, bands.rate * 100, color=BLUE, width=0.55)
for i, r in enumerate(bands.itertuples()):
    ax[0].text(i, r.rate * 100 + 0.5, f"{r.rate*100:.1f}%\n{int(r.ctd_same_relationship)} of {int(r.observations):,}", ha="center", va="bottom", fontsize=8, color=INK)
ax[0].set_xticks(list(x)); ax[0].set_xticklabels(labels); ax[0].set_ylim(0, 20); ax[0].set_xlabel("Papers mentioning both the chemical and the gene")
ax[0].set_ylabel("Observations with a CTD record (%)"); ax[0].set_title("A. A CTD record is likelier where papers mention both", loc="left", fontsize=9)
ax[0].yaxis.grid(True, color=GRID); ax[0].set_axisbelow(True)
m = a[a.model.isin(["activity_only", "attention_only", "both"])].reset_index(drop=True)
names = ["Activity only", "Attention only", "Activity + attention"]
cols = [ORANGE, GREY, BLUE]
for i, r in m.iterrows():
    ax[1].errorbar(r.auc, i, xerr=[[r.auc - r.lo], [r.hi - r.auc]], fmt="o", color=cols[i], ecolor=cols[i], capsize=3, ms=6)
    ax[1].text(r.hi + 0.008, i, f"{r.auc:.3f}", va="center", fontsize=8, color=INK)
g = a[a.model == "gain_both_minus_attention"].iloc[0]
ax[1].set_yticks(range(3)); ax[1].set_yticklabels(names); ax[1].set_ylim(2.6, -0.6); ax[1].set_xlim(0.55, 0.85)
ax[1].set_xlabel("Cross-validated AUC (95% chemical-cluster bootstrap CI)"); ax[1].xaxis.grid(True, color=GRID); ax[1].set_axisbelow(True)
ax[1].set_title("B. Activity adds to attention in predicting a record", loc="left", fontsize=9)
ax[1].text(0.0, -0.30, f"Gain from adding activity to attention: {g.auc:.3f} (95% CI {g.lo:.3f} to {g.hi:.3f})", transform=ax[1].transAxes, fontsize=8, color=INK2, ha="left")
fig.tight_layout(); fig.savefig("figures/fig4_attention.png"); fig.savefig("figures/fig4_attention.pdf"); print("fig4 written")
