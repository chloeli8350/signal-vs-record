"""Evidence-flow figure for the conference paper (paper/conference/figures/figure_evidence_flow.png).

Counts (results/step13_identifier_only.csv, results/step28_text_comention.csv; Primary + Related level):
222 ToxCast-active observations -> 17 with a compatible CTD record, 205 without one.
Of the 205: 14 have a record of another relationship type only and 191 have no CTD record for the pair
(shown as text, because it is a different split of the same 205 than the co-mention split below).
Direct PubMed title/abstract co-mention for the 205 observations: 154 none, 33 with 1-4 papers, 18 with >=5.
Run from the repository root:  python3 paper/conference/make_evidence_flow_figure.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, PathPatch
from matplotlib.path import Path

INK, SEC = "#191919", "#666666"
BLUE, ORANGE = "#257de0", "#f47230"                           # categorical slots 1 and 2 of the default palette
OR_LIGHT, OR_MID, OR_DARK = "#f8be9d", "#f47230", "#b8470f"   # one hue, light -> dark = more literature

TOTAL, N_REC, N_NONE = 222, 17, 205
N_OTHER, N_NOREC = 14, 191
N0, N14, N5 = 154, 33, 18
assert N_REC + N_NONE == TOTAL and N_OTHER + N_NOREC == N_NONE and N0 + N14 + N5 == N_NONE

W, H = 7.0, 3.05
fig, ax = plt.subplots(figsize=(W, H))
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

GAP, TOP, NODE_W = 0.07, 2.62, 0.17
s = (2.30 - GAP) / TOTAL                # inches per observation, same scale in every column
X0, X1, X2 = 0.12, 2.55, 4.55           # left edges of the three node columns


def node(x, y_top, n, color):
    h = n * s
    ax.add_patch(Rectangle((x, y_top - h), NODE_W, h, fc=color, ec="white", lw=0.8, zorder=3))
    return y_top, y_top - h


def ribbon(xa, ya0, ya1, xb, yb0, yb1, color):
    xm = (xa + xb) / 2
    verts = [(xa, ya0), (xm, ya0), (xm, yb0), (xb, yb0), (xb, yb1), (xm, yb1), (xm, ya1), (xa, ya1), (xa, ya0)]
    codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), fc=color, ec="none", alpha=0.38, zorder=1))


for x, t in ((X0, f"{TOTAL} ToxCast-active observations\n(Primary + Related level)"), (X1 - 0.10, "Compatible CTD record?"),
             (X2 - 0.10, "PubMed co-mention\n(observations with no compatible record)")):
    ax.text(x, TOP + 0.12, t, fontsize=7.5, color=SEC, va="bottom", ha="left", linespacing=1.15)

# column 1: all active observations (neutral gray)
l_top, l_bot = node(X0, TOP, TOTAL, "#8c8c8c")

# column 2: compatible record vs none
m1 = node(X1, TOP, N_REC, BLUE)
m2 = node(X1, m1[1] - GAP, N_NONE, ORANGE)
a = l_top
for (seg, col, n) in ((m1, BLUE, N_REC), (m2, ORANGE, N_NONE)):
    ribbon(X0 + NODE_W, a, a - n * s, X1, seg[0], seg[1], col)
    a -= n * s
ax.text(X1 + NODE_W + 0.08, (m1[0] + m1[1]) / 2, f"{N_REC} (7.7%)  compatible CTD record", fontsize=7.5, color=INK, va="center")
# the 205 label sits in the wide ribbon to the left of the node; the 14/191 split is stated underneath
ax.text(0.85, m2[0] - 0.55, f"{N_NONE} (92.3%)\nno compatible record", fontsize=8, fontweight="bold", color=INK, va="top", linespacing=1.2, zorder=4)
ax.text(0.80, m2[0] - 1.10, f"{N_OTHER} record of another\nrelationship type only\n{N_NOREC} (86.0% of {TOTAL}) no CTD\nrecord for the pair", fontsize=6.9,
        color=INK, va="top", linespacing=1.2, zorder=4)

# column 3: co-mention split of the 205
y = m2[0]
r1 = node(X2, y, N0, OR_LIGHT); y = r1[1] - GAP
r2 = node(X2, y, N14, OR_MID); y = r2[1] - GAP
r3 = node(X2, y, N5, OR_DARK)
a = m2[0]
for (seg, col, n) in ((r1, OR_LIGHT, N0), (r2, OR_MID, N14), (r3, OR_DARK, N5)):
    ribbon(X1 + NODE_W, a, a - n * s, X2, seg[0], seg[1], col)
    a -= n * s
tx = X2 + NODE_W + 0.08
ax.text(tx, (r1[0] + r1[1]) / 2 + 0.10, f"{N0} (75%)", fontsize=7.8, fontweight="bold", color=INK, va="center")
ax.text(tx, (r1[0] + r1[1]) / 2 - 0.06, "no identifiable co-mention", fontsize=7.5, color=INK, va="center")
ax.text(tx, (r1[0] + r1[1]) / 2 - 0.20, "(literature gap)", fontsize=7.5, color=SEC, va="center")
ax.text(tx, (r2[0] + r2[1]) / 2, f"{N14} (16%)  1–4 papers", fontsize=7.5, color=INK, va="center")
ax.text(tx, (r3[0] + r3[1]) / 2, f"{N5} (9%)  ≥5 papers", fontsize=7.5, color=INK, va="center")
bx = 6.55
ax.plot([bx, bx + 0.05, bx + 0.05, bx], [r2[0], r2[0], r3[1], r3[1]], color=SEC, lw=0.8)
ax.text(bx + 0.09, (r2[0] + r3[1]) / 2 + 0.07, "co-mentioned,", fontsize=7, color=SEC, va="center")
ax.text(bx + 0.09, (r2[0] + r3[1]) / 2 - 0.07, "not curated", fontsize=7, color=SEC, va="center")
ax.text(bx + 0.09, (r2[0] + r3[1]) / 2 - 0.21, "(curation gap)", fontsize=7, color=SEC, va="center")

fig.savefig("paper/conference/figures/figure_evidence_flow.png", dpi=300, bbox_inches="tight", facecolor="white")
print("wrote paper/conference/figures/figure_evidence_flow.png")
