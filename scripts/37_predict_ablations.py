#!/usr/bin/env python3
"""Step 37 (post hoc, exploratory): ablations for step 36.

Configurations (logistic regression, 5-fold chemical-grouped CV, 3 seeds, same as step 36):
  baseline        gene prior only
  full            gene prior + other-gene activity + same-pathway activity + broad-assay (Category B) profile
  no_pathway      full minus the same-pathway features
  cold_start      gene prior + broad-assay profile only (the chemical's own Category A results are NOT used)
  other_genes     gene prior + other-gene activity only
Run for two labels: sensitivity (primary in step 36) and strict.
Reports AUC and PR-AUC with chemical-clustered bootstrap 95% CIs, and paired AUC differences.
Output: results/step37_ablations.csv, results/step37_paired_differences.csv
"""
import numpy as np, pandas as pd, warnings
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score

warnings.filterwarnings("ignore")
es = pd.read_csv("data/processed/toxcast_endpoint_states_cytotox_v1.csv", low_memory=False)
R0 = pd.read_csv("data/external/NCBI2Reactome.txt", sep="\t", header=None,
                 names=["gene", "pid", "url", "name", "ev", "sp"], dtype=str)
R0 = R0[R0.sp == "Homo sapiens"].copy(); R0["g"] = pd.to_numeric(R0.gene, errors="coerce")

B = es[es.category == "B"].copy()
B["act"] = (B.activity_state == "active").astype(int)
B["ev"] = B.activity_state.isin(["active", "inactive_evaluable"]).astype(int)
src = B.groupby(["dtxsid", "assay_source"]).agg(a=("act", "sum"), e=("ev", "sum")).reset_index()

CFG = {"baseline": [0], "full": None, "no_pathway": "nopath", "cold_start": "cold", "other_genes": [0, 1, 2, 3]}


def run(label_col, nboot=400, nseeds=3):
    rng = np.random.default_rng(37)
    A = es[es.category == "A"].copy()
    A["g"] = pd.to_numeric(A.ncbi_gene_id, errors="coerce")
    A = A[A.g.notna() & A.activity_state.isin(["active", "inactive_evaluable"])]
    A["y"] = A[label_col].astype(str).isin(["True", "1", "1.0"]).astype(int)
    cell = A.groupby(["dtxsid", "g"], as_index=False).y.max()
    chems = sorted(cell.dtxsid.unique()); genes = sorted(cell.g.unique())
    ci = {c: i for i, c in enumerate(chems)}; gi = {g: i for i, g in enumerate(genes)}
    M = np.full((len(chems), len(genes)), np.nan)
    for c, g, y in cell[["dtxsid", "g", "y"]].itertuples(index=False):
        M[ci[c], gi[g]] = y
    Rg = R0[R0.g.isin(genes)]
    P = {g: set(s) for g, s in Rg.groupby("g").pid}
    share = np.array([[i != j and bool(P.get(g, set()) & P.get(h, set())) for j, h in enumerate(genes)]
                      for i, g in enumerate(genes)])
    bf = src.pivot(index="dtxsid", columns="assay_source", values="a").reindex(chems).fillna(0)
    bf["tot"] = bf.sum(axis=1)
    bf["rate"] = bf.tot / src.groupby("dtxsid").e.sum().reindex(chems).fillna(0).clip(lower=1)
    bf = bf.values.astype(float)
    rows = np.array([(ci[c], gi[g], y) for c, g, y in cell[["dtxsid", "g", "y"]].itertuples(index=False)])
    n = len(rows); y = rows[:, 2]; cid = rows[:, 0].astype(int)
    nB = bf.shape[1]

    def feats(idx, mask):
        gp = np.array([np.nanmean(M[mask, j]) if np.isfinite(M[mask, j]).any() else 0 for j in range(len(genes))])
        X = []
        for k in idx:
            c, g = int(rows[k, 0]), int(rows[k, 1])
            other = np.isfinite(M[c]).copy(); other[g] = False
            n_o = other.sum(); a_o = np.nansum(M[c][other]) if n_o else 0
            sh = other & share[g]; n_s = sh.sum(); a_s = np.nansum(M[c][sh]) if n_s else 0
            X.append([gp[g], n_o, a_o, a_o / n_o if n_o else 0, n_s, a_s, a_s / n_s if n_s else 0, *bf[c]])
        return np.array(X, float)

    def cols(name):
        c = CFG[name]
        allc = list(range(7 + nB))
        if c is None: return allc
        if c == "nopath": return [0, 1, 2, 3] + list(range(7, 7 + nB))
        if c == "cold": return [0] + list(range(7, 7 + nB))
        return c

    preds = {k: np.zeros(n) for k in CFG}; cnt = np.zeros(n)
    for seed in range(nseeds):
        perm = rng.permutation(len(chems)); fold_of = {c: i % 5 for i, c in enumerate(perm)}
        f = np.array([fold_of[int(c)] for c in cid])
        for k in range(5):
            tr, te = np.where(f != k)[0], np.where(f == k)[0]
            mask = np.zeros(len(chems), bool); mask[np.unique(cid[tr])] = True
            Xtr, Xte = feats(tr, mask), feats(te, mask)
            for name in CFG:
                cc = cols(name)
                if name == "baseline":
                    p = Xte[:, 0]
                else:
                    a, b = Xtr[:, cc], Xte[:, cc]; mu, sd = a.mean(0), a.std(0) + 1e-9
                    m = LogisticRegression(max_iter=3000, C=0.5).fit((a - mu) / sd, y[tr])
                    p = m.predict_proba((b - mu) / sd)[:, 1]
                preds[name][te] += p
            cnt[te] += 1
    for k in preds: preds[k] /= cnt

    u = np.unique(cid); idxs = {c: np.where(cid == c)[0] for c in u}
    boots = [np.concatenate([idxs[c] for c in rng.choice(u, len(u))]) for _ in range(nboot)]
    def ci(fn, p):
        v = [fn(y[b], p[b]) for b in boots if y[b].min() != y[b].max()]
        return np.percentile(v, [2.5, 97.5])
    out = []
    for name in CFG:
        p = preds[name]
        lo, hi = ci(roc_auc_score, p); alo, ahi = ci(average_precision_score, p)
        out.append(dict(label=label_col, model=name, n_cells=n, n_active=int(y.sum()), n_chems=len(chems),
                        auc=roc_auc_score(y, p), auc_lo=lo, auc_hi=hi,
                        pr_auc=average_precision_score(y, p), pr_lo=alo, pr_hi=ahi, base_rate=y.mean()))
    diffs = []
    for a, b in [("full", "baseline"), ("cold_start", "baseline"), ("full", "no_pathway"), ("full", "cold_start")]:
        d = [roc_auc_score(y[bb], preds[a][bb]) - roc_auc_score(y[bb], preds[b][bb]) for bb in boots if y[bb].min() != y[bb].max()]
        diffs.append(dict(label=label_col, a=a, b=b, auc_diff=roc_auc_score(y, preds[a]) - roc_auc_score(y, preds[b]),
                          lo=np.percentile(d, 2.5), hi=np.percentile(d, 97.5)))
    return out, diffs


res, dif = [], []
for lab in ["sensitivity_gene_specific_active", "strict_gene_specific_active"]:
    o, d = run(lab); res += o; dif += d
R = pd.DataFrame(res); D = pd.DataFrame(dif)
R.to_csv("results/step37_ablations.csv", index=False); D.to_csv("results/step37_paired_differences.csv", index=False)
print(R[["label", "model", "n_active", "auc", "auc_lo", "auc_hi", "pr_auc"]].round(3).to_string(index=False))
print(D.round(3).to_string(index=False))
