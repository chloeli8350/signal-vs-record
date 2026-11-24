"""
Part 4, Steps 4.2-4.3 - load CTD chemical-gene interactions, keep human rows, standardize, explode actions.

Usage (project root, .venv active):
    python scripts/08_load_ctd.py

Input : data/raw/ctd/CTD_chem_gene_ixns.tsv.gz
Output: data/processed/ctd_human_ixns_v1.parquet     one row per interaction x action; ixn_id = row number in the CTD file
        data/processed/ctd_pubmed_counts_v1.parquet  unique PubMed IDs per chemical-gene-type (descriptive only, Sec. 5.3)
        docs/ctd_action_vocabulary.csv               every ctd_type x ctd_action found, with row counts
        results/ctd_dropped.csv                      human rows dropped, with the reason
        results/funnel_ctd.csv                       counts at each stage
No ToxCast-versus-CTD comparison happens in this script.

Note: the file is read by skipping the leading '#' lines, NOT with comment='#', because pandas would cut
any row at a '#' inside a chemical name.
"""
import csv
import gzip

import numpy as np
import pandas as pd

SRC = "data/raw/ctd/CTD_chem_gene_ixns.tsv.gz"
COLS = ["ChemicalName", "ChemicalID", "CasRN", "GeneSymbol", "GeneID", "GeneForms",
        "Organism", "OrganismID", "Interaction", "InteractionActions", "PubMedIDs"]


def read_header(path):
    """Count leading comment lines and find the '# Fields' line."""
    n, fields = 0, None
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            if not line.startswith("#"):
                break
            n += 1
            parts = line.lstrip("#").strip().split("\t")
            if "ChemicalName" in parts and "GeneID" in parts:
                fields = parts
    return n, fields


def save_table(df, stem):
    try:
        df.to_parquet(stem + ".parquet", index=False)
        return stem + ".parquet"
    except ImportError:
        df.to_csv(stem + ".csv.gz", index=False)
        return stem + ".csv.gz"


def main():
    n_comment, fields = read_header(SRC)
    print("leading comment lines:", n_comment)
    print("header fields in file:", fields)
    if fields != COLS:
        raise SystemExit("STOP: the column order in the file header differs from COLS. "
                         "Fix COLS in this script to match, then rerun.")

    raw = pd.read_csv(SRC, sep="\t", skiprows=n_comment, names=COLS, dtype=str,
                      keep_default_na=False, quoting=csv.QUOTE_NONE)
    assert not (raw["ChemicalName"] == "ChemicalName").any(), "a header row was read as data"
    raw["ixn_id"] = np.arange(1, len(raw) + 1)
    print("rows read:", len(raw))
    print(raw["Organism"].value_counts().head(5).to_string())

    n_total = len(raw)
    human = raw[raw["OrganismID"].str.strip() == "9606"].copy()
    n_nonhuman = n_total - len(human)

    # drop rows with missing / non-numeric IDs (first applicable reason)
    human["ChemicalID"] = human["ChemicalID"].str.strip()
    human["GeneID"] = human["GeneID"].str.strip()
    bad_chem = human["ChemicalID"] == ""
    bad_gene = human["GeneID"] == ""
    nonnum = ~bad_gene & ~human["GeneID"].str.fullmatch(r"[0-9]+")
    human["drop_reason"] = np.select([bad_chem, bad_gene, nonnum],
                                     ["missing_chemical_id", "missing_gene_id", "nonnumeric_gene_id"], default="")
    dropped = human[human["drop_reason"] != ""]
    dropped.to_csv("results/ctd_dropped.csv", index=False)
    k = human[human["drop_reason"] == ""].drop(columns="drop_reason").copy()
    k["GeneID"] = k["GeneID"].astype(int).astype(str)

    # explode actions: "increases^expression|decreases^activity" -> one row per action
    k["_act"] = k["InteractionActions"].str.strip().str.split("|")
    e = k.explode("_act")
    parts = e["_act"].fillna("").str.split("^", n=1, expand=True)
    e["ctd_action"] = parts[0]
    e["ctd_type"] = parts[1].fillna("") if 1 in parts.columns else ""
    e = e.drop(columns="_act")
    n_no_type = int((e["ctd_type"] == "").sum())

    keep = ["ixn_id", "ChemicalName", "ChemicalID", "CasRN", "GeneSymbol", "GeneID", "GeneForms",
            "Organism", "OrganismID", "Interaction", "ctd_action", "ctd_type", "PubMedIDs"]
    e = e[keep].reset_index(drop=True)

    # vocabulary (use only values that actually appear; read CTD's own definitions for each)
    vocab = (e.groupby(["ctd_type", "ctd_action"]).size().rename("n_rows").reset_index()
             .sort_values(["ctd_type", "ctd_action"]))
    vocab.to_csv("docs/ctd_action_vocabulary.csv", index=False)

    # unique PubMed IDs per chemical-gene-type: descriptive only, never creates extra observations
    pm = e[["ChemicalID", "GeneID", "ctd_type"]].assign(pmid=e["PubMedIDs"].str.split("|")).explode("pmid")
    pm = pm[pm["pmid"].fillna("") != ""]
    counts = (pm.groupby(["ChemicalID", "GeneID", "ctd_type"])["pmid"].nunique()
              .rename("n_pubmed_ids").reset_index())

    out1 = save_table(e, "data/processed/ctd_human_ixns_v1")
    out2 = save_table(counts, "data/processed/ctd_pubmed_counts_v1")

    chem_nonempty_cas = e.loc[e["CasRN"].str.strip() != "", "ChemicalID"].nunique()
    funnel = [
        ("ctd_file_rows", n_total, "all organisms"),
        ("removed_non_human", n_nonhuman, "OrganismID != 9606"),
        ("human_rows", len(human), ""),
        ("dropped_missing_or_bad_id", len(dropped), "see results/ctd_dropped.csv"),
        ("human_rows_kept", len(k), "unique interactions"),
        ("rows_after_action_explode", len(e), "one row per interaction x action"),
        ("rows_with_action_but_no_type", n_no_type, "cannot be matched to a relationship category"),
        ("unique_chemicals_human", e["ChemicalID"].nunique(), "CTD ChemicalID"),
        ("unique_chemicals_with_cas", chem_nonempty_cas, "CasRN present (needed for the CAS link)"),
        ("unique_genes_human", e["GeneID"].nunique(), ""),
        ("unique_chemical_gene_pairs", len(e[["ChemicalID", "GeneID"]].drop_duplicates()), ""),
    ]
    pd.DataFrame(funnel, columns=["stage", "n", "note"]).to_csv("results/funnel_ctd.csv", index=False)

    print("\n--- funnel ---")
    for s, n, note in funnel:
        print(f"{s:34s} {n:>10,}  {note}")
    print("\n--- ctd_type (rows) ---")
    print(e["ctd_type"].value_counts().to_string())
    print("\n--- ctd_action (rows) ---")
    print(e["ctd_action"].value_counts().to_string())
    print("\nsaved:", out1, out2, "docs/ctd_action_vocabulary.csv results/funnel_ctd.csv results/ctd_dropped.csv")


if __name__ == "__main__":
    main()
