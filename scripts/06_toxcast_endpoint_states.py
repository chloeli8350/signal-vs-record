"""
Steps 2.8-2.9 - Collapse samples to chemical x endpoint and code activity_state (docs/endpoint_state_rules.md).

Usage (project root, .venv active):
    python scripts/06_toxcast_endpoint_states.py

Inputs : data/interim/toxcast_tier1_raw.parquet, data/processed/assay_eligibility_v1.csv (frozen, tag assay_elig_v1)
Output : data/processed/toxcast_endpoint_states_v1.csv  (Category A and B endpoints; column `category`)
         results/endpoint_state_counts.csv
"""
import numpy as np
import pandas as pd

ACTIVE = 0.90       # RN 6.3
BORDER_LO = 0.10    # DECISION 1 (S5)
FLAG_MAX = 3        # S3: >= 3 flags on an active -> inconclusive
FITC_UNRELIABLE = {"36"}
NA = {"", "NA", "NaN", "nan", "None"}

MEAS = {"binding reporter": "binding", "enzyme reporter": "enzyme_activity",
        "biochemical reporter": "enzyme_activity", "inducible reporter": "receptor_transactivation",
        "functional reporter": "functional", "ratiometric": "target_engagement",
        "conformation reporter": "binding"}


def sample_state(hitc, modl, fitc, nflag, strict=True):
    if np.isnan(hitc) or modl.strip().lower() == "none":
        return "unavailable"
    if hitc < 0:
        return "inconclusive"
    if hitc >= ACTIVE:
        if strict and (fitc in FITC_UNRELIABLE or nflag >= FLAG_MAX):
            return "inconclusive"
        return "active"
    if strict and hitc >= BORDER_LO:
        return "inconclusive"
    return "inactive_evaluable"


def collapse(states):
    a = (states == "active").sum(); i = (states == "inactive_evaluable").sum()
    inc = (states == "inconclusive").sum()
    ev = a + i
    if ev:
        if a >= ev / 2: return "active"
        if a == 0: return "inactive_evaluable"
        return "inconclusive"
    return "inconclusive" if inc else "unavailable"


def main():
    el = pd.read_csv("data/processed/assay_eligibility_v1.csv", dtype=str, keep_default_na=False)
    el = el[el["category"].isin(["A", "B"])]
    cols = ["dsstox_substance_id", "aeid", "aenm", "spid", "hitc", "modl", "fitc", "flag.length", "ac50", "conc_unit"]
    d = pd.read_parquet("data/interim/toxcast_tier1_raw.parquet", columns=cols)
    d = d[d["aeid"].isin(set(el["aeid"]))].copy()

    h = pd.to_numeric(d["hitc"].where(~d["hitc"].isin(NA)), errors="coerce").to_numpy()
    nf = pd.to_numeric(d["flag.length"].where(~d["flag.length"].isin(NA)), errors="coerce").fillna(0).to_numpy()
    modl, fitc = d["modl"].fillna("").to_numpy(), d["fitc"].fillna("").str.strip().to_numpy()
    d["s_strict"] = [sample_state(h[k], modl[k], fitc[k], nf[k], True) for k in range(len(d))]
    d["s_binary"] = [sample_state(h[k], modl[k], fitc[k], nf[k], False) for k in range(len(d))]
    d["hitc_num"] = h
    ac = pd.to_numeric(d["ac50"].where(~d["ac50"].isin(NA)), errors="coerce")
    d["ac50_um_active"] = ac.where((d["s_strict"] == "active") & (d["conc_unit"].str.strip() == "uM"))

    key = ["dsstox_substance_id", "aeid"]
    d["dsstox_substance_id"] = d["dsstox_substance_id"].astype(str)
    d["aeid"] = d["aeid"].astype(str)

    def counts(col, prefix):
        c = pd.crosstab([d["dsstox_substance_id"], d["aeid"]], d[col])
        for st in ["active", "inactive_evaluable", "inconclusive", "unavailable"]:
            if st not in c.columns:
                c[st] = 0
        return c[["active", "inactive_evaluable", "inconclusive", "unavailable"]].add_prefix(prefix)

    def collapse_vec(c, p):
        a, i, inc = c[p + "active"], c[p + "inactive_evaluable"], c[p + "inconclusive"]
        ev = a + i
        return np.select([(ev > 0) & (a >= ev / 2), (ev > 0) & (a == 0), ev > 0, inc > 0],
                         ["active", "inactive_evaluable", "inconclusive", "inconclusive"], "unavailable")

    cs, cb = counts("s_strict", "s_"), counts("s_binary", "b_")
    out = cs.join(cb)
    out["activity_state"] = collapse_vec(out, "s_")
    out["activity_state_epa_binary"] = collapse_vec(out, "b_")
    out = out.rename(columns={"s_active": "n_active", "s_inactive_evaluable": "n_inactive",
                              "s_inconclusive": "n_inconclusive", "s_unavailable": "n_unavailable"})
    out = out.drop(columns=[c for c in out.columns if c.startswith("b_")])

    g = d.groupby(key, sort=False)
    d["hitc_txt"] = pd.Series(h, index=d.index).map(lambda v: "NA" if np.isnan(v) else f"{v:.3f}")
    extra = pd.DataFrame({
        "n_samples": g["spid"].nunique(),
        "hitc_values": g["hitc_txt"].agg("|".join),
        "ac50_um_median_active": g["ac50_um_active"].median(),
        "conc_unit": g["conc_unit"].agg(lambda s: "|".join(sorted(set(s.astype(str))))),
        "aenm": g["aenm"].first(),
    })
    out = out.join(extra).reset_index()

    keep = ["aeid", "category", "family", "ncbi_gene_id", "intended_target_name", "design_type",
            "assay_source", "signal_direction", "compat_candidate_provisional"]
    out = out.merge(el[keep], on="aeid", how="left")
    out["measurement_type"] = out["design_type"].str.strip().map(MEAS).fillna("other")
    name = out["aenm"].fillna("").str.lower()
    out["mode"] = np.where(name.str.contains("antagonist"), "antagonist",
                  np.where(name.str.contains("agonist"), "agonist", out["signal_direction"].fillna("").str.strip()))
    out["redundancy_group"] = out["assay_source"] + " | " + out["ncbi_gene_id"] + " | " + out["mode"]
    out = out.rename(columns={"dsstox_substance_id": "dtxsid"})

    # ---- checks (Step 2.9) ----
    assert not out.duplicated(["dtxsid", "aeid"]).any(), "duplicate chemical x endpoint"
    assert len(out) == d.groupby(["dsstox_substance_id", "aeid"]).ngroups
    out.to_csv("data/processed/toxcast_endpoint_states_v1.csv", index=False)

    cnt = (out.groupby(["category", "activity_state"]).size().unstack(fill_value=0))
    cnt.to_csv("results/endpoint_state_counts.csv")
    print(f"sample rows used: {len(d)} | chemical x endpoint rows: {len(out)} | chemicals: {out['dtxsid'].nunique()}")
    print("\nactivity_state by category:"); print(cnt.to_string())
    print("\nEPA-binary sensitivity (Category A):")
    print(out.loc[out["category"] == "A", "activity_state_epa_binary"].value_counts().to_string())
    print("\nsamples per pair (Category A):"); print(out.loc[out["category"] == "A", "n_samples"].value_counts().sort_index().to_string())
    a = out[out["category"] == "A"]
    print(f"\nCategory A: {a['dtxsid'].nunique()} chemicals, {a['ncbi_gene_id'].nunique()} genes, "
          f"{a.groupby(['dtxsid','ncbi_gene_id']).ngroups} chemical-gene pairs")


if __name__ == "__main__":
    main()
