"""
Step 2.4 - Build the assay annotation table (one row per endpoint x human gene).

Usage (from project root, .venv active):
    python scripts/04_assay_annotation.py \
        --ann data/raw/toxcast/assay_annotations_invitrodb_v4_3_AUG2025.xlsx \
        --map data/raw/toxcast/assay_target_mappings_invitrodb_v4_3_AUG2025.xlsx \
        --tier1 data/interim/toxcast_tier1_raw.parquet

Outputs
    data/processed/assay_annotation.csv     one row per endpoint x HUMAN gene (input to Step 2.5)
    data/processed/assay_endpoints_all.csv  one row per endpoint, every endpoint, with mapping_status
    results/assay_unmapped.csv              endpoints/rows with no usable gene ID (nothing silently dropped)
    results/assay_excluded_nonhuman.csv     gene rows with non-human target species (reason non_human_target)

Rules (Sec. 4.1):
  - Gene ID = target_id where target_type == "entrez_gene_id"; stored as integer text.
  - Blank / NA / non-numeric gene IDs go to the unmapped list.
  - multi_gene = True when an endpoint maps to more than one distinct gene (any species).
  - Human = target-gene ncbi_taxon_id 9606 (MAP file), NOT the test-system species (ANN file).
  - No ortholog guessing.
"""
import argparse
import os
import pandas as pd

HUMAN = "9606"
NA_TEXT = ["", "NA", "N/A", "NaN", "nan", "NULL", "None"]


def as_int_text(s):
    """Return integer-as-text, or None if blank/non-numeric/non-integer."""
    num = pd.to_numeric(s, errors="coerce")
    ok = num.notna() & (num == num.round())
    out = pd.Series([None] * len(s), index=s.index, dtype=object)
    out[ok] = num[ok].astype("int64").astype(str)
    return out


def main(a):
    ann = pd.read_excel(a.ann, sheet_name="annotations_combined", dtype=str, na_values=NA_TEXT)
    mp = pd.read_excel(a.map, sheet_name=0, dtype=str, na_values=NA_TEXT)

    # ---- endpoints (ANN) ----
    ann["aeid"] = as_int_text(ann["aeid"])
    n_no_aeid = ann["aeid"].isna().sum()
    ann = ann[ann["aeid"].notna()]
    dup = ann["aeid"].duplicated(keep=False)
    if dup.any():
        print(f"WARNING: {dup.sum()} annotation rows share an aeid; keeping the first of each")
        ann = ann.drop_duplicates("aeid")
    ep = pd.DataFrame({
        "aeid": ann["aeid"],
        "assay_endpoint_name": ann["assay_component_endpoint_name"],
        "assay_source": ann["assay_source_name"],
        "design_type": ann["assay_design_type"],
        "design_type_sub": ann["assay_design_type_sub"],
        "assay_format_type": ann["assay_format_type"],
        "detection_technology_type": ann["detection_technology_type"],
        "intended_target_type": ann["intended_target_type"],
        "target_family": ann["intended_target_family"],
        "target_family_sub": ann["intended_target_family_sub"],
        "biological_process_target": ann["biological_process_target"],
        "signal_direction": ann["signal_direction"],
        "cell_viability_assay": ann["cell_viability_assay"],
        "burst_assay": ann["burst_assay"],
        "test_system_organism": ann["organism"],
        "measurement_description": ann["assay_component_endpoint_desc"],
    })

    # ---- gene mappings (MAP) ----
    mp["aeid"] = as_int_text(mp["aeid"])
    genes = mp[mp["target_type"].str.strip().str.lower() == "entrez_gene_id"].copy()
    genes["ncbi_gene_id"] = as_int_text(genes["target_id"])
    genes["target_species"] = as_int_text(genes["ncbi_taxon_id"])

    bad = genes[genes["ncbi_gene_id"].isna() | genes["aeid"].isna()].copy()
    bad["reason"] = "invalid_or_blank_gene_id"
    genes = genes[genes["ncbi_gene_id"].notna() & genes["aeid"].notna()]
    genes = genes.drop_duplicates(["aeid", "ncbi_gene_id"])

    n_genes = genes.groupby("aeid")["ncbi_gene_id"].nunique().rename("n_genes_any_species")
    genes = genes.merge(n_genes, on="aeid")
    genes["multi_gene"] = genes["n_genes_any_species"] > 1

    nospecies = genes[genes["target_species"].isna()].copy()
    nospecies["reason"] = "missing_target_species"
    human = genes[genes["target_species"] == HUMAN]
    nonhuman = genes[genes["target_species"].notna() & (genes["target_species"] != HUMAN)].copy()
    nonhuman["reason"] = "non_human_target"

    # ---- Tier 1 testing counts (optional) ----
    if a.tier1 and os.path.exists(a.tier1):
        t1 = pd.read_parquet(a.tier1, columns=["aeid", "dsstox_substance_id"])
        t1["aeid"] = as_int_text(t1["aeid"])
        ep = ep.merge(t1.groupby("aeid")["dsstox_substance_id"].nunique().rename("n_tier1_chems_tested"),
                      on="aeid", how="left")
        ep["n_tier1_chems_tested"] = ep["n_tier1_chems_tested"].fillna(0).astype(int)

    # ---- assemble ----
    ann_tbl = ep.merge(
        human[["aeid", "ncbi_gene_id", "official_symbol", "official_full_name", "target_species",
               "multi_gene", "n_genes_any_species"]],
        on="aeid", how="inner")
    ann_tbl = ann_tbl.rename(columns={"official_symbol": "intended_target_name",
                                      "official_full_name": "intended_target_full_name"})

    status = pd.Series("no_entrez_gene_mapping", index=ep["aeid"].values)
    status[status.index.isin(bad["aeid"].dropna())] = "invalid_or_blank_gene_id"
    status[status.index.isin(nospecies["aeid"])] = "missing_target_species"
    status[status.index.isin(nonhuman["aeid"])] = "non_human_only"
    status[status.index.isin(human["aeid"])] = "human_gene"
    ep["mapping_status"] = ep["aeid"].map(status)
    ep["multi_gene"] = ep["aeid"].map(n_genes.gt(1)).fillna(False)
    mixed = set(human["aeid"]) & set(nonhuman["aeid"])
    ep["has_nonhuman_genes_too"] = ep["aeid"].isin(mixed)

    unmapped = pd.concat([
        ep.loc[ep["mapping_status"] == "no_entrez_gene_mapping", ["aeid", "assay_endpoint_name"]].assign(
            reason="no_entrez_gene_mapping", target_id=None),
        bad[["aeid", "target_id", "reason"]],
        nospecies[["aeid", "ncbi_gene_id", "reason"]].rename(columns={"ncbi_gene_id": "target_id"}),
    ], ignore_index=True)

    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("results", exist_ok=True)
    ann_tbl.to_csv("data/processed/assay_annotation.csv", index=False)
    ep.to_csv("data/processed/assay_endpoints_all.csv", index=False)
    unmapped.to_csv("results/assay_unmapped.csv", index=False)
    nonhuman[["aeid", "ncbi_gene_id", "official_symbol", "target_species", "reason"]].to_csv(
        "results/assay_excluded_nonhuman.csv", index=False)

    print(f"annotation endpoints: {len(ep)}  (rows without aeid dropped: {n_no_aeid})")
    print("endpoint mapping_status:")
    print(ep["mapping_status"].value_counts().to_string())
    print(f"\nassay_annotation.csv: {len(ann_tbl)} rows | {ann_tbl['aeid'].nunique()} endpoints | "
          f"{ann_tbl['ncbi_gene_id'].nunique()} human genes | multi-gene endpoints: "
          f"{ann_tbl.loc[ann_tbl['multi_gene'], 'aeid'].nunique()}")
    orphan = sorted(set(genes["aeid"]) - set(ep["aeid"]))
    pd.Series(orphan, name="aeid").to_csv("results/assay_map_aeids_not_in_annotations.csv", index=False)
    print(f"gene-mapped aeids missing from annotations (listed, not used): {len(orphan)}")
    print(f"endpoints with both human and non-human genes: {len(mixed)}")
    print(f"non-human gene rows excluded: {len(nonhuman)} | unmapped rows listed: {len(unmapped)}")
    if "n_tier1_chems_tested" in ep:
        hg = ep[ep["mapping_status"] == "human_gene"]
        print(f"human-gene endpoints tested on >=1 Tier 1 chemical: {(hg['n_tier1_chems_tested'] > 0).sum()}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--ann", required=True)
    p.add_argument("--map", required=True)
    p.add_argument("--tier1", default="data/interim/toxcast_tier1_raw.parquet")
    main(p.parse_args())
