"""
Part 4, Step 4.4 - link DSSTox (Tier 1 and Tier 2) chemicals to CTD chemicals by CAS number.

Usage (project root, .venv active):
    python scripts/09_chemical_crosswalk.py             # stage 1: build draft + manual-review worksheet
    python scripts/09_chemical_crosswalk.py --finalize  # stage 2: after results/ctd_crosswalk_review.csv is filled in

Inputs : data/processed/chemicals_tiered_all_clean.csv   (identity file)
         data/raw/ctd/CTD_chemicals.tsv.gz               (CTD chemical vocabulary: CAS, names, synonyms)
         data/processed/ctd_human_ixns_v1.parquet|.csv.gz (from 08_load_ctd.py)
         data/processed/toxcast_endpoint_states_v1.csv   (only to flag which chemicals are in the analysis population)
Stage 1: data/processed/dsstox_ctd_chem_crosswalk_draft.csv, results/ctd_crosswalk_review.csv
Stage 2: data/processed/dsstox_ctd_chem_crosswalk.csv, results/ctd_unmatched_chemicals.csv, results/funnel_ctd_link.csv

Rules: CAS is the only link. A CAS match is accepted automatically only when the name also agrees (exact, or our name is
a listed CTD synonym). Everything else needs a manual decision (accepted / excluded / ambiguous) if the chemical is in the
ToxCast Category A population. Names alone never create a match. No ToxCast-vs-CTD association is looked at here.
"""
import argparse
import difflib
import gzip
import os
import re
import sys

import pandas as pd

TIER = "data/processed/chemicals_tiered_all_clean.csv"
CTD_CHEM = "data/raw/ctd/CTD_chemicals.tsv.gz"
CTD_IXN = "data/processed/ctd_human_ixns_v1.parquet"
STATES = "data/processed/toxcast_endpoint_states_v1.csv"
NAME_SOURCES = ["data/processed/superseded_chemicals_tier1_pre_cleanup.csv", "data/processed/chemicals_tier1.csv",
                "data/processed/chemicals_tiered_all.csv"]
DRAFT = "data/processed/dsstox_ctd_chem_crosswalk_draft.csv"
REVIEW = "results/ctd_crosswalk_review.csv"
FINAL = "data/processed/dsstox_ctd_chem_crosswalk.csv"
UNMATCHED = "results/ctd_unmatched_chemicals.csv"
FUNNEL = "results/funnel_ctd_link.csv"
DECISIONS = {"accepted", "excluded", "ambiguous"}


# ---------- helpers ----------
def clean_cas(s):
    if not isinstance(s, str):
        return ""
    s = s.strip()
    for d in "‐‑‒–—−":
        s = s.replace(d, "-")
    return s


def valid_cas(s):
    if not isinstance(s, str) or not re.fullmatch(r"[0-9]{2,7}-[0-9]{2}-[0-9]", s):
        return False
    digits = s.replace("-", "")
    body, check = digits[:-1], int(digits[-1])
    return sum((i + 1) * int(d) for i, d in enumerate(reversed(body))) % 10 == check


def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def read_ctd_table(path):
    """Read a CTD .tsv.gz by skipping the leading '#' lines; column names come from the '# Fields' line."""
    n, fields = 0, None
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            if not line.startswith("#"):
                break
            n += 1
            parts = line.lstrip("#").strip().split("\t")
            if "ChemicalName" in parts and "ChemicalID" in parts:
                fields = parts
    if not fields:
        sys.exit(f"STOP: no '# Fields' line found in {path}")
    return pd.read_csv(path, sep="\t", skiprows=n, names=fields, dtype=str, keep_default_na=False, quoting=3)


def load_ixn():
    cols = ["ChemicalID", "GeneID"]
    if os.path.exists(CTD_IXN):
        return pd.read_parquet(CTD_IXN, columns=cols)
    return pd.read_csv(CTD_IXN.replace(".parquet", ".csv.gz"), dtype=str, usecols=cols, keep_default_na=False)


def name_sources():
    frames = []
    for p in NAME_SOURCES:
        if os.path.exists(p):
            d = pd.read_csv(p, dtype=str, keep_default_na=False)
            if {"dtxsid", "dsstox_preferred_name"} <= set(d.columns):
                frames.append(d[["dtxsid", "dsstox_preferred_name"]])
    if not frames:
        return pd.DataFrame(columns=["dtxsid", "dsstox_preferred_name"])
    out = pd.concat(frames).query("dsstox_preferred_name != ''")
    return out.drop_duplicates("dtxsid")


def name_check(ours, ctd_name, ctd_syns):
    names = [n for n in ours if n]
    cn = norm(ctd_name)
    for n in names:
        if norm(n) == cn:
            return "yes", 1.0, "CAS exact; name exact match"
    syn = {norm(s) for s in ctd_syns.split("|") if s}
    for n in names:
        if norm(n) in syn:
            return "yes", 1.0, "CAS exact; our name is a CTD synonym"
    sim = max([difflib.SequenceMatcher(None, norm(n), cn).ratio() for n in names] or [0.0])
    return ("review" if sim >= 0.5 else "no"), round(sim, 2), f"CAS exact; names differ (similarity {sim:.2f})"


# ---------- stage 1 ----------
def build():
    chems = pd.read_csv(TIER, dtype=str, keep_default_na=False)
    chems = chems[chems["tier"].isin(["Tier 1", "Tier 2"])].copy()
    chems["cas_clean"] = chems["cas_number"].map(clean_cas)
    chems["cas_valid"] = chems["cas_clean"].map(valid_cas)
    chems = chems.merge(name_sources(), on="dtxsid", how="left").fillna({"dsstox_preferred_name": ""})
    print("chemicals (Tier 1 + Tier 2):", len(chems), "| invalid or missing CAS:", int((~chems.cas_valid).sum()))

    ctd = read_ctd_table(CTD_CHEM)
    ctd["ctd_id"] = ctd["ChemicalID"].str.replace("MESH:", "", regex=False)
    ctd["cas_clean"] = ctd["CasRN"].map(clean_cas)
    ctd["cas_valid"] = ctd["cas_clean"].map(valid_cas)
    if "Synonyms" not in ctd.columns:
        ctd["Synonyms"] = ""
    ixn = load_ixn()
    ixn["ChemicalID"] = ixn["ChemicalID"].str.replace("MESH:", "", regex=False)
    per = ixn.groupby("ChemicalID").agg(n_human_gene_ixn_rows=("GeneID", "size"), n_human_genes=("GeneID", "nunique"))
    overlap = ixn["ChemicalID"].drop_duplicates().isin(set(ctd["ctd_id"])).mean()
    print(f"CTD vocabulary rows: {len(ctd):,}; with valid CAS: {int(ctd.cas_valid.sum()):,}; "
          f"share of ixns ChemicalIDs found in vocabulary: {overlap:.1%}")
    if overlap < 0.9:
        print("WARNING: ID formats may not line up between CTD_chemicals and the interactions file. Check the input files.")
    by_cas = {k: g for k, g in ctd[ctd.cas_valid].groupby("cas_clean")}

    in_analysis = set()
    if os.path.exists(STATES):
        s = pd.read_csv(STATES, dtype=str, keep_default_na=False, usecols=["dtxsid", "category"])
        in_analysis = set(s.loc[s["category"] == "A", "dtxsid"])
    else:
        print("WARNING: endpoint-state file not found; no chemical flagged as in the analysis population.")

    rows = []
    for r in chems.itertuples(index=False):
        base = dict(dtxsid=r.dtxsid, cas_clean=r.cas_clean, tier=r.tier, fda_name=r.canonical_name,
                    dsstox_name=r.dsstox_preferred_name, in_toxcast_catA=r.dtxsid in in_analysis)
        if not r.cas_valid:
            rows.append({**base, "ctd_link_status": "unmatched_invalid_cas", "match_basis": "", "decision": "excluded",
                         "evidence": "CAS missing or fails format/check-digit validation"})
            continue
        g = by_cas.get(r.cas_clean)
        if g is None:
            rows.append({**base, "ctd_link_status": "unmatched_cas_not_in_ctd", "match_basis": "", "decision": "excluded",
                         "evidence": "no CTD chemical with this CAS"})
            continue
        for c in g.itertuples(index=False):
            agree, sim, ev = name_check([r.canonical_name, r.dsstox_preferred_name], c.ChemicalName, c.Synonyms)
            stats = per.loc[c.ctd_id] if c.ctd_id in per.index else None
            multi = len(g) > 1
            if multi:
                decision, ev = "pending", f"{len(g)} CTD chemicals share this CAS; " + ev
            elif agree == "yes":
                decision = "accepted"
            else:
                decision = "pending"
            if decision == "pending" and base["in_toxcast_catA"] is False:
                decision, ev = "ambiguous", ev + "; not reviewed (outside ToxCast Category A population)"
            rows.append({**base, "ctd_link_status": "matched_cas", "ctd_chemical_id": c.ctd_id,
                         "ctd_chemical_name": c.ChemicalName, "match_basis": "CAS exact (cleaned)",
                         "name_agreement": agree, "name_similarity": sim, "n_ctd_candidates": len(g),
                         "n_human_gene_ixn_rows": int(stats.n_human_gene_ixn_rows) if stats is not None else 0,
                         "n_human_genes": int(stats.n_human_genes) if stats is not None else 0,
                         "decision": decision, "evidence": ev})
    d = pd.DataFrame(rows)
    d["has_human_gene_ixns"] = d["n_human_gene_ixn_rows"].fillna(0) > 0
    for c in ["n_ctd_candidates", "n_human_gene_ixn_rows", "n_human_genes"]:
        d[c] = d[c].astype("Int64")
    d.to_csv(DRAFT, index=False)

    pend = d[d.decision == "pending"].copy()
    for col in ["decision", "note"]:
        pend[col] = ""
    cols = ["dtxsid", "cas_clean", "tier", "fda_name", "dsstox_name", "ctd_chemical_id", "ctd_chemical_name",
            "name_agreement", "name_similarity", "n_ctd_candidates", "evidence", "decision", "note"]
    pend[cols].to_csv(REVIEW, index=False)

    t1 = d[d.tier == "Tier 1"]
    print("\n--- stage 1 summary (Tier 1) ---")
    print("Tier 1 chemicals:", t1.dtxsid.nunique())
    print("  unmatched, invalid CAS:", t1[t1.ctd_link_status == "unmatched_invalid_cas"].dtxsid.nunique())
    print("  unmatched, CAS not in CTD:", t1[t1.ctd_link_status == "unmatched_cas_not_in_ctd"].dtxsid.nunique())
    m = t1[t1.ctd_link_status == "matched_cas"]
    print("  CAS-matched to CTD:", m.dtxsid.nunique())
    print("    auto-accepted (name agrees):", m[m.decision == "accepted"].dtxsid.nunique())
    print("    need manual review (in ToxCast Category A population):", m[m.decision == "pending"].dtxsid.nunique())
    print("    not reviewed (outside analysis population):", m[m.decision == "ambiguous"].dtxsid.nunique())
    print("  CAS-matched and has >=1 human gene interaction:", m[m.has_human_gene_ixns].dtxsid.nunique())
    print("\nwrote", DRAFT, "and", REVIEW, f"({len(pend)} rows to review)")


# ---------- stage 2 ----------
def finalize():
    d = pd.read_csv(DRAFT, dtype=str, keep_default_na=False)
    rev = pd.read_csv(REVIEW, dtype=str, keep_default_na=False)
    bad = rev[~rev["decision"].isin(DECISIONS)]
    if len(bad):
        sys.exit(f"STOP: {len(bad)} review rows have a blank or invalid decision (use accepted / excluded / ambiguous).")
    key = rev.set_index(["dtxsid", "ctd_chemical_id"])
    for i, r in d[d.decision == "pending"].iterrows():
        k = (r["dtxsid"], r["ctd_chemical_id"])
        if k not in key.index:
            sys.exit(f"STOP: pending row not in review file: {k}")
        d.at[i, "decision"] = key.loc[k, "decision"]
        d.at[i, "evidence"] = r["evidence"] + "; manual: " + str(key.loc[k, "note"])
    acc = d[d.decision == "accepted"]
    dup = acc.groupby("dtxsid").size()
    if (dup > 1).any():
        sys.exit("STOP: these chemicals have more than one accepted CTD match: " + ", ".join(dup[dup > 1].index[:10]))
    cols = ["dtxsid", "cas_clean", "ctd_chemical_id", "ctd_chemical_name", "match_basis", "name_agreement", "decision",
            "evidence", "tier", "ctd_link_status", "n_human_gene_ixn_rows", "n_human_genes", "has_human_gene_ixns",
            "in_toxcast_catA"]
    matched = d[d.ctd_link_status == "matched_cas"]
    matched[cols].to_csv(FINAL, index=False)
    out = d[(d.ctd_link_status != "matched_cas") | (d.decision != "accepted")]
    out.to_csv(UNMATCHED, index=False)

    t1 = d[d.tier == "Tier 1"]
    a1 = t1[t1.decision == "accepted"]
    ca = a1[a1.in_toxcast_catA == "True"]
    f = [("tier1_chemicals", t1.dtxsid.nunique()),
         ("tier1_valid_cas", t1[t1.ctd_link_status != "unmatched_invalid_cas"].dtxsid.nunique()),
         ("tier1_cas_matched_to_ctd", t1[t1.ctd_link_status == "matched_cas"].dtxsid.nunique()),
         ("tier1_accepted_ctd_link", a1.dtxsid.nunique()),
         ("tier1_accepted_with_human_gene_ixns", a1[a1.has_human_gene_ixns == "True"].dtxsid.nunique()),
         ("tier1_toxcast_catA_chemicals", t1[t1.in_toxcast_catA == "True"].dtxsid.nunique()),
         ("tier1_toxcast_catA_and_accepted_ctd_link", ca.dtxsid.nunique()),
         ("tier1_toxcast_catA_accepted_with_human_gene_ixns", ca[ca.has_human_gene_ixns == "True"].dtxsid.nunique())]
    pd.DataFrame(f, columns=["stage", "n_chemicals"]).to_csv(FUNNEL, index=False)
    print("--- final link funnel (Tier 1, chemical counts) ---")
    for s, n in f:
        print(f"{s:52s} {n:>6,}")
    print("wrote", FINAL, UNMATCHED, FUNNEL)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--finalize", action="store_true")
    args = ap.parse_args()
    finalize() if args.finalize else build()
