"""Step 22 (Amendment O, methodology 8.4): Tier 2 identity sensitivity.

Runs the frozen scripts 03, 06, 07 and 12b UNCHANGED inside a temporary folder: first for Tier 1 (reproduction
check against the committed tables), then for Tier 2. Nothing frozen is overwritten.
Run from the project root:  python scripts/22_tier2_sensitivity.py
Needs data/raw/toxcast/mc5-6_winning_model_fits-flags_invitrodbv4_3_AUG2024.csv (SHA-256 checked).
Outputs: results/step22_reproduction_check.csv, step22_tier2_funnel.csv, step22_tier2_sensitivity.csv,
         data/processed/obs_table_tier2_v1.csv
CTD presence comes from ctd_pubmed_counts_v1.parquet (one row per chemical-gene-type), so y_simple and
chemical-level PubMed counts are not available here and are dropped from the Tier 2 table."""
import csv, hashlib, importlib.util, os, shutil, subprocess, sys, tempfile
import numpy as np
import pandas as pd

ROOT = os.getcwd()
MC5 = "data/raw/toxcast/mc5-6_winning_model_fits-flags_invitrodbv4_3_AUG2024.csv"
BURST = "data/raw/toxcast/cytotox_invitrodb_v4_3_AUG2025.xlsx"
SEED = 20261127


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def registered_hash(name):
    with open("docs/data_versions.csv", encoding="utf-8", errors="replace") as fh:
        return next(r["sha256"] for r in csv.DictReader(fh) if r["local_filename"] == name)


def run(work, script, *args):
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", script), *args], cwd=work, check=True,
                   stdout=subprocess.DEVNULL)


def build(tier):
    """Return (states, observations, population size) for one identity tier using the frozen scripts."""
    work = tempfile.mkdtemp(prefix="tier_")
    for d in ["data/processed", "data/interim", "results"]:
        os.makedirs(os.path.join(work, d))
    for f in ["data/processed/assay_eligibility_v1.csv", "data/processed/identity_exclusions_v1.csv",
              "results/compat_labels_reviewer1_filled.csv", "results/compat_agreement.csv"]:
        shutil.copy(f, os.path.join(work, f))
    chems = pd.read_csv("data/processed/chemicals_tiered_all_clean.csv", dtype=str, keep_default_na=False)
    chems["tier"] = np.where(chems.tier == tier, "Tier 1", "other")  # script 03 selects the label "Tier 1"
    cpath = os.path.join(work, "data/processed/chems.csv")
    chems.to_csv(cpath, index=False)
    run(work, "03_load_toxcast.py", "--mc5", os.path.abspath(MC5), "--chems", cpath)
    run(work, "06_toxcast_endpoint_states.py")
    run(work, "07_cytotox_classify.py", "--burst", os.path.abspath(BURST))
    states = pd.read_csv(os.path.join(work, "data/processed/toxcast_endpoint_states_cytotox_v1.csv"),
                         dtype=str, keep_default_na=False)

    # crosswalk: this tier only, Category A availability recomputed from this run
    xw = pd.read_csv("data/processed/dsstox_ctd_chem_crosswalk_v2.csv", dtype=str, keep_default_na=False)
    ids = set(chems[chems.tier == "Tier 1"].dtxsid)
    xw = xw[xw.dtxsid.isin(ids)].copy()
    evaluable = states[(states.category == "A") & states.activity_state.isin(["active", "inactive_evaluable"])]
    if tier == "Tier 2":
        xw["in_toxcast_catA"] = xw.dtxsid.isin(set(evaluable.dtxsid)).astype(str)
    xw.to_csv(os.path.join(work, "data/processed/dsstox_ctd_chem_crosswalk_v2.csv"), index=False)

    ctd = pd.read_parquet("data/processed/ctd_pubmed_counts_v1.parquet", columns=["ChemicalID", "GeneID", "ctd_type"])
    ctd = ctd.assign(Interaction="", PubMedIDs="")
    ixn = os.path.join(work, "data/processed/ctd_presence.csv")
    ctd.to_csv(ixn, index=False)

    excl = set(pd.read_csv("data/processed/identity_exclusions_v1.csv", dtype=str).dtxsid)
    flag = xw.in_toxcast_catA.str.strip().str.lower().isin(["true", "1", "yes"])
    n_pop = xw[(xw.decision == "accepted") & flag & ~xw.dtxsid.isin(excl)].dtxsid.nunique()

    spec = importlib.util.spec_from_file_location("m12b", os.path.join(ROOT, "scripts/12b_build_obs_table.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.EXPECTED_POP, m.IXN = n_pop, ixn
    os.chdir(work)
    try:
        m.main()
    finally:
        os.chdir(ROOT)
    obs = pd.read_csv(os.path.join(work, m.OUT), dtype={"gid": str})
    funnel = {"tier": tier, "chemicals_in_tier": len(ids), "in_toxcast_any": states.dtxsid.nunique(),
              "with_evaluable_category_A": evaluable.dtxsid.nunique(),
              "analysis_population": n_pop, "observations": len(obs)}
    shutil.rmtree(work, ignore_errors=True)
    return states, obs, funnel


def rd(d, B=2000):
    d = d[d.A_strict.notna()]
    rng = np.random.default_rng(SEED)
    a = (d.A_strict > 0).to_numpy(); y = (d.y == 1).to_numpy()
    codes = pd.factorize(d.dtxsid)[0]; n = codes.max() + 1 if len(d) else 0
    cells = np.zeros((n, 4))  # per chemical: active, active&y, notactive, notactive&y
    np.add.at(cells, codes, np.column_stack([a, a & y, ~a, ~a & y]).astype(float))
    t = cells.sum(0)
    est = t[1] / t[0] - t[3] / t[2] if t[0] and t[2] else np.nan
    boots = []
    for _ in range(B):
        s = cells[rng.integers(0, n, n)].sum(0)
        if s[0] and s[2]:
            boots.append(s[1] / s[0] - s[3] / s[2])
    lo, hi = np.percentile(boots, [2.5, 97.5]) if boots else (np.nan, np.nan)
    return dict(n=len(d), chemicals=int(n), active=int(t[0]), y1_active=int(t[1]), y1_notactive=int(t[3]),
                risk_diff=round(float(est), 4), ci_lo=round(float(lo), 4), ci_hi=round(float(hi), 4))


def main():
    got, want = sha256(MC5), registered_hash(os.path.basename(MC5))
    print("mc5-6 sha256", got)
    if got != want:
        sys.exit(f"STOP: mc5-6 file does not match the registered hash {want}")

    # Tier 1 reproduction check
    s1, o1, f1 = build("Tier 1")
    ref_s = pd.read_csv("data/processed/toxcast_endpoint_states_cytotox_v1.csv", dtype=str, keep_default_na=False,
                        usecols=["dtxsid", "aeid", "activity_state", "cytotox_class"])
    ref_o = pd.read_csv("data/processed/obs_table_v1.csv", dtype={"gid": str})
    ms = ref_s.merge(s1[ref_s.columns], on=["dtxsid", "aeid"], how="outer", suffixes=("_ref", "_new"), indicator=True)
    key = ["scope", "dtxsid", "gid", "relationship"]
    mo = ref_o.merge(o1, on=key, how="outer", suffixes=("_ref", "_new"), indicator=True)
    rows = [("endpoint-state rows (frozen / rebuilt)", f"{len(ref_s)} / {len(s1)}", int((ms._merge != "both").sum()))]
    for c in ["activity_state", "cytotox_class"]:
        rows.append((c, "", int((ms[c + "_ref"] != ms[c + "_new"]).sum())))
    rows.append(("observation rows (frozen / rebuilt)", f"{len(ref_o)} / {len(o1)}", int((mo._merge != "both").sum())))
    for c in ["y", "identifier_only", "n_endpoints", "n_human_genes"]:
        rows.append((c, "", int((mo[c + "_ref"] != mo[c + "_new"]).sum())))
    for c in ["A_strict", "N_strict"]:
        x, z = mo[c + "_ref"], mo[c + "_new"]
        rows.append((c, "", int((~(np.isclose(x, z, equal_nan=True))).sum())))
    rep = pd.DataFrame(rows, columns=["item", "counts", "mismatches"])
    rep.to_csv("results/step22_reproduction_check.csv", index=False)
    print(rep.to_string(index=False))
    if rep.mismatches.sum():
        sys.exit("STOP: the harness does not reproduce the frozen Tier 1 tables; Tier 2 not run.")

    s2, o2, f2 = build("Tier 2")
    o2 = o2.drop(columns=["y_simple", "n_pubmed_ids", "log_pubmed"])
    o2.to_csv("data/processed/obs_table_tier2_v1.csv", index=False)
    pd.DataFrame([f1, f2]).to_csv("results/step22_tier2_funnel.csv", index=False)
    out = []
    for scope in ["primary", "primary_related"]:
        t1 = ref_o[ref_o.scope == scope]; t2 = o2[o2.scope == scope]
        for name, d in [("Tier 1", t1), ("Tier 2", t2), ("Tier 1 + Tier 2", pd.concat([t1, t2]))]:
            out.append({"population": name, "scope": scope, **rd(d)})
    out = pd.DataFrame(out)
    out.to_csv("results/step22_tier2_sensitivity.csv", index=False)
    print(pd.DataFrame([f1, f2]).to_string(index=False))
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
