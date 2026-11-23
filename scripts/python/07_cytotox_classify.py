"""
Step 3.3 - Cytotoxicity burst classification (Option 1 only).

Usage (from the project root):
    python scripts/python/03_cytotox_classify.py \
        --endpoints data/processed/toxcast_endpoint_states_v1.csv \
        --burst     ~/Documents/NCISC/cytotox_invitrodb_v4_3_AUG2025.xlsx \
        --out       data/processed/toxcast_endpoint_states_cytotox_v1.csv

BEFORE RUNNING: fill in the COLUMN MAP below with the exact column names you
verified in Step 3.1 (docs/cytotox_crosswalk.md). Nothing here assumes names
beyond what was verified in cytotox_invitrodb_v4_3_AUG2025.xlsx; the endpoint (EP)
columns still need checking against your Part 2 file.
"""
import argparse
import numpy as np
import pandas as pd

# ---- COLUMN MAP: edit to match YOUR files (from docs/cytotox_crosswalk.md) ----
EP = dict(            # endpoint-level results file (one row per chemical x assay endpoint)
    chem="dsstox_substance_id",   # or "chid" if that's the shared key
    aeid="aeid",
    hit="hitc",                   # activity call / hit probability
    ac50="ac50",                  # potency
    unit="conc_unit",             # only "uM" rows are comparable with the burst bound (uM)
)
BU = dict(            # cytotox_invitrodb_v4_3_AUG2025.xlsx (verified 2026-11-22)
    chem="dsstox_substance_id",
    lower="cytotox_lower_bound_um",
    lower_log="cytotox_lower_bound_log",
    point="cytotox_median_um",
    ntst="ntested",
    nhit="nhit",
)
DEFAULT_LOWER_LOG = 3.0  # 1000 uM: tcpl default when no burst lower bound is estimated
HIT_THRESHOLD = 0.9    # must match the active definition you pre-specified in Part 2
AC50_IS_LOG10 = False  # set True if your AC50 values are log10(uM) (range roughly -3..3)
# -------------------------------------------------------------------------------


def classify(row):
    if not row["_active"]:
        return "not_active"
    if row["_non_um"]:
        return "cytotox_unavailable"          # AC50 not in uM: cannot compare with burst bound
    if pd.isna(row["_lower_um"]) or pd.isna(row["_ntst"]) or row["_ntst"] == 0:
        return "cytotox_unavailable"          # chemical not in burst file / not tested
    if row["_at_default"]:
        return "inconclusive_cytotox"         # lower bound is the 1000 uM default, not measured
    if pd.isna(row["_ac50_um"]):
        return "inconclusive_cytotox"         # active but no usable potency
    if row["_ac50_um"] < row["_lower_um"]:
        return "not_near_burst"
    return "in_or_above_burst_region"


def main(a):
    ep = pd.read_csv(a.endpoints, dtype={EP["chem"]: str}, low_memory=False)
    bu = (pd.read_excel(a.burst, dtype={BU["chem"]: str}) if a.burst.lower().endswith((".xlsx", ".xls"))
          else pd.read_csv(a.burst, dtype={BU["chem"]: str}, low_memory=False))
    bu = bu[bu[BU["chem"]].notna()]
    n0 = len(ep)

    dup = bu[BU["chem"]].duplicated(keep=False)
    if dup.any():
        raise SystemExit(f"Burst file has {dup.sum()} rows with duplicated chemical keys - resolve before joining.")

    b = bu[[BU["chem"], BU["lower"], BU["lower_log"], BU["point"], BU["ntst"], BU["nhit"]]].rename(columns={
        BU["chem"]: EP["chem"], BU["lower"]: "burst_lower_bnd_um", BU["lower_log"]: "burst_lower_bnd_log",
        BU["point"]: "burst_cyto_pt_um", BU["ntst"]: "burst_ntst", BU["nhit"]: "burst_nhit"})
    out = ep.merge(b, on=EP["chem"], how="left", validate="many_to_one")
    assert len(out) == n0, "Join changed the row count"

    ac50 = pd.to_numeric(out[EP["ac50"]], errors="coerce")
    out["_ac50_um"] = 10 ** ac50 if AC50_IS_LOG10 else ac50
    if EP["unit"] in out.columns:
        out.loc[out[EP["unit"]].astype(str).str.strip() != "uM", "_ac50_um"] = np.nan
        out["_non_um"] = out[EP["unit"]].astype(str).str.strip() != "uM"
    else:
        out["_non_um"] = False
    out["_lower_um"] = pd.to_numeric(out["burst_lower_bnd_um"], errors="coerce")
    out["_ntst"] = pd.to_numeric(out["burst_ntst"], errors="coerce")
    out["_nhit"] = pd.to_numeric(out["burst_nhit"], errors="coerce")
    out["_at_default"] = pd.to_numeric(out["burst_lower_bnd_log"], errors="coerce").round(6).eq(DEFAULT_LOWER_LOG)
    out["burst_lower_bnd_is_default"] = out["_at_default"]
    out["_active"] = pd.to_numeric(out[EP["hit"]], errors="coerce") >= HIT_THRESHOLD

    out["cytotox_class"] = out.apply(classify, axis=1)
    out["strict_gene_specific_active"] = out["cytotox_class"].eq("not_near_burst")
    # Pre-specified sensitivity analysis: tested-but-default lower bound (burst hit rate <5%) counts as no burst
    sens = (out["cytotox_class"].eq("inconclusive_cytotox") & out["_at_default"]
            & out["_ntst"].gt(0) & out["_ac50_um"].notna())
    out["cytotox_class_sensitivity"] = out["cytotox_class"].mask(sens, "no_burst_detected")
    out["sensitivity_gene_specific_active"] = out["cytotox_class_sensitivity"].isin(["not_near_burst", "no_burst_detected"])
    out["ac50_to_burst_ratio"] = np.where(out["_lower_um"] > 0, out["_ac50_um"] / out["_lower_um"], np.nan)
    out = out.drop(columns=[c for c in out.columns if c.startswith("_")])

    out.to_csv(a.out, index=False)
    print("rows:", len(out))
    print("PRIMARY:"); print(out["cytotox_class"].value_counts().to_string())
    print("SENSITIVITY:"); print(out["cytotox_class_sensitivity"].value_counts().to_string())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--endpoints", required=True)
    p.add_argument("--burst", required=True)
    p.add_argument("--out", required=True)
    main(p.parse_args())
