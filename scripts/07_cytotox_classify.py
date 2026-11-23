"""
Part 3, Step 3.3 - Cytotoxicity burst classification of ACTIVE endpoint results (Option 1).
Rules: docs/decision_log.md (2026-11-22 cytotox gate) and docs/cytotox_crosswalk.md.

Usage (project root, .venv active):
    python scripts/07_cytotox_classify.py \
        --burst data/raw/toxcast/cytotox_invitrodb_v4_3_AUG2025.xlsx

Input : data/processed/toxcast_endpoint_states_v1.csv (Steps 2.8-2.9)
Output: data/processed/toxcast_endpoint_states_cytotox_v1.csv
Original activity columns are kept unchanged; new columns are added.

cytotox_class (active results only; others = not_active):
  not_near_burst            AC50 < cytotox_lower_bound_um
  in_or_above_burst_region  AC50 >= cytotox_lower_bound_um
  inconclusive_cytotox      lower bound at tcpl default (log10 = 3, 1000 uM; burst hit rate < 5%),
                            or active with no usable AC50
  cytotox_unavailable       chemical not in burst file / ntested = 0, or active AC50 only in non-uM units
Activity flags for the three pre-specified analyses:
  strict_gene_specific_active      primary: active AND not_near_burst
  sensitivity_gene_specific_active no_burst_detected variant: also counts tested-but-default (rate < 5%)
  unfiltered_active                fully unfiltered sensitivity (Sec. 8.2): active, no cytotox exclusion
"""
import argparse
import numpy as np
import pandas as pd

DEFAULT_LOWER_LOG = 3.0


def main(a):
    ep = pd.read_csv("data/processed/toxcast_endpoint_states_v1.csv", dtype=str, keep_default_na=False)
    bu = pd.read_excel(a.burst, dtype={"dsstox_substance_id": str})
    bu = bu[bu["dsstox_substance_id"].notna()]
    if bu["dsstox_substance_id"].duplicated().any():
        raise SystemExit("Duplicate DTXSIDs in burst file")
    b = bu[["dsstox_substance_id", "cytotox_lower_bound_um", "cytotox_lower_bound_log", "cytotox_median_um",
            "ntested", "nhit"]].rename(columns={
        "dsstox_substance_id": "dtxsid", "cytotox_lower_bound_um": "burst_lower_bnd_um",
        "cytotox_lower_bound_log": "burst_lower_bnd_log", "cytotox_median_um": "burst_cyto_pt_um",
        "ntested": "burst_ntested", "nhit": "burst_nhit"})
    n0 = len(ep)
    out = ep.merge(b, on="dtxsid", how="left", validate="many_to_one")
    assert len(out) == n0, "join changed row count"

    active = out["activity_state"] == "active"
    ac50 = pd.to_numeric(out["ac50_um_median_active"], errors="coerce")
    lower = pd.to_numeric(out["burst_lower_bnd_um"], errors="coerce")
    lower_log = pd.to_numeric(out["burst_lower_bnd_log"], errors="coerce")
    ntest = pd.to_numeric(out["burst_ntested"], errors="coerce")
    has_um = out["conc_unit"].str.split("|").apply(lambda u: "uM" in u)
    at_default = lower_log.round(6).eq(DEFAULT_LOWER_LOG)
    untested = lower.isna() | ntest.isna() | ntest.eq(0)

    cls = np.select(
        [~active,
         active & untested,
         active & ac50.isna() & ~has_um,
         active & at_default,
         active & ac50.isna(),
         active & (ac50 < lower),
         active & (ac50 >= lower)],
        ["not_active", "cytotox_unavailable", "cytotox_unavailable", "inconclusive_cytotox",
         "inconclusive_cytotox", "not_near_burst", "in_or_above_burst_region"],
        "inconclusive_cytotox")
    out["cytotox_class"] = cls
    out["burst_lower_bnd_is_default"] = at_default
    out["ac50_to_burst_ratio"] = np.where(lower > 0, ac50 / lower, np.nan)

    sens = np.where(active & at_default & ~untested & ac50.notna(), "no_burst_detected", cls)
    out["cytotox_class_sensitivity"] = sens
    out["strict_gene_specific_active"] = out["cytotox_class"].eq("not_near_burst")
    out["sensitivity_gene_specific_active"] = out["cytotox_class_sensitivity"].isin(["not_near_burst", "no_burst_detected"])
    out["unfiltered_active"] = active

    out.to_csv("data/processed/toxcast_endpoint_states_cytotox_v1.csv", index=False)
    chem = out.drop_duplicates("dtxsid")
    print(f"Linkage: {int(chem['burst_lower_bnd_um'].notna().sum())} of {len(chem)} chemicals found in burst file; "
          f"{int((chem['burst_lower_bnd_um'].notna() & ~pd.to_numeric(chem['burst_lower_bnd_log'], errors='coerce').round(6).eq(DEFAULT_LOWER_LOG)).sum())} with a measured (non-default) lower bound")
    for cat in ["A", "B"]:
        s = out[out["category"] == cat]
        print(f"\n=== Category {cat}: {len(s)} chemical x endpoint rows, {int((s['activity_state']=='active').sum())} active ===")
        print("PRIMARY cytotox_class (active only):")
        print(s.loc[s["activity_state"] == "active", "cytotox_class"].value_counts().to_string())
        print(f"counted as active -> primary strict: {int(s['strict_gene_specific_active'].sum())} | "
              f"no_burst_detected variant: {int(s['sensitivity_gene_specific_active'].sum())} | "
              f"unfiltered: {int(s['unfiltered_active'].sum())}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--burst", default="data/raw/toxcast/cytotox_invitrodb_v4_3_AUG2025.xlsx")
    main(p.parse_args())
