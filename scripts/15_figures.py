#!/usr/bin/env python3
"""Step 15: paper figures from the committed result tables (no new analysis).

Run from the project root:  python scripts/15_figures.py          (needs pandas + matplotlib)
Reads  results/step13_2x2.csv, results/step13_identifier_only.csv, results/step14_models.csv
Writes figures/fig1_coverage.(png|pdf), fig2_risk_difference.(png|pdf), fig3_models.(png|pdf)

Design: one axis per panel, thin marks, colour never carries meaning alone (legend + direct labels), fixed categorical slots
(blue = first series, orange = second, grey = no record), recessive grid. Values are not recomputed here.
"""
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RES = os.environ.get("RES_DIR", "results")
OUT = os.environ.get("FIG_DIR", "figures")
BLUE, ORANGE, GREY, INK, INK2, GRID = "#257de0", "#f47230", "#c9c9c9", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 150, "savefig.dpi": 300, "savefig.bbox": "tight"})
SCOPE = {"primary": "Strict level (Primary classes)", "primary_related": "Primary + Related classes (exploratory)"}


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(f"{OUT}/{name}.{ext}")
    plt.close(fig)


def fig1():
    d = pd.read_csv(f"{RES}/step13_identifier_only.csv")
    d["total"] = d.observations
    rows = []
    for scope in ["primary", "primary_related"]:
        for act in [True, False]:
            r = d[(d.scope == scope) & (d.strict_active == act)].iloc[0]
            rows.append((f"{SCOPE[scope].split(' (')[0]}\n{'ToxCast-active' if act else 'not active'} (n={int(r.total):,})",
                         r.ctd_same_relationship / r.total, r.identifier_only / r.total, r.no_ctd_record_for_pair / r.total))
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    for i, (lab, a, b, c) in enumerate(rows[::-1]):
        left = 0
        for v, col, nm in [(a, BLUE, "CTD record, same relationship"), (b, ORANGE, "CTD record for the pair, other relationship only"), (c, GREY, "no CTD record for the pair")]:
            ax.barh(i, v, left=left, color=col, height=0.55, edgecolor="white", linewidth=1.5, label=nm if i == 0 else None)
            if v >= 0.05:
                ax.text(left + v / 2, i, f"{v * 100:.0f}%", ha="center", va="center", fontsize=8, color=INK if col != BLUE else "white")
            left += v
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]])
    ax.set_xlim(0, 1); ax.set_xlabel("Share of chemical-gene-relationship observations")
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.28), ncol=1, frameon=False, fontsize=8)
    ax.set_title("Most ToxCast-active pairs have no compatible CTD record", loc="left", fontsize=10, color=INK)
    save(fig, "fig1_coverage")


def parse_ci(s):
    m = re.match(r"\s*(-?[\d.]+)\s*to\s*(-?[\d.]+)", str(s))
    return (float(m.group(1)), float(m.group(2))) if m else (None, None)


LABELS = [("strict", "y", "all", "All observations (primary definition)"), ("strict", "y", "relationship=activity", "Activity relationship only"),
          ("strict", "y", "relationship=binding", "Binding relationship only"), ("strict", "y", "S1 chemicals with human gene interactions", "Chemicals with any CTD gene record (S1)"),
          ("strict", "y", "S2 identifier-confirmed links", "Identifier-confirmed chemical links (S2)"), ("strict", "y", "N>=2", "At least 2 evaluable endpoints"),
          ("strict", "y_simple", "all", "CTD records without compound interactions"), ("lenient", "y", "all", "Lenient activity (cytotoxicity-uncertain included)"),
          ("unfiltered", "y", "all", "Unfiltered activity (no cytotoxicity filter)")]


def fig2():
    d = pd.read_csv(f"{RES}/step13_2x2.csv")
    fig, axes = plt.subplots(2, 1, figsize=(7.2, 7.0), sharex=False)
    for ax, scope in zip(axes, ["primary", "primary_related"]):
        pts = []
        for var, out, sub, lab in LABELS:
            r = d[(d.scope == scope) & (d.activity_variant == var) & (d.outcome == out) & (d["subset"] == sub)]
            if r.empty:
                continue
            r = r.iloc[0]
            lo, hi = parse_ci(r.risk_diff_boot_ci)
            if lo is None or pd.isna(r.risk_diff):
                continue
            pts.append((lab, r.risk_diff, lo, hi, int(r.n)))
        for i, (lab, est, lo, hi, n) in enumerate(pts[::-1]):
            ax.plot([lo, hi], [i, i], color=BLUE, lw=2, solid_capstyle="round")
            ax.plot(est, i, "o", color=BLUE, ms=7, mec="white", mew=1.5)
        ax.axvline(0, color=INK2, lw=1)
        ax.set_yticks(range(len(pts))); ax.set_yticklabels([f"{p[0]} (n={p[4]:,})" for p in pts[::-1]], fontsize=8)
        ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
        ax.set_title(SCOPE[scope], loc="left", fontsize=9.5, color=INK)
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(6)); ax.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%.2f"))
        ax.set_xlabel("Risk difference, active minus not active (95% chemical-clustered bootstrap CI)")
    fig.tight_layout(h_pad=2.0)
    save(fig, "fig2_risk_difference")


def fig3():
    d = pd.read_csv(f"{RES}/step14_models.csv")
    d["type"] = d.model.str.split(" \\| ").str[1].map(lambda s: "Mixed model" if s.startswith("mixed") else "Logistic, chemical-clustered SE")
    d["m"] = d.model.str.split(" \\| ").str[0]
    names = {"A_main": "A", "B_plus_literature": "B (+ literature)", "C_plus_lit_genes": "C (+ literature, genes)", "D_binary_active": "D (binary active)"}
    rows = []
    for term, title, ms in [("A_within", "Within-chemical activity, per +0.10", ["A_main", "B_plus_literature", "C_plus_lit_genes"]),
                            ("A_chem_mean", "Between-chemical activity, per +0.10", ["A_main", "B_plus_literature", "C_plus_lit_genes"]),
                            ("active", "ToxCast-active (binary)", ["D_binary_active"]),
                            ("lit", "Literature volume, per SD", ["B_plus_literature", "C_plus_lit_genes", "D_binary_active"])]:
        for m in ms:
            rows.append((term, title, m))
    fig, ax = plt.subplots(figsize=(7.4, 5.6))
    ypos, ylabs, last = [], [], None
    y = 0
    for term, title, m in rows[::-1]:
        for typ, col, off in [("Mixed model", BLUE, 0.13), ("Logistic, chemical-clustered SE", ORANGE, -0.13)]:
            r = d[(d.term == term) & (d.m == m) & (d.type == typ)]
            if r.empty:
                continue
            r = r.iloc[0]
            ax.plot([r.OR_lo, r.OR_hi], [y + off, y + off], color=col, lw=2, solid_capstyle="round")
            ax.plot(r.OR, y + off, "o", color=col, ms=7, mec="white", mew=1.5, label=typ if typ not in [t.get_label() for t in ax.lines] else None)
        ypos.append(y); ylabs.append(f"{title} - model {names[m]}"); y += 1
    ax.axvline(1, color=INK2, lw=1); ax.set_xscale("log")
    ax.set_xticks([0.3, 0.5, 1, 2, 4, 10]); ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.set_yticks(ypos); ax.set_yticklabels(ylabs, fontsize=7.5)
    ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_xlabel("Odds ratio of a compatible CTD record (95% CI, log scale)")
    h, l = ax.get_legend_handles_labels()
    seen = dict(zip(l, h)); ax.legend(seen.values(), seen.keys(), loc="upper right", frameon=False, fontsize=8)
    ax.set_title("Exploratory models: no clear within-chemical association;\nbetween-chemical association weakens with literature volume", loc="left", fontsize=9.5, color=INK)
    save(fig, "fig3_models")


if __name__ == "__main__":
    fig1(); fig2(); fig3()
    print(f"Wrote figures to {OUT}/ (png and pdf)")
