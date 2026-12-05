#!/usr/bin/env python3
"""Step 38 (post hoc, exploratory): within-gene check, pathway roll-up and mixture convergence.

Part A  Within-gene discrimination: for genes with >=10 active and >=10 inactive cells, AUC of the step 36
        out-of-fold logistic predictions across chemicals (the gene-prior baseline is constant within a gene, AUC 0.5).
Part B  Mixtures defined by shared FDA technical-effect term (co-use class; NOT real product formulations).
        Chemicals: those with >=1 sensitivity-active gene. For each term with >=8 chemicals, sample mixtures of size 5.
        Convergence = number of Reactome pathways hit by >=2 chemicals in the mixture.
        Comparison 1: same-class mixtures vs random cross-class mixtures (same sizes).
        Comparison 2: gene-label permutation null per mixture (keeps each chemical's number of hit genes).
        Comparison 3: how well out-of-fold predicted actives reproduce the observed convergence ranking.
Outputs: results/step38_within_gene_auc.csv, results/step38_mixture_convergence.csv,
         results/step38_mixture_summary.csv, results/step38_example_mixture.csv
"""
import numpy as np, pandas as pd, re, warnings
from sklearn.metrics import roc_auc_score
from scipy.stats import spearmanr

warnings.filterwarnings("ignore")
rng = np.random.default_rng(38)
pred = pd.read_csv("results/step36_cell_predictions.csv")

# ---- Part A
rows = []
for g, d in pred.groupby("ncbi_gene_id"):
    if d.y.sum() >= 10 and (len(d) - d.y.sum()) >= 10:
        rows.append(dict(ncbi_gene_id=g, n=len(d), n_active=int(d.y.sum()),
                         auc_full=roc_auc_score(d.y, d.p_logistic)))
W = pd.DataFrame(rows); W.to_csv("results/step38_within_gene_auc.csv", index=False)
print(f"Part A: {len(W)} genes, median within-gene AUC {W.auc_full.median():.3f} "
      f"(IQR {W.auc_full.quantile(.25):.3f}-{W.auc_full.quantile(.75):.3f}); share >0.5: {(W.auc_full>0.5).mean():.2f}")

# ---- Pathways
R = pd.read_csv("data/external/NCBI2Reactome.txt", sep="\t", header=None,
                names=["gene", "pid", "url", "name", "ev", "sp"], dtype=str)
R = R[R.sp == "Homo sapiens"].copy(); R["g"] = pd.to_numeric(R.gene, errors="coerce")
genes = sorted(pred.ncbi_gene_id.unique())
G2P = {g: set(s) for g, s in R[R.g.isin(genes)].groupby("g").pid}
pname = R.drop_duplicates("pid").set_index("pid").name.to_dict()

# ---- Use classes
fda = pd.read_csv("results/fda_dsstox_join.csv", dtype=str, encoding="cp1252")
fda = fda[fda["dtxsid_clean"].notna()].copy()
fda["te"] = fda["Used for (Technical Effect)"].fillna("").str.upper().str.replace(r"<BR\s*/?>", ";", regex=True)
terms = {}
for d, te in zip(fda.dtxsid_clean, fda.te):
    for t in re.split(r"[;,]", te):
        t = t.strip()
        if t: terms.setdefault(t, set()).add(d)

act = pred[pred.y == 1]
hit = {c: set(g.ncbi_gene_id) for c, g in act.groupby("dtxsid")}
chems = sorted(hit)
phit = {c: set().union(*[G2P.get(g, set()) for g in hit[c]]) for c in chems}

def conv(mix, hits):
    cnt = {}
    for c in mix:
        for p in hits[c]: cnt[p] = cnt.get(p, 0) + 1
    return sum(v >= 2 for v in cnt.values())

def perm_null(mix, nperm=100):
    """Shuffle which genes each chemical hits (keeping counts) and recompute convergence."""
    out = []
    for _ in range(nperm):
        h = {}
        for c in mix:
            gs = rng.choice(genes, len(hit[c]), replace=False)
            h[c] = set().union(*[G2P.get(g, set()) for g in gs])
        out.append(conv(mix, h))
    return np.array(out)

K, NMIX = 5, 200
res = []
usable = {t: sorted(s & set(chems)) for t, s in terms.items() if len(s & set(chems)) >= 8}
print(f"Part B: {len(usable)} use terms with >=8 active chemicals")
for t, cl in usable.items():
    for i in range(NMIX):
        m = list(rng.choice(cl, K, replace=False)); r = list(rng.choice(chems, K, replace=False))
        res.append(dict(term=t, n_class=len(cl), same_class=conv(m, phit), random_mix=conv(r, phit)))
Dm = pd.DataFrame(res)
S = Dm.groupby(["term", "n_class"]).agg(same=("same_class", "mean"), rand=("random_mix", "mean")).reset_index()
S["diff"] = S.same - S.rand
# paired bootstrap over mixtures for each term
cis = []
for t, d in Dm.groupby("term"):
    v = (d.same_class - d.random_mix).values
    b = [rng.choice(v, len(v)).mean() for _ in range(500)]
    cis.append((t, *np.percentile(b, [2.5, 97.5])))
S = S.merge(pd.DataFrame(cis, columns=["term", "diff_lo", "diff_hi"]), on="term").sort_values("diff", ascending=False)
S.to_csv("results/step38_mixture_summary.csv", index=False)
Dm.to_csv("results/step38_mixture_convergence.csv", index=False)
print(S.round(2).head(12).to_string(index=False))
print(f"Overall same-class {Dm.same_class.mean():.2f} vs random {Dm.random_mix.mean():.2f}; terms with CI above 0: {(S.diff_lo>0).sum()} of {len(S)}")

# permutation null on a subsample of mixtures (same-class)
sub = Dm.sample(min(300, len(Dm)), random_state=1)
z = []
for t, d in sub.groupby("term"):
    cl = usable[t]
    for _ in range(len(d)):
        m = list(rng.choice(cl, K, replace=False)); o = conv(m, phit); nl = perm_null(m, 50)
        z.append((o, nl.mean(), (nl >= o).mean()))
z = np.array(z)
print(f"Perm null: observed convergence {z[:,0].mean():.2f} vs permuted {z[:,1].mean():.2f}; share of mixtures with p<0.05: {(z[:,2]<0.05).mean():.2f}")
pd.DataFrame({"observed": z[:, 0], "perm_mean": z[:, 1], "p": z[:, 2]}).to_csv("results/step38_perm_null.csv", index=False)

# ---- Part C predicted vs observed convergence ranking
thr = np.sort(pred.p_logistic.values)[::-1][int(pred.y.sum())]
pa = pred[pred.p_logistic > thr]
phit_pred = {c: set().union(*[G2P.get(g, set()) for g in set(d.ncbi_gene_id)]) for c, d in pa.groupby("dtxsid")}
for c in chems: phit_pred.setdefault(c, set())
oc, pc = [], []
for t, cl in usable.items():
    for _ in range(60):
        m = list(rng.choice(cl, K, replace=False)); oc.append(conv(m, phit)); pc.append(conv(m, phit_pred))
rho = spearmanr(oc, pc)
print(f"Predicted vs observed convergence across mixtures: Spearman {rho.correlation:.2f} (n={len(oc)})")
pd.DataFrame([dict(spearman=rho.correlation, p=rho.pvalue, n=len(oc), threshold=thr)]).to_csv("results/step38_pred_vs_obs.csv", index=False)

# ---- Worked example mixture: best-converging same-class mixture
t0 = S.iloc[0].term; cl = usable[t0]
best = max((list(rng.choice(cl, K, replace=False)) for _ in range(300)), key=lambda m: conv(m, phit))
cnt = {}
for c in best:
    for p in phit[c]: cnt.setdefault(p, []).append(c)
ex = pd.DataFrame([dict(term=t0, pathway=pname.get(p, p), n_chemicals=len(v), chemicals=";".join(v))
                   for p, v in cnt.items() if len(v) >= 2]).sort_values("n_chemicals", ascending=False)
ex.to_csv("results/step38_example_mixture.csv", index=False)
print(ex.head(8).to_string(index=False))
