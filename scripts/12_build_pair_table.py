#!/usr/bin/env python3
"""Step 12 (association-blind): build the chemical-gene pair table used by every analysis.

Run from the project root:   python scripts/12_build_pair_table.py

Inputs
  data/processed/dsstox_ctd_chem_crosswalk_v2.csv      accepted CTD links (chem_link_v2)
  data/processed/identity_exclusions_v1.csv            identity exclusions (identity_exclusions_v2 is empty)
  data/processed/toxcast_endpoint_states_cytotox_v1.csv endpoint states + cytotoxicity classes
  results/compat_labels_reviewer1_filled.csv           class definitions C01-C19 (5-column key)
  results/compat_agreement.csv                         FINAL compatibility labels (final_decision must be filled)
  data/processed/ctd_human_ixns_v1.parquet             CTD human chemical-gene interactions

Outputs
  data/processed/pair_table_v1.csv     one row per chemical x gene x compatibility level
  results/pair_table_counts.csv        coverage counts only (no activity-by-CTD cross-tabulation)

Rules implemented (Amendment F in docs/decision_log.md; commit it BEFORE running this script):
  * Population: accepted CTD link, in ToxCast Category A, not excluded.     Expected n = 523.
  * Compatibility levels: 'primary' = endpoints in classes finally labelled Primary;
    'primary_related' = Primary + Related classes. C18 and C19 are excluded from both.
  * Evaluable endpoint result: activity_state in {active, inactive_evaluable}.
  * Pair activity (per variant): 1 if any endpoint is active under that variant's rule;
    0 if no endpoint is active (under any cytotoxicity class) and at least one is inactive_evaluable;
    missing (indeterminate) otherwise. Variants: strict (primary), lowerbound, unfiltered.
  * CTD outcome: 1 if CTD has a human record for the pair whose ctd_type matches the CTD category of a class
    among the pair's endpoints at that level. 'simple' variant ignores bracketed (compound) interactions.
  * Covariates: n evaluable endpoints, log(1 + unique CTD PubMed IDs per chemical), n curated human genes per chemical.
No association between ToxCast activity and CTD evidence is computed here.
"""
import os
import sys

import pandas as pd

XW = "data/processed/dsstox_ctd_chem_crosswalk_v2.csv"
EX = ["data/processed/identity_exclusions_v1.csv", "data/processed/identity_exclusions_v2.csv"]
STATES = "data/processed/toxcast_endpoint_states_cytotox_v1.csv"
CLASSES = "results/compat_labels_reviewer1_filled.csv"
FINAL = os.environ.get("COMPAT_FINAL", "results/compat_agreement.csv")
IXN = os.environ.get("IXN_PATH", "data/processed/ctd_human_ixns_v1.parquet")
OUT = os.environ.get("PAIR_OUT", "data/processed/pair_table_v1.csv")
OUT_COUNTS = os.environ.get("PAIR_COUNTS", "results/pair_table_counts.csv")
KEY = ["assay_source", "design_type", "measurement_type", "mode", "signal_direction"]
EXCLUDED_CLASSES = {"C18", "C19"}
EXPECTED_POP = 523


def nid(x):
    x = str(x).strip()
    x = x[5:] if x.upper().startswith("MESH:") else x
    return x[:-2] if x.endswith(".0") else x


def istrue(s):
    return s.astype(str).str.strip().str.lower().isin(["true", "1", "yes"])


def main():
    # ---- population ----
    xw = pd.read_csv(XW, dtype=str, keep_default_na=False)
    ex = pd.concat([pd.read_csv(p, dtype=str, keep_default_na=False) for p in EX if os.path.exists(p)])
    pop = xw[(xw.decision == "accepted") & istrue(xw.in_toxcast_catA) & ~xw.dtxsid.isin(set(ex.dtxsid))].copy()
    pop["cid"] = pop.ctd_chemical_id.map(nid)
    pop["identifier_confirmed"] = pop.match_basis != "rescue_name"      # S2: drop name-only rescues
    print(f"Population: {pop.dtxsid.nunique()} chemicals (expected {EXPECTED_POP}); "
          f"identifier-confirmed: {int(pop.identifier_confirmed.sum())}")
    if pop.dtxsid.nunique() != EXPECTED_POP:
        sys.exit("Population size differs from the frozen 523. Stop and check the crosswalk and exclusions.")
    if pop.cid.duplicated().any():
        sys.exit("Two population chemicals share one CTD ID (double counting). Stop.")

    # ---- compatibility labels (guard: final labels must exist) ----
    fin = pd.read_csv(FINAL, dtype=str, keep_default_na=False)
    if (fin.final_decision.str.strip() == "").any():
        sys.exit("results/compat_agreement.csv has blank final_decision values. Replace it with the filled "
                 "version (final_decision, final_rationale, crosswalk_use) and commit it before running.")
    cls = pd.read_csv(CLASSES, dtype=str, keep_default_na=False)[KEY + ["class_id"]]
    fin = fin[["class_id", "candidate_ctd_category", "final_decision"]]
    cmap = cls.merge(fin, on="class_id", how="left")
    cmap = cmap[~cmap.class_id.isin(EXCLUDED_CLASSES)]
    cmap["ctd_cat"] = cmap.candidate_ctd_category.str.lower()
    levels = {"primary": set(cmap[cmap.final_decision == "Primary"].class_id),
              "primary_related": set(cmap[cmap.final_decision.isin(["Primary", "Related"])].class_id)}
    print({k: sorted(v) for k, v in levels.items()})

    # ---- ToxCast side ----
    st = pd.read_csv(STATES, dtype=str, keep_default_na=False,
                     usecols=["dtxsid", "aeid", "category", "ncbi_gene_id", "activity_state",
                              "strict_gene_specific_active", "sensitivity_gene_specific_active",
                              "unfiltered_active"] + KEY)
    st = st[(st.category == "A") & st.dtxsid.isin(set(pop.dtxsid)) & (st.ncbi_gene_id != "")].copy()
    st = st.merge(cmap[KEY + ["class_id", "ctd_cat"]], on=KEY, how="inner")
    st["gid"] = st.ncbi_gene_id.map(nid)
    st["evaluable"] = st.activity_state.isin(["active", "inactive_evaluable"])
    st["any_active"] = st.activity_state == "active"
    st["inactive"] = st.activity_state == "inactive_evaluable"
    st["a_strict"] = istrue(st.strict_gene_specific_active)
    st["a_lb"] = istrue(st.sensitivity_gene_specific_active)
    st["a_unf"] = istrue(st.unfiltered_active)
    print(f"Category A rows in population: {len(st):,}; endpoints: {st.aeid.nunique()}; genes: {st.gid.nunique()}")

    # ---- CTD side ----
    cols = ["ChemicalID", "GeneID", "Interaction", "ctd_type", "PubMedIDs"]
    ixn = pd.read_csv(IXN, usecols=cols, dtype=str, keep_default_na=False) if IXN.endswith(".csv") else pd.read_parquet(IXN, columns=cols)
    ixn["cid"] = ixn.ChemicalID.map(nid)
    ixn["gid"] = ixn.GeneID.map(nid)
    ixn = ixn[ixn.cid.isin(set(pop.cid))].copy()
    ixn["compound"] = ixn.Interaction.str.contains(r"\[", regex=True)
    ixn["ctd_type"] = ixn.ctd_type.str.lower()
    chem_cov = pd.DataFrame({"cid": pop.cid.unique()})
    genes_per = ixn.groupby("cid").gid.nunique().rename("n_human_genes")
    pm = ixn[["cid", "PubMedIDs"]].assign(p=ixn.PubMedIDs.str.split("|")).explode("p")
    pm = pm[pm.p.fillna("") != ""].drop_duplicates(["cid", "p"])
    pmids = pm.groupby("cid").p.nunique().rename("n_pubmed_ids")
    chem_cov = chem_cov.merge(genes_per, on="cid", how="left").merge(pmids, on="cid", how="left").fillna(0)
    chem_cov["log_pubmed"] = (1 + chem_cov.n_pubmed_ids).map(lambda v: __import__("math").log(v))
    pop = pop.drop(columns=["n_human_genes"]).merge(chem_cov, on="cid", how="left")
    # (dtxsid, gid) -> {type: has_simple_record}
    ixn = ixn.merge(pop[["cid", "dtxsid"]], on="cid")
    g = ixn.groupby(["dtxsid", "gid", "ctd_type"]).agg(has_any=("compound", "size"),
                                                       has_simple=("compound", lambda s: bool((~s).any()))).reset_index()
    ctd_map = {}
    for r in g.itertuples(index=False):
        ctd_map.setdefault((r.dtxsid, r.gid), {})[r.ctd_type] = r.has_simple
    any_type = set(ctd_map)

    # ---- pair table per level ----
    frames = []
    for lvl, ids in levels.items():
        s = st[st.class_id.isin(ids)]
        grp = s.groupby(["dtxsid", "gid"])
        p = grp.agg(n_endpoints=("aeid", "nunique"), n_eval=("evaluable", "sum"),
                    n_inactive=("inactive", "sum"), n_any_active=("any_active", "sum"),
                    n_active_strict=("a_strict", "sum"), n_active_lb=("a_lb", "sum"),
                    n_active_unf=("a_unf", "sum"),
                    cats=("ctd_cat", lambda x: "|".join(sorted(set(x))))).reset_index()

        def act(n_flag):
            return p.apply(lambda r: 1 if r[n_flag] > 0 else (0 if (r.n_any_active == 0 and r.n_inactive > 0) else pd.NA), axis=1)
        p["act_strict"] = act("n_active_strict")
        p["act_lowerbound"] = act("n_active_lb")
        p["act_unfiltered"] = act("n_active_unf")
        p["frac_active_strict"] = p.n_active_strict / p.n_eval.where(p.n_eval > 0)
        key = list(zip(p.dtxsid, p.gid))
        p["ctd_matched"] = [int(any(c in ctd_map.get(k, {}) for c in cs.split("|"))) for k, cs in zip(key, p.cats)]
        p["ctd_matched_simple"] = [int(any(ctd_map.get(k, {}).get(c, False) for c in cs.split("|"))) for k, cs in zip(key, p.cats)]
        p["ctd_any_type_record"] = [int(k in any_type) for k in key]
        p.insert(0, "level", lvl)
        frames.append(p)
    pairs = pd.concat(frames, ignore_index=True)
    pairs = pairs.merge(pop[["dtxsid", "n_human_genes", "n_pubmed_ids", "log_pubmed", "identifier_confirmed", "match_basis"]],
                        on="dtxsid", how="left")
    pairs["chem_has_human_genes"] = pairs.n_human_genes > 0
    pairs.to_csv(OUT, index=False)

    # ---- association-blind counts ----
    rows = []
    for lvl, p in pairs.groupby("level"):
        e = p[p.n_eval >= 1]
        rows.append(dict(level=lvl, pairs=len(p), chemicals=p.dtxsid.nunique(), genes=p.gid.nunique(),
                         pairs_n_eval_ge1=len(e), pairs_n_eval_ge2=int((p.n_eval >= 2).sum()),
                         genes_n_eval_ge2=p[p.n_eval >= 2].gid.nunique(),
                         pairs_strict_defined=int(p.act_strict.notna().sum()),
                         pairs_ctd_matched=int(p.ctd_matched.sum()),
                         chemicals_with_human_genes=p[p.chem_has_human_genes].dtxsid.nunique()))
    out = pd.DataFrame(rows)
    out.to_csv(OUT_COUNTS, index=False)
    print(out.to_string(index=False))
    print(f"Wrote {OUT} and {OUT_COUNTS}. No activity-by-CTD cross-tabulation was produced.")


if __name__ == "__main__":
    main()
