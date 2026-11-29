#!/usr/bin/env python3
"""Step 4.6 (pre-registered 2026-11-24): DTXSID validation of the CAS crosswalk and a one-time
exact-match rescue of Category A chemicals that have no accepted CTD link.
Rescue rule: exact DTXSID match to CTD, or exact normalized name/synonym match (lower-case,
whitespace collapse only). No fuzzy matching. Every hit is verified by a human before it counts.
  python3 scripts/10_ctd_rescue.py              -> validation + review worksheet
  python3 scripts/10_ctd_rescue.py --finalize   -> merge accepted rescues, write v2 crosswalk + funnel
"""
import csv, gzip, re, sys
import pandas as pd

TIER = "data/processed/chemicals_tiered_all_clean.csv"
XW = "data/processed/dsstox_ctd_chem_crosswalk.csv"
XW2 = "data/processed/dsstox_ctd_chem_crosswalk_v2.csv"
EX = "data/processed/identity_exclusions_v1.csv"
CTD_CHEM = "data/raw/ctd/CTD_chemicals.tsv.gz"
IXN = "data/processed/ctd_human_ixns_v1.parquet"
STATES = "data/processed/toxcast_endpoint_states_v1.csv"
VALID = "results/crosswalk_dtxsid_validation.csv"
REVIEW = "results/ctd_rescue_review.csv"
FUNNEL2 = "results/funnel_ctd_link_v2.csv"
DECISIONS = {"accepted", "excluded", "ambiguous"}
EXPECTED_CATA = 786


def norm_id(x):
    return re.sub(r"^MESH:", "", str(x).strip())


def norm_name(x):
    return " ".join(str(x).lower().split())


def istrue(s):
    return s.astype(str).str.strip().str.lower().isin(["true", "1", "yes"])


def find_catA_set(tier, xw):
    """Category A chemicals (expected 786) rebuilt from the endpoint states file. Tries a few
    plausible definitions and keeps the first that gives 786 and contains every flagged crosswalk row."""
    st = pd.read_csv(STATES, dtype=str, keep_default_na=False,
                     usecols=["dtxsid", "category", "activity_state", "n_samples"])
    a = st[st.category == "A"]
    t1 = set(tier[tier.tier == "Tier 1"].dtxsid)
    flagged = set(xw[istrue(xw.in_toxcast_catA)].dtxsid) & t1
    st_ok = ~a.activity_state.str.startswith(("unavailable", "qc"))
    base = {"any Category A row": set(a.dtxsid),
            "Category A row with a usable state": set(a[st_ok].dtxsid),
            "Category A row with n_samples > 0": set(a[pd.to_numeric(a.n_samples, errors="coerce").fillna(0) > 0].dtxsid)}
    cands = {}
    for k, v in base.items():
        cands[k] = v
        cands[k + ", Tier 1 only"] = v & t1
    print("Candidate definitions of a Category A chemical:")
    for k, v in cands.items():
        print(f"  {k}: {len(v)} chemicals; contains all {len(flagged)} flagged rows: {flagged <= v}")
    ok = [k for k, v in cands.items() if len(v) == EXPECTED_CATA and flagged <= v]
    if not ok:
        sys.exit("No candidate definition gives exactly 786 chemicals. Stop and check the candidate definitions.")
    print(f"Using: {ok[0]}")
    return cands[ok[0]]


def load_ctd_chem():
    n, header = 0, None
    with gzip.open(CTD_CHEM, "rt", encoding="utf-8") as f:
        for line in f:
            if not line.startswith("#"):
                break
            n += 1
            if line.startswith("# ChemicalName"):
                header = line[2:].rstrip("\n").split("\t")
    if header is None:
        sys.exit("Could not find the '# ChemicalName' header line in CTD_chemicals.")
    d = pd.read_csv(CTD_CHEM, sep="\t", skiprows=n, names=header, dtype=str,
                    keep_default_na=False, quoting=csv.QUOTE_NONE, encoding="utf-8")
    for c in ["ChemicalName", "ChemicalID", "CasRN", "DTXSID", "MESHSynonyms", "CTDCuratedSynonyms"]:
        if c not in d.columns:
            sys.exit(f"CTD_chemicals is missing expected column {c}; columns are {d.columns.tolist()}")
    d["cid"] = d.ChemicalID.map(norm_id)
    return d


def main():
    finalize = "--finalize" in sys.argv
    xw = pd.read_csv(XW, dtype=str, keep_default_na=False)
    ex = pd.read_csv(EX, dtype=str, keep_default_na=False)
    tier = pd.read_csv(TIER, dtype=str, keep_default_na=False)
    ctd = load_ctd_chem()
    xw["cid"] = xw.ctd_chemical_id.map(norm_id)

    catA_set = find_catA_set(tier, xw)
    t1_set = set(tier[tier.tier == "Tier 1"].dtxsid)
    acc_set = set(xw[xw.decision == "accepted"].dtxsid)
    print(f"Baseline from v1 crosswalk: Tier 1 accepted links {len(acc_set & t1_set)} (expected 608); "
          f"Category A and accepted {len(acc_set & catA_set)} (expected 426)")

    if not finalize:
        # 1. independent validation of accepted CAS links against CTD's own DTXSID
        acc = xw[xw.decision == "accepted"].merge(ctd[["cid", "DTXSID", "CasRN"]], on="cid", how="left")
        acc["dtxsid_check"] = acc.apply(
            lambda r: "ctd_has_no_dtxsid" if r.DTXSID == "" else ("agree" if r.DTXSID == r.dtxsid else "disagree"), axis=1)
        vc = acc.dtxsid_check.value_counts().to_dict()
        print("Accepted CAS links vs CTD DTXSID:", vc)
        acc[acc.dtxsid_check == "disagree"][["dtxsid", "cas_clean", "ctd_chemical_id", "ctd_chemical_name", "DTXSID"]] \
            .to_csv(VALID, index=False)
        print(f"Disagreements written to {VALID} (check each one).")

        # 2. rescue candidates
        target_ids = sorted(catA_set - acc_set - set(ex.dtxsid))
        print(f"Category A chemicals without an accepted link (excluding identity exclusions): {len(target_ids)}")
        name_idx = {}
        for cid, nm, m, c in zip(ctd.cid, ctd.ChemicalName, ctd.MESHSynonyms, ctd.CTDCuratedSynonyms):
            for s in [nm] + m.split("|") + c.split("|"):
                s = norm_name(s)
                if s:
                    name_idx.setdefault(s, set()).add(cid)
        dtx_idx = ctd[ctd.DTXSID != ""].groupby("DTXSID").cid.apply(set).to_dict()
        ctd_by = ctd.drop_duplicates("cid").set_index("cid")
        tier_by = tier.drop_duplicates("dtxsid").set_index("dtxsid")
        rows = []
        for d in target_ids:
            t = tier_by.loc[d] if d in tier_by.index else None
            names = set()
            if t is not None:
                for col in ("canonical_name", "source_names"):
                    for s in re.split(r"[|;]", t[col]):
                        if norm_name(s):
                            names.add(norm_name(s))
            cands = {}
            for cid in dtx_idx.get(d, set()):
                cands.setdefault(cid, set()).add("dtxsid")
            for s in names:
                for cid in name_idx.get(s, set()):
                    cands.setdefault(cid, set()).add("name")
            cas = (t["cas_number"] if t is not None else "").strip()
            for cid, how in sorted(cands.items()):
                c = ctd_by.loc[cid]
                cas_status = "ctd_missing" if c.CasRN == "" else ("same" if c.CasRN == cas else "differs")
                dtx_status = "ctd_missing" if c.DTXSID == "" else ("same" if c.DTXSID == d else "differs")
                rows.append(dict(dtxsid=d, cas_number=cas, fda_name=(t["source_names"] if t is not None else ""),
                                 canonical_name=(t["canonical_name"] if t is not None else ""),
                                 ctd_chemical_id=cid, ctd_chemical_name=c.ChemicalName, ctd_cas=c.CasRN,
                                 ctd_dtxsid=c.DTXSID, matched_by="+".join(sorted(how)), cas_status=cas_status,
                                 dtxsid_status=dtx_status, n_candidates_for_chemical=len(cands), decision="", note=""))
        rv = pd.DataFrame(rows)
        try:
            open(REVIEW).close()
            sys.exit(f"{REVIEW} already exists; not overwriting your decisions. Delete it to regenerate.")
        except FileNotFoundError:
            pass
        rv.to_csv(REVIEW, index=False)
        print(f"Rescue candidates: {len(rv)} rows for {rv.dtxsid.nunique() if len(rv) else 0} chemicals. "
              f"By match type: {rv.matched_by.value_counts().to_dict() if len(rv) else {}}")
        print(f"Wrote {REVIEW}. Verify EVERY row on the CTD site, fill 'decision' (accepted/excluded/ambiguous), "
              "then run with --finalize.")
        return

    # ---- finalize ----
    rv = pd.read_csv(REVIEW, dtype=str, keep_default_na=False)
    bad = rv[~rv.decision.isin(DECISIONS)]
    if len(bad):
        sys.exit(f"{len(bad)} review rows have a blank or invalid decision. Fix them first:\n"
                 + bad[["dtxsid", "ctd_chemical_name", "decision"]].to_string())
    acc = rv[rv.decision == "accepted"]
    if acc.dtxsid.duplicated().any():
        sys.exit("A chemical has more than one accepted rescue link:\n"
                 + acc[acc.dtxsid.duplicated(keep=False)][["dtxsid", "ctd_chemical_name"]].to_string())
    existing = xw[xw.decision == "accepted"]
    clash = acc[acc.ctd_chemical_id.map(norm_id).isin(existing.cid) | acc.ctd_chemical_id.map(norm_id).duplicated(keep=False)]
    if len(clash):
        sys.exit("A rescued link shares a CTD ID with another accepted chemical (double-counting risk):\n"
                 + clash[["dtxsid", "ctd_chemical_id", "ctd_chemical_name"]].to_string())
    ixn = pd.read_parquet(IXN, columns=["ChemicalID", "GeneID"])
    ixn["cid"] = ixn.ChemicalID.map(norm_id)
    g = ixn.groupby("cid").agg(n_rows=("GeneID", "size"), n_genes=("GeneID", "nunique"))
    style_true = "True" if xw.has_human_gene_ixns.isin(["True", "False"]).any() else "true"
    style_false = "False" if style_true == "True" else "false"
    out = xw.drop(columns=["cid"]).copy()
    for _, r in acc.iterrows():
        cid = norm_id(r.ctd_chemical_id)
        nr = int(g.n_rows.get(cid, 0)); ng = int(g.n_genes.get(cid, 0))
        vals = dict(dtxsid=r.dtxsid, cas_clean=r.cas_number, ctd_chemical_id=cid, ctd_chemical_name=r.ctd_chemical_name,
                    match_basis="rescue_" + r.matched_by, name_agreement="rescue", decision="accepted",
                    evidence=f"rescue: {r.matched_by}; cas {r.cas_status}; dtxsid {r.dtxsid_status}",
                    tier="Tier 1", in_toxcast_catA=style_true, ctd_link_status="accepted_rescue", n_human_gene_ixn_rows=str(nr),
                    n_human_genes=str(ng), has_human_gene_ixns=style_true if nr > 0 else style_false)
        m = out.dtxsid == r.dtxsid
        if m.any():
            for k, v in vals.items():
                out.loc[m, k] = v
        else:
            row = {c: "" for c in out.columns}
            row.update(vals)
            out = pd.concat([out, pd.DataFrame([row])], ignore_index=True)
    out.to_csv(XW2, index=False)
    a = out[(out.decision == "accepted") & ~out.dtxsid.isin(ex.dtxsid)]
    t1_set = set(tier[tier.tier == "Tier 1"].dtxsid)
    n_acc_t1 = len(set(a.dtxsid) & t1_set)
    n_catA_acc = len(set(a.dtxsid) & catA_set)
    n_catA_hum = len(set(a[istrue(a.has_human_gene_ixns)].dtxsid) & catA_set)
    funnel = pd.DataFrame([
        ("tier1_chemicals", int((tier.tier == "Tier 1").sum())),
        ("tier1_accepted_ctd_link_v2", int(n_acc_t1)),
        ("tier1_toxcast_catA_chemicals", EXPECTED_CATA),
        ("rescued_links_accepted", int(len(acc))),
        ("tier1_toxcast_catA_and_accepted_ctd_link_v2", int(n_catA_acc)),
        ("tier1_toxcast_catA_accepted_with_human_gene_ixns_v2", int(n_catA_hum))], columns=["step", "n"])
    funnel.to_csv(FUNNEL2, index=False)
    print(funnel.to_string(index=False))
    print(f"wrote {XW2} and {FUNNEL2}")


if __name__ == "__main__":
    main()
