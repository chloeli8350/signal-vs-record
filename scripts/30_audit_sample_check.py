"""Objective checks on results/tier1_audit_sample_50.csv (drawn from the PRE-cleanup Tier 1 list).
Adds: tier after the 2026-11-22 cleanup, membership in the final analysis population,
and a normalized exact name match between FDA name and DSSTox preferred name.
Writes results/step30_audit_sample_check.csv. No human judgment is recorded here."""
import pandas as pd, re
s = pd.read_csv('results/tier1_audit_sample_50.csv', dtype=str)
t = pd.read_csv('data/processed/chemicals_tiered_all_clean.csv', dtype=str)[['dtxsid','tier','tier_reason','cleanup_note']]
o = pd.read_csv('data/processed/obs_table_v1.csv', dtype=str, usecols=['dtxsid'])
pop = set(o.dtxsid)
norm = lambda x: re.sub(r'[^a-z0-9]','',str(x).lower())
d = s.merge(t.drop_duplicates('dtxsid'), on='dtxsid', how='left')
d['tier_after_cleanup'] = d['tier']
d['in_analysis_population'] = d.dtxsid.isin(pop)
d['exact_name_match'] = [norm(a)==norm(b) for a,b in zip(d.canonical_name, d.dsstox_preferred_name)]
# Desk check of name equivalence for the 28 rows whose names differ (see docs/AI_USAGE.md). NOT an independent human audit;
# reviewer1/reviewer2 columns are left untouched. Judged from chemical naming only (no web lookup was possible).
EQ = {2:'4-methoxybenzyl = anisyl',3:'tetradecanoate = myristate',5:'3-phenylpropanal = 3-phenylpropionaldehyde',6:'dodecanoate = laurate',
 7:'same compound, IUPAC name',12:'pentyl 2-hydroxybenzoate = amyl salicylate',16:'1,1-dimethoxydecane = decanal dimethyl acetal',
 20:'2-hydroxypropyl = propylene glycol carbonate',21:'p,alpha-dimethylstyrene = 1-methyl-4-isopropenylbenzene',25:'octanoate = caprylate',
 27:'prop-2-en-1-yl = allyl',30:'2-methylbenzenethiol = o-toluenethiol',31:'same compound, IUPAC name',34:'same compound',
 36:'3-phenyl-2-propen-1-ol = cinnamyl alcohol',37:'same salt, IUPAC name',40:'n-butyl = butyl',43:'same compound, stereo notation',
 46:'same compound',48:'3,7-dimethyloct-7-en-1-yl acetate = rhodinyl acetate',49:'same ester, CAS-style name'}
T3 = {0:'enzyme preparation (mixture); now Tier 3',39:'fatty-acid salt mixture; now Tier 3',42:'essential oil (UVCB); now Tier 3',45:'essential oil (UVCB); now Tier 3'}
POLY = {28:'cross-linked polymer, still Tier 1 (cleanup miss); not in analysis population',33:'copolymer, still Tier 1 (cleanup miss); not in analysis population'}
UNS = {17:'D&C Orange No. 3 vs C.I. Acid Orange 10: could not confirm without the FDA color-additive register or Dashboard; in analysis population'}
lab = {}
for k,v in EQ.items(): lab[k]=('equivalent',v)
for k,v in T3.items(): lab[k]=('not applicable (now Tier 3)',v)
for k,v in POLY.items(): lab[k]=('not a single defined chemical',v)
for k,v in UNS.items(): lab[k]=('unsure',v)
d['ai_desk_label'] = [lab.get(i,('exact normalized name match',''))[0] for i in d.index]
d['ai_desk_note'] = [lab.get(i,('',''))[1] for i in d.index]
d['ai_reviewer'] = 'Claude desk check (not independent human audit)'
print(d.ai_desk_label.value_counts().to_dict())
d.drop(columns=['tier']).to_csv('results/step30_audit_sample_check.csv', index=False)
print(len(d), d.tier_after_cleanup.value_counts(dropna=False).to_dict())
print('in analysis population:', int(d.in_analysis_population.sum()))
print('exact name match:', int(d.exact_name_match.sum()))
