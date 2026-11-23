"""Tier 1 cleanup (Part 1, 2026-11-22): move complex materials (UVCBs) Tier 1 -> Tier 3 and split FDA status suffixes into fda_status_flag.
Usage (project root): python scripts/python/clean.py <input_tiered_csv> <output_dir>
Outputs: chemicals_tiered_all_clean.csv, tier1_cleanup_log.csv (uses detect.py in the same folder)."""
import sys, re, pandas as pd
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from detect import material_hits, FLAG
src, outdir = sys.argv[1], sys.argv[2]
df = pd.read_csv(src, dtype=str, keep_default_na=False)
cols = list(df.columns)
# Undefined materials the keyword rules can't catch (reviewed by hand)
MANUAL = {'121854-29-3':'olestra (sucrose polyester mixture)','12597-70-5':'bronze powder (alloy)','12713-03-0':'umber (mineral pigment)',
 '1405-86-3':'licorice (botanical)','54724-00-4':'curdlan (polysaccharide)','60837-57-2':'anoxomer (polymer)','66071-94-1':'corn steep liquor',
 '66071-96-3':'corn gluten','67892-25-5':'Candida lipolytica (organism)','8013-17-0':'invert sugar (mixture)','8030-30-6':'petroleum naphtha (mixture)',
 '8031-68-3':'soy sauce','9000-21-9':'furcelleran (polysaccharide)','9000-42-4':'copals (resin)','9000-57-1':'sandarac (resin)',
 '9001-19-8':'diastase (enzyme)','9007-34-5':'collagen (protein)','9009-99-8':'silk powder (protein)','9036-66-2':'arabinogalactan (polysaccharide)',
 '92129-90-3':'whey','92129-93-6':'whey, delactosed','8002-80-0':'wheat gluten (protein)'}
df['tier_original'] = df['tier']
df['fda_status_flag'] = df['canonical_name'].str.extract(FLAG, flags=re.I)[0].fillna('').str.upper().str.replace(' ', '_')
df['canonical_name'] = df['canonical_name'].str.replace(FLAG, '', regex=True, flags=re.I).str.strip()
df['cleanup_note'] = ''
t1 = df['tier'] == 'Tier 1'
hits = df['canonical_name'].map(material_hits)
mat = t1 & ((hits.str.len() > 0) | df['cas_number'].isin(MANUAL))
df.loc[mat, 'cleanup_note'] = [('moved to Tier 3: complex material (' + (', '.join(h) if h else 'manual: ' + MANUAL[c]) + ')')
                               for h, c in zip(hits[mat], df.loc[mat, 'cas_number'])]
df.loc[mat, ['tier', 'tier_reason', 'identity_status']] = ['Tier 3', 'material_flag', 'COMPLEX_MATERIAL']
fl = df['fda_status_flag'] != ''
df.loc[fl, 'cleanup_note'] = (df.loc[fl, 'cleanup_note'] + '; ').str.lstrip('; ') + 'FDA status suffix moved from name to fda_status_flag'
df = df[cols[:4] + ['fda_status_flag'] + cols[4:] + ['tier_original', 'cleanup_note']]
df.to_csv(f'{outdir}/chemicals_tiered_all_clean.csv', index=False)
df[df.cleanup_note != ''].to_csv(f'{outdir}/tier1_cleanup_log.csv', index=False)
print(df.tier.value_counts().sort_index().to_dict())
print('moved', mat.sum(), 'flags', fl.sum(), df[fl].groupby('tier').size().to_dict(), df.fda_status_flag.value_counts().to_dict())
