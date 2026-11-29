"""Read the two filled reviewer forms and the spot check; report agreement. Usage:
python3 scripts/33_audit_agreement.py  (needs results/audit_forms/identity_audit_reviewer1.xlsx and ...reviewer2.xlsx filled in)"""
import pandas as pd, numpy as np
from scipy.stats import beta
def load(f): return pd.read_excel(f,header=3,dtype=str)
r1=load('results/audit_forms/identity_audit_reviewer1.xlsx'); r2=load('results/audit_forms/identity_audit_reviewer2.xlsx')
m=r1[['dtxsid','canonical_name','label','note']].merge(r2[['dtxsid','label','note']],on='dtxsid',suffixes=('_r1','_r2'))
m=m.dropna(subset=['label_r1','label_r2']); n=len(m)
agree=(m.label_r1==m.label_r2).mean()
cats=sorted(set(m.label_r1)|set(m.label_r2)); pe=sum((m.label_r1==c).mean()*(m.label_r2==c).mean() for c in cats)
kappa=(agree-pe)/(1-pe) if pe<1 else float('nan')
err=((m.label_r1=='error')|(m.label_r2=='error')).sum()
lo=0.0 if err==0 else beta.ppf(0.025,err,n-err+1); hi=beta.ppf(0.975,err+1,n-err) if err<n else 1.0
print(f'n={n} agreement={agree:.3f} kappa={kappa:.3f} rows with any error label={err} (exact 95% CI {lo:.3f} to {hi:.3f})')
print('disagreements:'); print(m[m.label_r1!=m.label_r2][['canonical_name','label_r1','label_r2','note_r1','note_r2']].to_string())
m.to_csv('results/step33_identity_audit_50_agreement.csv',index=False)
try:
    s=pd.read_excel('results/audit_forms/spotcheck_30.xlsx',header=3,dtype=str).dropna(subset=['name_agrees','cas_agrees'])
    print(f'spot check n={len(s)} name agrees {int((s.name_agrees=="yes").sum())}, CAS agrees {int((s.cas_agrees=="yes").sum())}')
    s.to_csv('results/step33_spotcheck_30_filled.csv',index=False)
except Exception as e: print('spot check not filled:',e)
