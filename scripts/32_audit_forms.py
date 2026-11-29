"""Build blind reviewer forms (xlsx with dropdowns) for the 50-chemical identity audit and the 30-chemical spot check.
Forms contain no pre-filled labels. Usage: python3 scripts/32_audit_forms.py"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
def form(df, cols, entry, out, title, dd):
    wb=Workbook(); ws=wb.active; ws.title='Review'
    ws.append([title]); ws['A1'].font=Font(bold=True,size=12)
    ws.append(['Open each dashboard_url, compare the name and CAS shown there with the columns on the left, then fill the yellow columns. Do not look at the other reviewer\'s file.'])
    ws.append([])
    ws.append(cols+entry)
    for c in range(1,len(cols+entry)+1): ws.cell(4,c).font=Font(bold=True)
    for _,r in df.iterrows(): ws.append([r[c] if pd.notna(r[c]) else '' for c in cols]+['']*len(entry))
    n=len(df)
    for j,e in enumerate(entry):
        col=len(cols)+j+1
        for i in range(5,5+n): ws.cell(i,col).fill=PatternFill('solid',fgColor='FFF2CC')
        if e in dd:
            v=DataValidation(type='list',formula1='"'+','.join(dd[e])+'"',allow_blank=True); ws.add_data_validation(v)
            v.add(f'{get_column_letter(col)}5:{get_column_letter(col)}{4+n}')
    for c in range(1,len(cols+entry)+1): ws.column_dimensions[get_column_letter(c)].width=26
    ws.column_dimensions[get_column_letter(len(cols)+len(entry))].width=40
    ws.freeze_panes='A5'; wb.save(out)
a=pd.read_csv('results/tier1_audit_sample_50.csv',dtype=str)
cols=['dtxsid','canonical_name','cas_all','dsstox_preferred_name','dashboard_url']
for k in (1,2):
    form(a,cols,['label','note'],f'results/audit_forms/identity_audit_reviewer{k}.xlsx',f'Identity audit, reviewer {k}: label ok (same chemical), error (different chemical) or unsure',{'label':['ok','error','unsure']})
s=pd.read_csv('results/tier1_spotcheck.csv',dtype=str)
form(s,['dtxsid','cas_number','canonical_name','dashboard_url'],['dashboard_name','dashboard_cas','name_agrees','cas_agrees','note'],'results/audit_forms/spotcheck_30.xlsx','Spot check: copy the name and CAS from the Dashboard, then answer yes or no',{'name_agrees':['yes','no'],'cas_agrees':['yes','no']})
print('ok')
