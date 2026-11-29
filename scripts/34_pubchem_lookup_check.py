"""Automated identity lookup check (the result involves no manual judgment): for each chemical, search PubChem (via NCBI E-utilities) by its CAS number,
and test whether (a) PubChem has a record that lists that CAS and (b) the FDA name or the DSSTox preferred name equals
(after removing case and punctuation) one of that record's names. Rule 2 (added after the first run, post hoc): confirmed also if PubChem's record lists our DTXSID. Anything else is flagged for a human.
This is a PubChem lookup, NOT the EPA CompTox Dashboard. Output: results/step34_pubchem_lookup.csv"""
import pandas as pd, requests, re, time, ast
B='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
norm=lambda x: re.sub(r'[^a-z0-9]','',str(x).lower())
def get(u,**p):
    for i in range(4):
        try:
            r=requests.get(B+u,params=p,timeout=30); r.raise_for_status(); return r.json()
        except Exception: time.sleep(1.5*(i+1))
    return None
a=pd.read_csv('results/tier1_audit_sample_50.csv',dtype=str).assign(set='audit50')
s=pd.read_csv('results/tier1_spotcheck.csv',dtype=str).rename(columns={'cas_number':'cas_all'}).assign(set='spot30',dsstox_preferred_name='')
d=pd.concat([a[['set','dtxsid','cas_all','canonical_name','dsstox_preferred_name']],s[['set','dtxsid','cas_all','canonical_name','dsstox_preferred_name']]],ignore_index=True)
rows=[]
for _,r in d.iterrows():
    cas=re.split(r'[;|,\s]+',str(r.cas_all).strip())[0]
    ids=(get('esearch.fcgi',db='pccompound',term=f'{cas}[Synonym]',retmode='json',retmax=5) or {}).get('esearchresult',{}).get('idlist',[]); time.sleep(0.4)
    names=set(); cas_listed=False; title=''; raw=set()
    if ids:
        sm=(get('esummary.fcgi',db='pccompound',id=','.join(ids),retmode='json') or {}).get('result',{}); time.sleep(0.4)
        for k in ids:
            e=sm.get(k,{}); syn=e.get('synonymlist',[]) or []
            if isinstance(syn,str): syn=ast.literal_eval(syn)
            if cas in syn: cas_listed=True; title=title or (syn[0] if syn else '')
            raw|=set(syn)
            names|={norm(x) for x in syn}|{norm(e.get('iupacname',''))}
    nf=norm(r.canonical_name) in names; nd=bool(r.dsstox_preferred_name) and norm(r.dsstox_preferred_name) in names
    dt=r.dtxsid in raw
    status='confirmed' if (cas_listed and (nf or nd or dt)) else ('cas_found_name_not_matched' if cas_listed else 'cas_not_found')
    rows.append({**r.to_dict(),'cas_used':cas,'n_pubchem_records':len(ids),'cas_listed_in_pubchem':cas_listed,'pubchem_first_name':title,'fda_name_in_pubchem':nf,'dsstox_name_in_pubchem':nd,'dtxsid_in_pubchem':dt,'status':status})
o=pd.DataFrame(rows); o.to_csv('results/step34_pubchem_lookup.csv',index=False)
print(o.groupby(['set','status']).size())
