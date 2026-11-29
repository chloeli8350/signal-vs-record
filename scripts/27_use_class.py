#!/usr/bin/env python3
"""Step 27 helper (Amendment Q): chemical-level coarse use class `use3`, using the step 21D keyword rules.
Reads results/fda_dsstox_join.csv and data/processed/obs_table_v1.csv; writes results/step27_use_class.csv.
use3: flavoring (any FLAVOR keyword) / other_known (a technical effect, no flavoring) / unknown (no technical-effect text)."""
import re, pandas as pd
fda = pd.read_csv('results/fda_dsstox_join.csv', dtype=str, encoding='cp1252')
fda = fda[fda['dtxsid_clean'].notna()].copy()
fda['te'] = fda['Used for (Technical Effect)'].fillna('').str.upper().str.replace(r'<BR\s*/?>', ';', regex=True)
tx = fda.groupby('dtxsid_clean')['te'].apply(lambda s: ';'.join(s))
o = pd.read_csv('data/processed/obs_table_v1.csv', dtype={'gid': str})
chems = sorted(o[(o.scope == 'primary_related') & (o.N_strict > 0)].dtxsid.unique())
def use3(d):
    s = tx.get(d, '')
    if not s.strip(';').strip(): return 'unknown'
    return 'flavoring' if re.search('FLAVOR', s) else 'other_known'
out = pd.DataFrame({'dtxsid': chems}); out['use3'] = out.dtxsid.map(use3)
out.to_csv('results/step27_use_class.csv', index=False); print(out.use3.value_counts().to_dict())
