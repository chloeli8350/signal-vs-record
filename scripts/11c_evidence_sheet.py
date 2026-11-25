#!/usr/bin/env python3
"""Documentation-only evidence sheet for labeling the 19 assay classes. Contains NO activity or CTD data."""
import pandas as pd

STATES = "data/processed/toxcast_endpoint_states_v1.csv"
INV = "results/compat_assay_class_inventory.csv"
ANN = "data/processed/assay_annotation.csv"
OUT = "results/compat_evidence_sheet.md"
KEYS = ["assay_source", "design_type", "measurement_type", "mode", "signal_direction"]
WANT = ["measurement_description", "design_type_sub", "assay_format_type", "detection_technology_type",
        "intended_target_type", "target_family", "target_family_sub", "biological_process_target",
        "test_system_organism", "target_species", "ncbi_gene_id", "intended_target_name",
        "intended_target_full_name", "multi_gene"]

inv = pd.read_csv(INV, dtype=str, keep_default_na=False)
inv["class_id"] = [f"C{i:02d}" for i in range(1, len(inv) + 1)]
st = pd.read_csv(STATES, dtype=str, keep_default_na=False,
                 usecols=["aeid", "aenm", "category", "intended_target_name"] + KEYS)
st = st.rename(columns={"intended_target_name": "states_target"})
st = st[st.category == "A"].drop_duplicates("aeid")
ann = pd.read_csv(ANN, dtype=str, keep_default_na=False)
low = {c.lower(): c for c in ann.columns}
if "aeid" not in low:
    raise SystemExit(f"No aeid column in {ANN}. Columns are: {ann.columns.tolist()}")
ann = ann.rename(columns={low["aeid"]: "aeid"}).drop_duplicates("aeid")
found = [low[w] for w in WANT if w in low]
missing = [w for w in WANT if w not in low]
print("Annotation fields found:", found)
print("Not in file (skipped):", missing)

m = st.merge(inv[KEYS + ["class_id", "n_endpoints", "n_genes"]], on=KEYS, how="inner")
m = m.merge(ann[["aeid"] + found], on="aeid", how="left", suffixes=("", "_ann"))
out = ["# Evidence sheet for assay-class labeling (documentation fields only; no results)\n"]
for cid, g in m.groupby("class_id", sort=True):
    g = g.sort_values("aeid", key=lambda s: s.astype(int))
    pick = g.iloc[sorted({0, len(g) // 2, len(g) - 1})]
    r0 = g.iloc[0]
    head = " | ".join([r0["assay_source"], r0["design_type"], r0["measurement_type"], r0["mode"], r0["signal_direction"]])
    out.append("\n## " + cid + ": " + head)
    out.append(r0["n_endpoints"] + " endpoints, " + r0["n_genes"] + " genes. Showing " + str(len(pick)) + " example endpoints.\n")
    for _, e in pick.iterrows():
        tgt = e["states_target"] or "blank"
        out.append("**aeid " + e["aeid"] + ": " + e["aenm"] + "** (intended target in states file: " + tgt + ")")
        for f in found:
            v = str(e.get(f, "")).strip().replace("\n", " ")
            out.append(f"- {f}: {v[:600] if v else '(empty)'}")
        out.append("")
open(OUT, "w").write("\n".join(out))
print(f"Wrote {OUT}: {m.class_id.nunique()} classes, {len(m)} endpoints")
