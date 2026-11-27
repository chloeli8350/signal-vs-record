#!/usr/bin/env python3
"""Step 28 (post hoc validation): direct PubMed title/abstract co-mention counts for ToxCast-active observations
with no same-relationship CTD record. Plan in docs/decision_log.md (2026-11-27 validation check).
Needs network access to eutils.ncbi.nlm.nih.gov. Writes results/step28_text_comention.csv."""
import time, requests, pandas as pd
o = pd.read_csv('data/processed/obs_table_v1.csv', dtype={'gid': str})
d = o[(o.scope == 'primary_related') & (o.N_strict > 0) & (o.A_strict > 0) & (o.y == 0)]
pairs = d[['dtxsid', 'gid']].drop_duplicates()
cn = pd.read_csv('data/processed/chemicals_tiered_all_clean.csv', dtype=str)[['dtxsid', 'canonical_name']].drop_duplicates('dtxsid').set_index('dtxsid').canonical_name
ae = pd.read_csv('data/processed/assay_eligibility_v1.csv', dtype=str).dropna(subset=['ncbi_gene_id']).drop_duplicates('ncbi_gene_id').set_index('ncbi_gene_id').intended_target_name
att = pd.read_csv('data/processed/pubmed_attention_v1.csv', dtype={'gid': str}).set_index(['dtxsid', 'gid']).pair_n
rows = []
for dt, g in zip(pairs.dtxsid, pairs.gid):
    name, sym = cn.get(dt, ''), ae.get(g, '')
    term = f'"{name}"[tiab] AND "{sym}"[tiab]'
    c = None
    for k in range(5):
        try:
            r = requests.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi", params={"db": "pubmed", "term": term, "retmode": "json", "retmax": 0}, timeout=60)
            if r.status_code == 200: c = int(r.json()["esearchresult"]["count"]); break
        except Exception: pass
        time.sleep(2 ** k)
    time.sleep(0.4)
    rows.append({'dtxsid': dt, 'gid': g, 'chemical': name, 'gene_symbol': sym, 'text_comention_n': c, 'gene2pubmed_pair_n': int(att.get((dt, g), -1))})
out = pd.DataFrame(rows); out.to_csv('results/step28_text_comention.csv', index=False)
print(len(out), 'pairs;', 'text count 0:', int((out.text_comention_n == 0).sum()), '; gene2pubmed pair_n 0:', int((out.gene2pubmed_pair_n == 0).sum()), '; failed:', int(out.text_comention_n.isna().sum()))
