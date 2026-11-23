"""Facts needed to write the Step 2.8-2.9 rules (sample collapse + QC flags).
Usage (project root, .venv active):  python scripts/python/inspect_flags.py
"""
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_colwidth", 120)

cols = ["dsstox_substance_id", "aeid", "spid", "hitc", "modl", "fitc", "mc6_flags", "flag.length", "conc_unit"]
d = pd.read_parquet("data/interim/toxcast_tier1_raw.parquet", columns=cols)
elig = pd.read_csv("data/processed/assay_eligibility_draft.csv", dtype=str)
a_ids = set(elig.loc[elig["category"] == "A", "aeid"])
d["is_A"] = d["aeid"].isin(a_ids)

print("rows (all Tier 1):", len(d), "| rows on Category A assays:", int(d["is_A"].sum()))
d = d[d["is_A"]]                      # only what Steps 2.8-2.9 will use

h = pd.to_numeric(d["hitc"], errors="coerce")
print("\nhitc bins (Category A rows):")
print(pd.cut(h, [-1.01, -1e-9, 0.1, 0.5, 0.9, 1.0]).value_counts(sort=False).to_string(), "| missing:", int(h.isna().sum()))

print("\nmodl:"); print(d["modl"].value_counts().head(15).to_string())
print("\nfitc:"); print(d["fitc"].value_counts().head(25).to_string())
print("\nflag.length:"); print(d["flag.length"].value_counts().head(10).to_string())

fl = d["mc6_flags"].replace({"": None, "NA": None}).dropna().str.split(r"\s*\|\s*").explode().str.strip()
print("\nindividual mc6 flags (Category A rows):"); print(fl.value_counts().head(30).to_string())

act = d[h >= 0.9]
fla = act["mc6_flags"].replace({"": None, "NA": None}).dropna().str.split(r"\s*\|\s*").explode().str.strip()
print(f"\nflags on ACTIVE rows (hitc >= 0.9, n={len(act)}):"); print(fla.value_counts().head(20).to_string())

s = d.groupby(["dsstox_substance_id", "aeid"])["spid"].nunique()
print("\nsamples per chemical-endpoint:"); print(s.value_counts().sort_index().head(10).to_string())
print("chemical-endpoint pairs:", len(s), "| chemicals:", d["dsstox_substance_id"].nunique())
print("\nconc_unit:"); print(d["conc_unit"].value_counts(dropna=False).to_string())
