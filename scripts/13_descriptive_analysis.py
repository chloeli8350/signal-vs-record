#!/usr/bin/env python3
"""Step 13: descriptive evidence-coverage analysis (Amendments H and I). First step that relates activity to CTD representation.

Needs only numpy + pandas (no scipy). Run from the project root:  python scripts/13_descriptive_analysis.py

Input : data/processed/obs_table_v1.csv  (step 12b);  data/processed/toxcast_endpoint_states_cytotox_v1.csv,
        results/compat_labels_reviewer1_filled.csv, results/compat_agreement.csv  (only to assign assay families to observations)
Output: results/step13_2x2.csv, step13_permutation.csv, step13_family_tests.csv, step13_identifier_only.csv, step13_pubmed_strata.csv

Definitions
  active flag = family-balanced activity A > 0 under the variant (strict = primary; lenient; unfiltered), among observations with N > 0.
  outcome y = CTD record of the same relationship (y_simple excludes bracketed compound interactions).
  2x2: rows active / not active, columns y = 1 / 0.  Risk difference RD = P(y|active) - P(y|not active).
  Exact (Clopper-Pearson) 95% CIs for proportions; chemical-clustered bootstrap (2,000 resamples, seed 20261125) for RD, kappa, agreement.
  Fisher exact two-sided p. Restricted permutation null (Amendment A): y shuffled across observations within each chemical
  (chemical-only strata), 10,000 permutations, seed 20261124; a companion shuffles within chemical x relationship.
  Family tests: observations built from exactly one assay family, by (scope, family); Benjamini-Hochberg 5% across all tests.
"""
import math
import os

import numpy as np
import pandas as pd

OBS = os.environ.get("OBS_IN", "data/processed/obs_table_v1.csv")
STATES = "data/processed/toxcast_endpoint_states_cytotox_v1.csv"
CLASSES = "results/compat_labels_reviewer1_filled.csv"
FINAL = os.environ.get("COMPAT_FINAL", "results/compat_agreement.csv")
OUTDIR = os.environ.get("STEP13_OUT", "results")
KEY = ["assay_source", "design_type", "measurement_type", "mode", "signal_direction"]
B_BOOT, N_PERM, SEED_PERM, SEED_BOOT = 2000, 10000, 20261124, 20261125


# ---------- exact statistics without scipy ----------
def _lbinom(n, k):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def _cdf(k, n, p):  # P(X <= k)
    if p <= 0:
        return 1.0
    if p >= 1:
        return 0.0 if k < n else 1.0
    lp, lq = math.log(p), math.log1p(-p)
    terms = [math.exp(_lbinom(n, i) + i * lp + (n - i) * lq) for i in range(0, k + 1)]
    return min(1.0, sum(terms))


def clopper_pearson(k, n, alpha=0.05):
    if n == 0:
        return (float("nan"), float("nan"))
    lo = 0.0
    if k > 0:
        a, b = 0.0, 1.0
        for _ in range(50):  # P(X >= k | p) = alpha/2
            m = (a + b) / 2
            if 1 - _cdf(k - 1, n, m) < alpha / 2:
                a = m
            else:
                b = m
        lo = (a + b) / 2
    hi = 1.0
    if k < n:
        a, b = 0.0, 1.0
        for _ in range(50):  # P(X <= k | p) = alpha/2
            m = (a + b) / 2
            if _cdf(k, n, m) > alpha / 2:
                a = m
            else:
                b = m
        hi = (a + b) / 2
    return (lo, hi)


def fisher_two_sided(a, b, c, d):
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d
    if n == 0 or r1 == 0 or r2 == 0 or c1 == 0 or c1 == n:
        return 1.0
    def lp(x):
        return _lbinom(r1, x) + _lbinom(r2, c1 - x) - _lbinom(n, c1)
    obs = lp(a)
    lo, hi = max(0, c1 - r2), min(r1, c1)
    return float(min(1.0, sum(math.exp(lp(x)) for x in range(lo, hi + 1) if lp(x) <= obs + 1e-9)))


def kappa_from_cells(a, b, c, d):
    n = a + b + c + d
    if n == 0:
        return float("nan"), float("nan")
    po = (a + d) / n
    pe = ((a + b) * (a + c) + (c + d) * (b + d)) / n ** 2
    return (float("nan") if pe == 1 else (po - pe) / (1 - pe)), po


def bh(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    ranked = p[order] * len(p) / (np.arange(len(p)) + 1)
    adj = np.minimum.accumulate(ranked[::-1])[::-1]
    out = np.empty(len(p))
    out[order] = np.minimum(adj, 1.0)
    return out


# ---------- 2x2 summary with chemical-clustered bootstrap ----------
def summarize(d, act_col, y_col, label, rng):
    d = d[d[act_col].notna()]
    act = (d[act_col] > 0).to_numpy()
    y = d[y_col].to_numpy().astype(int)
    a, b = int((act & (y == 1)).sum()), int((act & (y == 0)).sum())
    c, e = int((~act & (y == 1)).sum()), int((~act & (y == 0)).sum())
    n_act, n_not = a + b, c + e
    r1 = a / n_act if n_act else float("nan")
    r0 = c / n_not if n_not else float("nan")
    k, po = kappa_from_cells(a, b, c, e)
    row = dict(label, n=len(d), chemicals=d.dtxsid.nunique(), active_y1=a, active_y0=b, notactive_y1=c, notactive_y0=e,
               prev_active=round(n_act / len(d), 4) if len(d) else float("nan"),
               prev_y=round((a + c) / len(d), 4) if len(d) else float("nan"),
               risk_y_given_active=round(r1, 4), risk_y_given_notactive=round(r0, 4),
               risk_diff=round(r1 - r0, 4) if n_act and n_not else float("nan"),
               kappa=round(k, 4), raw_agreement=round(po, 4), fisher_p=round(fisher_two_sided(a, b, c, e), 5))
    lo, hi = clopper_pearson(a, n_act)
    row["risk_active_ci"] = f"{lo:.3f}-{hi:.3f}"
    lo, hi = clopper_pearson(c, n_not)
    row["risk_notactive_ci"] = f"{lo:.3f}-{hi:.3f}"
    if len(d) and d.dtxsid.nunique() > 1 and n_act and n_not:
        g = pd.DataFrame({"c": d.dtxsid.to_numpy(), "ay": act & (y == 1), "ab": act & (y == 0),
                          "cy": ~act & (y == 1), "ce": ~act & (y == 0)}).groupby("c").sum().to_numpy().astype(float)
        idx = rng.integers(0, len(g), (B_BOOT, len(g)))
        s = g[idx].sum(axis=1)
        A, Bc, C, E = s.T
        with np.errstate(divide="ignore", invalid="ignore"):
            rd = A / (A + Bc) - C / (C + E)
            n = A + Bc + C + E
            po_b = (A + E) / n
            pe = ((A + Bc) * (A + C) + (C + E) * (Bc + E)) / n ** 2
            kap = (po_b - pe) / (1 - pe)
        for nm, v in [("risk_diff", rd), ("kappa", kap), ("raw_agreement", po_b)]:
            v = v[np.isfinite(v)]
            row[f"{nm}_boot_ci"] = f"{np.percentile(v, 2.5):.3f} to {np.percentile(v, 97.5):.3f}" if len(v) > 100 else "NA"
    else:
        row.update(risk_diff_boot_ci="NA", kappa_boot_ci="NA", raw_agreement_boot_ci="NA")
    return row


# ---------- restricted permutation null ----------
def permutation(d, act_col, strata_cols, rng, label):
    d = d[d[act_col].notna()].copy()
    d["_g"] = d.groupby(strata_cols).ngroup()
    d = d.sort_values("_g")
    g = d._g.to_numpy()
    y = d.y.to_numpy().astype(float)
    act = (d[act_col] > 0).to_numpy()
    n, na = len(d), int(act.sum())
    if na == 0 or na == n:
        return dict(label, n=n, rd_obs=float("nan"), p_one_sided=float("nan"), p_two_sided=float("nan"), permutations=0)
    def rd(yy):
        ya = (yy * act).sum()
        return ya / na - (yy.sum() - ya) / (n - na)
    obs = rd(y)
    null = np.empty(N_PERM)
    for i in range(N_PERM):
        null[i] = rd(y[np.lexsort((rng.random(n), g))])
    return dict(label, n=n, informative_strata=int((d.groupby("_g").y.agg(["min", "max"]).pipe(lambda t: (t["min"] == 0) & (t["max"] == 1))).sum()),
                rd_obs=round(float(obs), 4), null_mean=round(float(null.mean()), 5),
                p_one_sided=round(float((1 + (null >= obs - 1e-12).sum()) / (N_PERM + 1)), 5),
                p_two_sided=round(float((1 + (np.abs(null) >= abs(obs) - 1e-12).sum()) / (N_PERM + 1)), 5), permutations=N_PERM)


def family_map(obs_keys):
    cls = pd.read_csv(CLASSES, dtype=str, keep_default_na=False)[KEY + ["class_id"]]
    fin = pd.read_csv(FINAL, dtype=str, keep_default_na=False)[["class_id", "candidate_ctd_category", "final_decision"]]
    cm = cls.merge(fin, on="class_id")
    cm = cm[~cm.class_id.isin({"C18", "C19"})]
    cm["relationship"] = cm.candidate_ctd_category.str.lower()
    st = pd.read_csv(STATES, dtype=str, keep_default_na=False,
                     usecols=["dtxsid", "category", "ncbi_gene_id", "family"] + KEY)
    st = st[(st.category == "A") & (st.ncbi_gene_id != "")].merge(cm[KEY + ["relationship", "final_decision"]], on=KEY)
    st["gid"] = st.ncbi_gene_id.str.replace(r"\.0$", "", regex=True)
    out = []
    for scope, tiers in [("primary", {"Primary"}), ("primary_related", {"Primary", "Related"})]:
        s = st[st.final_decision.isin(tiers)].groupby(["dtxsid", "gid", "relationship"]).family.agg(lambda x: ";;".join(sorted(set(x)))).reset_index()
        s["scope"] = scope
        out.append(s.rename(columns={"family": "families"}))
    return pd.concat(out)


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    o = pd.read_csv(OBS, dtype={"gid": str})
    rng = np.random.default_rng(SEED_BOOT)
    rows, perm_rows = [], []
    variants = {"strict": "A_strict", "lenient": "A_lenient", "unfiltered": "A_unfiltered"}
    for scope, d in o.groupby("scope"):
        base = d[d.N_strict > 0]
        subsets = {"all": base, "relationship=activity": base[base.relationship == "activity"],
                   "relationship=binding": base[base.relationship == "binding"],
                   "N>=2": base[base.N_strict >= 2], "S1 chemicals with human gene interactions": base[base.n_human_genes > 0],
                   "S2 identifier-confirmed links": base[base.identifier_confirmed.astype(str) == "True"]}
        for sname, sd in subsets.items():
            rows.append(summarize(sd, "A_strict", "y", dict(scope=scope, activity_variant="strict", outcome="y", subset=sname), rng))
        rows.append(summarize(base, "A_strict", "y_simple", dict(scope=scope, activity_variant="strict", outcome="y_simple", subset="all"), rng))
        for v in ["lenient", "unfiltered"]:
            vd = d[d[f"N_{v}"] > 0]
            rows.append(summarize(vd, variants[v], "y", dict(scope=scope, activity_variant=v, outcome="y", subset="all"), rng))
        prng = np.random.default_rng(SEED_PERM)
        perm_rows.append(permutation(base, "A_strict", ["dtxsid"], prng, dict(scope=scope, shuffle_within="chemical (Amendment A)")))
        perm_rows.append(permutation(base, "A_strict", ["dtxsid", "relationship"], prng, dict(scope=scope, shuffle_within="chemical x relationship (companion)")))
        # literature-volume strata (chemical-level tertiles of log(1 + PubMed IDs))
        if scope == "primary_related":
            ch = base.drop_duplicates("dtxsid")[["dtxsid", "log_pubmed"]]
            ch["tertile"] = pd.qcut(ch.log_pubmed.rank(method="first"), 3, labels=["low", "mid", "high"])
            bt = base.merge(ch[["dtxsid", "tertile"]], on="dtxsid")
            pm = [summarize(bt[bt.tertile == t], "A_strict", "y", dict(scope=scope, literature_volume_tertile=t), rng) for t in ["low", "mid", "high"]]
            pd.DataFrame(pm).to_csv(f"{OUTDIR}/step13_pubmed_strata.csv", index=False)
    pd.DataFrame(rows).to_csv(f"{OUTDIR}/step13_2x2.csv", index=False)
    pd.DataFrame(perm_rows).to_csv(f"{OUTDIR}/step13_permutation.csv", index=False)

    # family tests
    fm = family_map(None)
    of = o.merge(fm, on=["scope", "dtxsid", "gid", "relationship"], how="left")
    of = of[(of.N_strict > 0) & of.families.notna() & ~of.families.astype(str).str.contains(";;", regex=False)]
    fam = []
    for (scope, f), d in of.groupby(["scope", "families"]):
        r = summarize(d, "A_strict", "y", dict(scope=scope, family=f), rng)
        fam.append({k: r[k] for k in ["scope", "family", "n", "chemicals", "active_y1", "active_y0", "notactive_y1", "notactive_y0",
                                        "risk_y_given_active", "risk_y_given_notactive", "risk_diff", "fisher_p"]})
    fam = pd.DataFrame(fam)
    fam["bh_adjusted_p"] = bh(fam.fisher_p.to_numpy()).round(5)
    fam["significant_bh_5pct"] = fam.bh_adjusted_p < 0.05
    n_multi = int((o[(o.N_strict > 0)].merge(fm, on=["scope", "dtxsid", "gid", "relationship"], how="left").families.astype(str).str.contains(";;", regex=False)).sum())
    fam.to_csv(f"{OUTDIR}/step13_family_tests.csv", index=False)

    # identifier-only reporting
    io = []
    for scope, d in o[o.N_strict > 0].groupby("scope"):
        d = d.assign(active=(d.A_strict > 0))
        for act, dd in d.groupby("active"):
            io.append(dict(scope=scope, strict_active=bool(act), observations=len(dd), ctd_same_relationship=int(dd.y.sum()),
                           identifier_only=int(dd.identifier_only.sum()),
                           no_ctd_record_for_pair=int(((dd.y == 0) & (dd.identifier_only == 0)).sum())))
    pd.DataFrame(io).to_csv(f"{OUTDIR}/step13_identifier_only.csv", index=False)

    pd.set_option("display.width", 250, "display.max_columns", 30)
    main_cols = ["scope", "activity_variant", "outcome", "subset", "n", "active_y1", "active_y0", "notactive_y1", "notactive_y0",
                 "risk_y_given_active", "risk_y_given_notactive", "risk_diff", "risk_diff_boot_ci", "kappa", "kappa_boot_ci", "fisher_p"]
    print(pd.DataFrame(rows)[main_cols].to_string(index=False))
    print(pd.DataFrame(perm_rows).to_string(index=False))
    print(fam.to_string(index=False))
    print(f"(multi-family observations excluded from family tests: {n_multi})")
    print(pd.DataFrame(io).to_string(index=False))
    print("Wrote results/step13_*.csv")


if __name__ == "__main__":
    main()
