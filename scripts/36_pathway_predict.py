#!/usr/bin/env python3
"""Step 36 (post hoc, exploratory): predict ToxCast Category A gene-specific activity for chemicals
the model has never seen, and compare with simple baselines.

Unit: chemical-gene cell with at least one evaluable Category A result.
Label: sensitivity_gene_specific_active (any endpoint for that gene active, cytotoxicity-filtered by the
looser sensitivity rule). Split: 5-fold, grouped by chemical, repeated with 3 seeds.
Features (all computed without the held-out label of the cell being predicted):
  - gene prior (training chemicals only)
  - chemical's activity on its OTHER tested genes (count, rate)
  - chemical's activity on genes that share a Reactome pathway with the target gene (other genes only)
  - chemical's Category B (broad assay) profile: active count and rate by assay source
Outputs: results/step36_predict_metrics.csv, results/step36_cell_predictions.csv
"""
import numpy as np, pandas as pd, warnings
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score, average_precision_score

warnings.filterwarnings("ignore")
rng = np.random.default_rng(36)
es = pd.read_csv("data/processed/toxcast_endpoint_states_cytotox_v1.csv", low_memory=False)
A = es[es.category == "A"].copy()
B = es[es.category == "B"].copy()
A["g"] = pd.to_numeric(A.ncbi_gene_id, errors="coerce")
A = A[A.g.notna() & A.activity_state.isin(["active", "inactive_evaluable"])]
A["y"] = A.sensitivity_gene_specific_active.astype(str).isin(["True", "1", "1.0"]).astype(int)
cell = A.groupby(["dtxsid", "g"], as_index=False).y.max()
chems = sorted(cell.dtxsid.unique())
genes = sorted(cell.g.unique())
ci = {c: i for i, c in enumerate(chems)}
gi = {g: i for i, g in enumerate(genes)}
M = np.full((len(chems), len(genes)), np.nan)
for c, g, y in cell[["dtxsid", "g", "y"]].itertuples(index=False):
    M[ci[c], gi[g]] = y

# Reactome gene-gene sharing (genes sharing any pathway)
R = pd.read_csv("data/external/NCBI2Reactome.txt", sep="\t", header=None,
                names=["gene", "pid", "url", "name", "ev", "sp"], dtype=str)
R = R[R.sp == "Homo sapiens"]
R["g"] = pd.to_numeric(R.gene, errors="coerce")
R = R[R.g.isin(genes)]
P = {g: set(s) for g, s in R.groupby("g").pid}
share = np.zeros((len(genes), len(genes)), bool)
for i, g in enumerate(genes):
    for j, h in enumerate(genes):
        if i != j and P.get(g, set()) & P.get(h, set()):
            share[i, j] = True

# Category B profile per chemical
B["act"] = (B.activity_state == "active").astype(int)
B["ev"] = B.activity_state.isin(["active", "inactive_evaluable"]).astype(int)
src = B.groupby(["dtxsid", "assay_source"]).agg(a=("act", "sum"), e=("ev", "sum")).reset_index()
bf = src.pivot(index="dtxsid", columns="assay_source", values="a").reindex(chems).fillna(0)
bf.columns = ["B_act_" + str(c) for c in bf.columns]
bf["B_act_total"] = bf.sum(axis=1)
tot_e = src.groupby("dtxsid").e.sum().reindex(chems).fillna(0)
bf["B_rate"] = bf.B_act_total / tot_e.clip(lower=1)
bf = bf.values.astype(float)

rows = [(ci[c], gi[g], y) for c, g, y in cell[["dtxsid", "g", "y"]].itertuples(index=False)]
rows = np.array(rows)
n = len(rows)
print(f"chemicals {len(chems)}, genes {len(genes)}, cells {n}, active cells {int(rows[:,2].sum())}")

def feats(idx, train_chems_mask):
    """Feature matrix for cells idx; gene prior uses training chemicals only."""
    gp = np.array([np.nanmean(M[train_chems_mask, j]) if np.isfinite(M[train_chems_mask, j]).any() else 0
                   for j in range(len(genes))])
    X = []
    for k in idx:
        c, g, _ = rows[k]
        c, g = int(c), int(g)
        other = np.isfinite(M[c]).copy(); other[g] = False
        n_o = other.sum()
        a_o = np.nansum(M[c][other]) if n_o else 0
        sh = other & share[g]
        n_s = sh.sum(); a_s = np.nansum(M[c][sh]) if n_s else 0
        X.append([gp[g], n_o, a_o, a_o / n_o if n_o else 0, n_s, a_s, a_s / n_s if n_s else 0, *bf[c]])
    return np.array(X, float)

def boot_ci(y, p, chem_ids, fn, nb=300):
    u = np.unique(chem_ids); idxs = {c: np.where(chem_ids == c)[0] for c in u}
    out = []
    for _ in range(nb):
        s = rng.choice(u, len(u))
        ii = np.concatenate([idxs[c] for c in s])
        if y[ii].min() == y[ii].max(): continue
        out.append(fn(y[ii], p[ii]))
    return np.percentile(out, [2.5, 97.5])

models = {
    "baseline_gene_prior": None,
    "logistic": lambda: LogisticRegression(max_iter=2000, C=0.5),
    "grad_boost": lambda: HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200, random_state=0),
}
cols = {"baseline_gene_prior": [0]}
preds = {k: np.zeros(n) for k in models}
cnt = np.zeros(n)
for seed in range(3):
    perm = rng.permutation(len(chems)); fold_of = {c: perm_i % 5 for perm_i, c in enumerate(perm)}
    f = np.array([fold_of[int(c)] for c in rows[:, 0]])
    for k in range(5):
        tr, te = np.where(f != k)[0], np.where(f == k)[0]
        mask = np.zeros(len(chems), bool); mask[np.unique(rows[tr, 0].astype(int))] = True
        Xtr, Xte = feats(tr, mask), feats(te, mask)
        ytr = rows[tr, 2]
        for name, mk in models.items():
            if mk is None:
                p = Xte[:, 0]
            else:
                mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
                m = mk(); m.fit((Xtr - mu) / sd, ytr); p = m.predict_proba((Xte - mu) / sd)[:, 1]
            preds[name][te] += p
        cnt[te] += 1
y = rows[:, 2]; cid = rows[:, 0].astype(int)
res = []
for name in models:
    p = preds[name] / cnt
    auc, ap = roc_auc_score(y, p), average_precision_score(y, p)
    lo, hi = boot_ci(y, p, cid, roc_auc_score); alo, ahi = boot_ci(y, p, cid, average_precision_score)
    res.append(dict(model=name, auc=auc, auc_lo=lo, auc_hi=hi, pr_auc=ap, pr_lo=alo, pr_hi=ahi, base_rate=y.mean()))
    print(f"{name:22s} AUC {auc:.3f} ({lo:.3f}-{hi:.3f})  PR-AUC {ap:.3f} ({alo:.3f}-{ahi:.3f})")
pd.DataFrame(res).to_csv("results/step36_predict_metrics.csv", index=False)
out = pd.DataFrame({"dtxsid": [chems[int(c)] for c in rows[:, 0]], "ncbi_gene_id": [int(genes[int(g)]) for g in rows[:, 1]],
                    "y": y, **{f"p_{k}": preds[k] / cnt for k in models}})
out.to_csv("results/step36_cell_predictions.csv", index=False)
