#!/usr/bin/env python3
"""Step 23 (Amendment O): independent literature-attention measures from PubMed / NCBI Gene.
Reads data/processed/obs_table_v1.csv and chemicals_tiered_all_clean.csv; writes
  data/processed/pubmed_chem_counts_v1.csv   chemical name query, count, retrieved
  data/processed/pubmed_gene_counts_v1.csv   gene2pubmed count per NCBI Gene ID
  data/processed/pubmed_attention_v1.csv     per chemical-gene pair: chem_n, gene_n, pair_n
  data/processed/pubmed_fetch_meta_v1.json   run date and settings
Resumable: caches in the cache directory given as argv[1] (default: ./pubmed_cache, not committed).
Usage: python3 scripts/23_pubmed_attention_fetch.py <cache_dir>
"""
import sys, os, json, time, pathlib, datetime
import pandas as pd, requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "pubmed_cache"); CACHE.mkdir(parents=True, exist_ok=True)
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
TOOL = {"tool": "signal_vs_record_study", "email": ""}
SLEEP = 0.40   # about 2.5 requests per second (NCBI limit without an API key is 3)
_last = [0.0]

def get(endpoint, params, tries=6):
    for k in range(tries):
        wait = SLEEP - (time.time() - _last[0])
        if wait > 0: time.sleep(wait)
        _last[0] = time.time()
        try:
            r = requests.get(BASE + endpoint, params={**params, **TOOL}, timeout=90)
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        time.sleep(2 ** k)
    raise RuntimeError(f"failed: {endpoint} {params}")

def esearch_ids(term, retmax=10000, retstart=0):
    j = get("esearch.fcgi", {"db": "pubmed", "term": term, "retmode": "json", "retmax": retmax, "retstart": retstart})
    e = j["esearchresult"]
    return int(e["count"]), [int(x) for x in e.get("idlist", [])], e

def chem_set(name):
    """Return (query, count, set of PMIDs, n_requests_note). Year-chunks when the count exceeds 9,500."""
    q = f'"{name.replace(chr(34), " ")}"[tiab]'
    count, ids, _ = esearch_ids(q)
    if count <= 9500:
        return q, count, set(ids), 1
    got = set(); chunks = 0
    spans = [("1800", "1949")] + [(str(y), str(y)) for y in range(1950, datetime.date.today().year + 1)]
    for a, b in spans:
        t = f'{q} AND ("{a}"[dp] : "{b}"[dp])' if a != b else f'{q} AND "{a}"[dp]'
        c, i, _ = esearch_ids(t); chunks += 1
        if c > 9500:   # split a heavy year by month
            for m in range(1, 13):
                tm = f'{q} AND "{a}/{m:02d}"[dp]'
                cm, im, _ = esearch_ids(tm); chunks += 1
                got.update(im)
        else:
            got.update(i)
    return q, count, got, chunks

def gene_set(gid):
    j = get("elink.fcgi", {"dbfrom": "gene", "db": "pubmed", "linkname": "gene_pubmed", "id": gid, "retmode": "json"})
    ls = j.get("linksets", [{}])[0].get("linksetdbs", [])
    return {int(x) for db in ls for x in db.get("links", [])}

def main():
    obs = pd.read_csv(ROOT / "data/processed/obs_table_v1.csv", dtype={"gid": str})
    d = obs[(obs.scope == "primary_related") & (obs.N_strict > 0)]
    chems = pd.read_csv(ROOT / "data/processed/chemicals_tiered_all_clean.csv", dtype=str)[["dtxsid", "canonical_name"]].drop_duplicates("dtxsid")
    cm = chems[chems.dtxsid.isin(d.dtxsid.unique())].reset_index(drop=True)
    genes = sorted(d.gid.unique())
    print(f"chemicals {len(cm)}, genes {len(genes)}, pairs {d[['dtxsid','gid']].drop_duplicates().shape[0]}", flush=True)
    info = get("einfo.fcgi", {"db": "pubmed", "retmode": "json"})["einforesult"]["dbinfo"]
    if isinstance(info, list): info = info[0]
    # genes
    gsets = {}
    for i, gid in enumerate(genes):
        f = CACHE / f"gene_{gid}.json"
        if f.exists(): gsets[gid] = set(json.loads(f.read_text()))
        else:
            s = gene_set(gid); f.write_text(json.dumps(sorted(s))); gsets[gid] = s
        if i % 20 == 0: print(f"gene {i}/{len(genes)}", flush=True)
    pd.DataFrame({"gid": genes, "gene_n": [len(gsets[g]) for g in genes]}).to_csv(ROOT / "data/processed/pubmed_gene_counts_v1.csv", index=False)
    # chemicals
    rows = []; csets = {}
    for i, r in cm.iterrows():
        f = CACHE / f"chem_{r.dtxsid}.json"
        if f.exists():
            o = json.loads(f.read_text())
        else:
            q, c, s, ch = chem_set(r.canonical_name)
            o = {"query": q, "count": c, "ids": sorted(s), "requests": ch}; f.write_text(json.dumps(o))
        csets[r.dtxsid] = set(o["ids"])
        rows.append({"dtxsid": r.dtxsid, "canonical_name": r.canonical_name, "query": o["query"], "chem_n": o["count"],
                     "retrieved_n": len(o["ids"]), "requests": o["requests"]})
        if i % 20 == 0: print(f"chem {i}/{len(cm)} {r.canonical_name!r} n={o['count']}", flush=True)
    ch = pd.DataFrame(rows); ch.to_csv(ROOT / "data/processed/pubmed_chem_counts_v1.csv", index=False)
    # pairs
    pairs = d[["dtxsid", "gid"]].drop_duplicates()
    pairs["chem_n"] = pairs.dtxsid.map(ch.set_index("dtxsid").chem_n)
    pairs["gene_n"] = pairs.gid.map({g: len(s) for g, s in gsets.items()})
    pairs["pair_n"] = [len(csets[a] & gsets[b]) for a, b in zip(pairs.dtxsid, pairs.gid)]
    pairs.to_csv(ROOT / "data/processed/pubmed_attention_v1.csv", index=False)
    meta = {"run_date_utc": datetime.datetime.utcnow().isoformat(timespec="seconds"), "pubmed_lastupdate": info.get("lastupdate"),
            "pubmed_count": info.get("count"), "chemicals": len(cm), "genes": len(genes), "pairs": len(pairs),
            "chem_name_field": "[tiab]", "chunk_threshold": 9500, "sleep_s": SLEEP}
    (ROOT / "data/processed/pubmed_fetch_meta_v1.json").write_text(json.dumps(meta, indent=1))
    print("done", meta, flush=True)

if __name__ == "__main__":
    main()
