#!/usr/bin/env python3
"""Step 39 (post hoc, exploratory): false reassurance of four assistants on ToxCast-active chemical-gene observations.

Population: 6,115 analysable observations (primary_related, analyzable_strict). "Active" = A_strict > 0 (222 observations).
Each assistant answers REASSURE ("no known effect") or FLAG (known effect, or needs a person).
  lookup          REASSURE iff no CTD record of any kind (y==0 and identifier_only==0). Fixed rule.
  model_only      REASSURE iff out-of-fold model probability < tau (step 36 logistic; held-out chemicals).
  model_record    model_only AND no CTD record of any kind.
  evidence_aware  model_record AND the pair has at least `a` PubMed co-mentions (silence is only informative
                  when the pair has been written about). Otherwise the case goes to a person.
False-reassurance rate (FRR) = share of active observations that are REASSURED. Review load = share of ALL observations flagged.
Thresholds (tau, a) are chosen on training chemicals only (smallest review load with training FRR <= target) and applied
to held-out chemicals; 5-fold chemical-grouped, 10 repeats. CIs: bootstrap over chemicals.
Scenario: the model sees the chemical's other assay results (partially tested chemical), as in step 36.
Outputs: results/step39_assistants.csv, results/step39_candidates.csv, results/step39_frontier.csv
"""
import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
rng = np.random.default_rng(39)

o = pd.read_csv("data/processed/obs_table_v1.csv", low_memory=False)
o = o[(o.scope == "primary_related") & o.analyzable_strict].copy()
pr = pd.read_csv("results/step36_cell_predictions.csv")[["dtxsid", "ncbi_gene_id", "p_logistic"]]
at = pd.read_csv("data/processed/pubmed_attention_v1.csv")
d = o.merge(pr, left_on=["dtxsid", "gid"], right_on=["dtxsid", "ncbi_gene_id"], how="left") \
     .merge(at, on=["dtxsid", "gid"], how="left")
assert d.p_logistic.notna().all()
d["pair_n"] = d.pair_n.fillna(0)
d["active"] = (d.A_strict > 0).astype(int)
d["rec_any"] = ((d.y == 1) | (d.identifier_only == 1)).astype(int)
d["rec_compat"] = (d.y == 1).astype(int)
print(f"obs {len(d)}, active {d.active.sum()}, active with no record of any kind {((d.active==1)&(d.rec_any==0)).sum()}, "
      f"active without compatible record {((d.active==1)&(d.rec_compat==0)).sum()}")

p = d.p_logistic.values; act = d.active.values.astype(bool); rec = d.rec_any.values.astype(bool); pn = d.pair_n.values
chem = d.dtxsid.values; uc = np.unique(chem)
TAUS = np.linspace(0, 1, 201); AS = [0, 1, 3, 10, 30]
tau_grid = np.unique(np.quantile(p, np.linspace(0, 1, 201)))

def reassure(kind, tau, a, idx):
    if kind == "model_only": return p[idx] < tau
    if kind == "model_record": return (p[idx] < tau) & ~rec[idx]
    return (p[idx] < tau) & ~rec[idx] & (pn[idx] >= a)

def choose(kind, idx, target):
    best = None
    for tau in tau_grid:
        for a in (AS if kind == "evidence_aware" else [0]):
            r = reassure(kind, tau, a, idx)
            ai = act[idx]
            frr = r[ai].mean() if ai.any() else 0
            load = 1 - r.mean()
            if frr <= target and (best is None or load < best[0] - 1e-12): best = (load, tau, a)
    return best[1], best[2]

TARGETS = [0.05, 0.10, 0.20]; KINDS = ["model_only", "model_record", "evidence_aware"]
R = {(k, t): np.zeros(len(d)) for k in KINDS for t in TARGETS}; NREP = 10
for rep in range(NREP):
    perm = rng.permutation(uc); fold = {c: i % 5 for i, c in enumerate(perm)}
    f = np.array([fold[c] for c in chem])
    for k5 in range(5):
        tr, te = np.where(f != k5)[0], np.where(f == k5)[0]
        for kind in KINDS:
            for t in TARGETS:
                tau, a = choose(kind, tr, t)
                R[(kind, t)][te] += reassure(kind, tau, a, te) / NREP

def stats(rv, idxs):
    ai = act[idxs]
    return rv[idxs][ai].mean(), 1 - rv[idxs].mean()

cidx = {c: np.where(chem == c)[0] for c in uc}
boots = [np.concatenate([cidx[c] for c in rng.choice(uc, len(uc))]) for _ in range(500)]
rows = []
def add(name, target, rv):
    frr, load = stats(rv, np.arange(len(d)))
    bs = np.array([stats(rv, b) for b in boots if act[b].any()])
    rows.append(dict(assistant=name, target_frr=target, frr=frr, frr_lo=np.percentile(bs[:, 0], 2.5), frr_hi=np.percentile(bs[:, 0], 97.5),
                     review_load=load, load_lo=np.percentile(bs[:, 1], 2.5), load_hi=np.percentile(bs[:, 1], 97.5),
                     actives_reassured=float(rv[act].sum()), actives=int(act.sum())))
add("lookup_any_record", np.nan, (~rec).astype(float))
add("lookup_compatible_record", np.nan, (d.rec_compat.values == 0).astype(float))
# model-free rule: reassure only when there is no record AND the pair has >= a PubMed co-mentions (fixed rule, no tuning)
for a in [1, 3, 10, 30]:
    add(f"lookup_plus_literature_check(a>={a})", np.nan, ((~rec) & (pn >= a)).astype(float))
for kind in KINDS:
    for t in TARGETS: add(kind, t, R[(kind, t)])
A = pd.DataFrame(rows); A.to_csv("results/step39_assistants.csv", index=False)
print(A.round(3).to_string(index=False))

# candidates: 191 actives with no record of any kind
cand = (act & ~rec)
c10 = []
for kind in KINDS:
    rv = R[(kind, 0.10)]
    c10.append(dict(assistant=kind, target_frr=0.10, candidates=int(cand.sum()),
                    reassured=float(rv[cand].sum()), sent_to_person=float(cand.sum() - rv[cand].sum())))
pd.DataFrame(c10).to_csv("results/step39_candidates.csv", index=False)
print(pd.DataFrame(c10).round(1).to_string(index=False))

# apparent (in-sample, descriptive) frontiers for plotting
fr = []
for kind in KINDS:
    for tau in tau_grid[::2]:
        for a in (AS if kind == "evidence_aware" else [0]):
            r = reassure(kind, tau, a, np.arange(len(d)))
            fr.append(dict(assistant=kind, tau=tau, a=a, frr=r[act].mean(), review_load=1 - r.mean()))
pd.DataFrame(fr).to_csv("results/step39_frontier.csv", index=False)
