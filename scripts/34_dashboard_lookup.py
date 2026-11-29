"""Automated lookup check (the result involves no manual judgment): for each chemical in the 50-chemical identity sample and the 30-chemical
spot check, fetch the EPA CompTox record by DTXSID and compare its preferred name and CAS with our table.
Needs a free EPA CTX API key in the environment variable CTX_API_KEY. Usage: CTX_API_KEY=... python3 scripts/34_dashboard_lookup.py
Output: results/step34_dashboard_lookup.csv. Rows with status 'review' need a human look; the rest are decided by rule."""
import os, re, sys, time, requests, pandas as pd
KEY = os.environ.get('CTX_API_KEY'); URL = 'https://api-ccte.epa.gov/chemical/detail/search/by-dtxsid/{}'
if not KEY: sys.exit('Set CTX_API_KEY first')
norm = lambda x: re.sub(r'[^a-z0-9]', '', str(x).lower())
def fetch(d):
    for k in range(4):
        r = requests.get(URL.format(d), headers={'x-api-key': KEY, 'accept': 'application/json'}, timeout=30)
        if r.status_code == 200: return r.json()
        if r.status_code in (429, 500, 502, 503): time.sleep(2 * (k + 1)); continue
        return None
    return None
a = pd.read_csv('results/tier1_audit_sample_50.csv', dtype=str).assign(sample='identity_50')
a = a.rename(columns={'cas_all': 'cas'})[['sample','dtxsid','canonical_name','dsstox_preferred_name','cas']]
s = pd.read_csv('results/tier1_spotcheck.csv', dtype=str).assign(sample='spotcheck_30', dsstox_preferred_name='')
s = s.rename(columns={'cas_number': 'cas'})[['sample','dtxsid','canonical_name','dsstox_preferred_name','cas']]
d = pd.concat([a, s]).drop_duplicates(['sample','dtxsid']).reset_index(drop=True)
cache = {}; rows = []
for _, r in d.iterrows():
    if r.dtxsid not in cache: cache[r.dtxsid] = fetch(r.dtxsid); time.sleep(0.3)
    j = cache[r.dtxsid]
    if not j: rows.append({**r, 'api_name': '', 'api_cas': '', 'name_match': '', 'cas_match': '', 'status': 'lookup failed'}); continue
    name, cas = j.get('preferredName', ''), j.get('casrn', '')
    ours = {norm(r.canonical_name), norm(r.dsstox_preferred_name)}
    nm = norm(name) in ours
    cm = cas in [c.strip() for c in re.split(r'[;|,]', str(r.cas))]
    status = 'match' if (nm and cm) else ('cas matches, name differs: review' if cm else 'CAS differs: review')
    if status == 'match' or not cm or not nm: pass
    rows.append({**r, 'api_name': name, 'api_cas': cas, 'name_match': nm, 'cas_match': cm, 'status': status})
o = pd.DataFrame(rows); o.to_csv('results/step34_dashboard_lookup.csv', index=False)
print(o.groupby('sample').status.value_counts().to_string())
print('CAS matches:', int(o.cas_match.astype(str).eq('True').sum()), 'of', len(o))
