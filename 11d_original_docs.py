#!/usr/bin/env python3
"""Documentation-only: original assay text + species tally per assay class. No activity or CTD data."""
import glob, pandas as pd

STATES = "data/processed/toxcast_endpoint_states_v1.csv"
INV = "results/compat_assay_class_inventory.csv"
ANN = "data/processed/assay_annotation.csv"
OUT = "results/compat_original_docs.md"
KEYS = ["assay_source", "design_type", "measurement_type", "mode", "signal_direction"]

inv = pd.read_csv(INV, dtype=str, keep_default_na=False)
inv["class_id"] = ["C%02d" % i for i in range(1, len(inv) + 1)]
st = pd.read_csv(STATES, dtype=str, keep_default_na=False, usecols=["aeid", "category"] + KEYS)
st = st[st.category == "A"].drop_duplicates("aeid")
m = st.merge(inv[KEYS + ["class_id"]], on=KEYS)
ann = pd.read_csv(ANN, dtype=str, keep_default_na=False)
ann.columns = [c.lower() for c in ann.columns]
m = m.merge(ann[["aeid", "test_system_organism", "target_species"]], on="aeid", how="left")

files = glob.glob("data/raw/toxcast/*assay_annotation*.xlsx") + glob.glob("data/raw/**/*assay_annotation*.xlsx", recursive=True)
raw = None
if files:
    for sheet, df in pd.read_excel(sorted(set(files))[0], sheet_name=None, dtype=str).items():
        df.columns = [str(c).strip().lower() for c in df.columns]
        if "aeid" in df.columns:
            raw = df.drop_duplicates("aeid"); print("Using sheet:", sheet); break
want = []
if raw is not None:
    want = [c for c in raw.columns if c in ("assay_desc", "assay_component_desc", "assay_component_endpoint_desc",
                                            "assay_component_target_desc", "organism", "species", "tissue", "cell_short_name")]
    print("Raw fields found:", want)
    m = m.merge(raw[["aeid"] + want].rename(columns={c: "raw_" + c for c in want}), on="aeid", how="left")
else:
    print("RAW XLSX NOT FOUND: species tally only. Check data/raw for the assay_annotations xlsx.")

out = ["# Original documentation + species tally per class (no results)\n"]
for cid, g in m.groupby("class_id"):
    g = g.sort_values("aeid", key=lambda s: s.astype(int))
    out.append("\n## " + cid + " (" + str(len(g)) + " endpoints)")
    out.append("test_system_organism counts: " + str(g.test_system_organism.replace("", "(blank)").value_counts().to_dict()))
    out.append("target_species counts: " + str(g.target_species.replace("", "(blank)").value_counts().to_dict()))
    for c in want:
        if c in ("organism", "species"):
            out.append("raw " + c + " counts: " + str(g["raw_" + c].replace("", "(blank)").value_counts(dropna=False).to_dict()))
    for _, e in g.iloc[sorted({0, len(g) // 2, len(g) - 1})].iterrows():
        out.append("\n**aeid " + e["aeid"] + "**")
        for c in want:
            if c not in ("organism", "species"):
                v = str(e.get("raw_" + c, "")).replace("\n", " ").strip()
                out.append("- " + c + ": " + (v[:700] if v and v != "nan" else "(empty)"))
open(OUT, "w").write("\n".join(out))
print("Wrote", OUT)
