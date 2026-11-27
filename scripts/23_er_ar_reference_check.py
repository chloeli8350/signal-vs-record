"""Step 23 (Amendment O, methodology 9.3): ESR1 / AR check against EPA's literature reference calls.

Descriptive only; not an independent validation of the CTD association. Run from the project root:
    python scripts/23_er_ar_reference_check.py
Inputs (EPA invitrodb v4.3 INVITRODB_SUMMARY.zip, folder endocrine_models/, gitignored):
    ar.er.lit.xlsx, toxcast_er_pathway_model_scores.xlsx, toxcast_ar_pathway_model_scores.xlsx
Outputs: results/step23_er_ar_reference_chemicals.csv, step23_er_ar_agreement.csv
Rules fixed before viewing: a chemical is literature-positive for a receptor if any of its binding / agonist /
antagonist literature calls is not 'Inactive', negative if all of its available calls are 'Inactive';
'higher potency' = any Strong, Medium or Moderate call. Study activity = A > 0 on the receptor's
Primary+Related observation (strict, and unfiltered for cytotoxicity). Chemicals without an observation for
that gene were not measured and are left out of the agreement counts (not treated as inactive)."""
import pandas as pd
from scipy.stats import binomtest

BASE = "data/raw/toxcast/endocrine_models/"
lit = pd.read_excel(BASE + "ar.er.lit.xlsx", dtype={"dtxsid": str})
obs = pd.read_csv("data/processed/obs_table_v1.csv", dtype={"gid": str})
obs = obs[obs.scope == "primary_related"]
pop = set(obs.dtxsid)

chem_rows, agree = [], []
for receptor, gene, gid in [("er", "ESR1", "2099"), ("ar", "AR", "367")]:
    l = lit[lit.literature_mode.str.startswith(receptor + "_") & lit.literature_score.notna() & lit.dtxsid.isin(pop)]
    ref = l.groupby("dtxsid").agg(name=("name", "first"),
                                  positive=("literature_score", lambda s: bool((s != "Inactive").any())),
                                  higher=("literature_score", lambda s: bool(s.isin(["Strong", "Medium", "Moderate"]).any())),
                                  modes_scored=("literature_mode", "nunique")).reset_index()
    o = obs[obs.gid == gid].groupby("dtxsid").agg(
        strict_active=("A_strict", lambda s: bool((s > 0).any())), strict_eval=("N_strict", "sum"),
        unf_active=("A_unfiltered", lambda s: bool((s > 0).any())), unf_eval=("N_unfiltered", "sum"),
        ctd_match=("y", "max"), ctd_other=("identifier_only", "max")).reset_index()
    scores = pd.read_excel(BASE + f"toxcast_{receptor}_pathway_model_scores.xlsx", dtype={"dtxsid": str})
    scores = scores.assign(pathway_active=(scores.auc_agonist >= 0.1) | (scores.auc_antagonist >= 0.1))
    m = ref.merge(o, on="dtxsid", how="left").merge(
        scores[["dtxsid", "auc_agonist", "auc_antagonist", "pathway_active"]].drop_duplicates("dtxsid"), on="dtxsid", how="left")
    m.insert(0, "gene", gene)
    chem_rows.append(m)

    groups = [("literature positive", m.positive), ("of which higher potency", m.higher), ("literature inactive", ~m.positive)]
    measures = [("study strict activity", "strict_active", "strict_eval"),
                ("study unfiltered activity", "unf_active", "unf_eval"),
                ("EPA pathway model AUC>=0.1", "pathway_active", None),
                ("CTD record (any type)", None, None)]
    for gname, mask in groups:
        for mname, col, ncol in measures:
            d = m[mask]
            if col is None:
                d = d[d.ctd_match.notna()]
                hit = (d.ctd_match == 1) | (d.ctd_other == 1)
            else:
                d = d[d[col].notna()]
                if ncol:
                    d = d[d[ncol] > 0]
                hit = d[col].astype(bool)
            k, n = int(hit.sum()), len(d)
            ci = binomtest(k, n).proportion_ci(method="exact") if n else None
            agree.append({"gene": gene, "reference_group": gname, "measure": mname, "n_chemicals": n, "n_positive": k,
                          "proportion": round(k / n, 3) if n else None,
                          "ci_lo": round(ci.low, 3) if ci else None, "ci_hi": round(ci.high, 3) if ci else None,
                          "reference_chemicals_in_population": int(mask.sum())})

pd.concat(chem_rows).to_csv("results/step23_er_ar_reference_chemicals.csv", index=False)
a = pd.DataFrame(agree)
a.to_csv("results/step23_er_ar_agreement.csv", index=False)
print(a.to_string(index=False))
c = pd.concat(chem_rows)
print("\nHigher-potency reference chemicals in the population:")
print(c[c.higher][["gene", "name", "strict_active", "unf_active", "pathway_active", "ctd_match", "ctd_other"]].to_string(index=False))
