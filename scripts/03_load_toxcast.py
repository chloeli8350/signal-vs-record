"""
Step 2.3 - Load ToxCast mc5-6 summary file and filter to Tier 1 chemicals.

Usage (from project root, with .venv active):
    python scripts/03_load_toxcast.py \
        --mc5 data/raw/toxcast/mc5-6_winning_model_fits-flags_invitrodbv4_3_AUG2024.csv \
        --chems data/processed/chemicals_tiered_all_clean.csv

Outputs:
    data/interim/toxcast_tier1_raw.parquet   (all columns kept as text; convert later, deliberately)
    results/funnel_stage2a.csv               (Tier 1 chemicals present vs absent in ToxCast)

Absent chemicals are NOT inactive: they were not measured (Sec. 3).
"""
import argparse
import os
import pandas as pd

CHEM_COL = "dsstox_substance_id"   # verified 2026-11-22 in mc5-6 v4.3 file


def main(a):
    chems = pd.read_csv(a.chems, dtype=str, keep_default_na=False)
    tier1 = chems.loc[chems["tier"] == "Tier 1", "dtxsid"]
    tier1 = set(tier1[tier1.str.startswith("DTXSID")])
    print(f"Tier 1 chemicals with a DTXSID: {len(tier1)}")

    kept, n_rows, n_no_id = [], 0, 0
    for chunk in pd.read_csv(a.mc5, dtype=str, keep_default_na=False, chunksize=250_000):
        n_rows += len(chunk)
        n_no_id += (chunk[CHEM_COL].str.strip() == "").sum()
        kept.append(chunk[chunk[CHEM_COL].isin(tier1)])
    df = pd.concat(kept, ignore_index=True)

    os.makedirs("data/interim", exist_ok=True)
    os.makedirs("results", exist_ok=True)
    df.to_parquet("data/interim/toxcast_tier1_raw.parquet", index=False)

    present = set(df[CHEM_COL])
    funnel = pd.DataFrame([
        dict(stage="2a_tier1_input", n_chemicals=len(tier1), note="Tier 1 from chemicals_tiered_all_clean.csv"),
        dict(stage="2a_present_in_toxcast", n_chemicals=len(present), note="at least one mc5-6 row (any assay)"),
        dict(stage="2a_absent_from_toxcast", n_chemicals=len(tier1 - present), note="not measured; NOT inactive"),
    ])
    funnel.to_csv("results/funnel_stage2a.csv", index=False)
    pd.Series(sorted(tier1 - present), name="dtxsid").to_csv("results/tier1_absent_from_toxcast.csv", index=False)

    print(f"mc5-6 rows read: {n_rows}  (rows with no DTXSID: {n_no_id})")
    print(f"rows kept for Tier 1: {len(df)}  | assay endpoints: {df['aeid'].nunique()}")
    print(funnel.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--mc5", required=True)
    p.add_argument("--chems", required=True)
    main(p.parse_args())
