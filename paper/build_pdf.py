"""Build paper/manuscript.pdf and manuscript.docx from abstract.md, manuscript.md, references.bib and figures/.
Needs pandoc and a Chromium/Chrome binary. Usage: python3 paper/build_pdf.py"""
import re, subprocess, pathlib, shutil, os
here = pathlib.Path(__file__).resolve().parent
ms = (here/'manuscript.md').read_text()
ab = (here/'abstract.md').read_text().replace('# Abstract','## Abstract',1)
head, rest = ms.split('---', 1)
rest = re.sub(r'# 6\. References.*?(?=\n---|\*\*Research interpretation)', '# 6. References\n\n::: {#refs}\n:::\n\n', rest, flags=re.S)
rest = re.sub(r'(\*\*Table \d\.[^\n]*\n\n)((?:\|[^\n]*\n)+)', lambda m: '::: {.tbl}\n\n' + m.group(1) + m.group(2) + '\n:::\n', rest)
meta = '---\nbibliography: references.bib\nnocite: "@*"\ncss: style.css\n---\n\n'
(here/'_build.md').write_text(meta + head + '\n' + ab + '\n---' + rest)
(here/'style.css').write_text('body{font-family:Georgia,serif;font-size:11pt;line-height:1.45;max-width:7in;margin:auto}h1{font-size:16pt}h2{font-size:13pt}img{max-width:100%}figure{page-break-inside:avoid}code{font-size:9pt}table{font-size:8.5pt;border-collapse:collapse;margin:6px 0 14px}th,td{padding:2px 6px;border-bottom:1px solid #ddd;text-align:left;vertical-align:top}tr{page-break-inside:avoid}table{page-break-inside:avoid;width:100%}thead{display:table-header-group}div.tbl{page-break-inside:avoid;break-inside:avoid}')
subprocess.run(['pandoc','_build.md','-s','--citeproc','--embed-resources','--resource-path=.','-o','_build.html'],cwd=here,check=True)
subprocess.run(['pandoc','_build.md','-s','--citeproc','--resource-path=.','-o','manuscript.docx'],cwd=here,check=True)
chrome = shutil.which('chromium') or shutil.which('google-chrome') or next(pathlib.Path('/opt/pw-browsers').glob('chromium-*/chrome-linux*/chrome'))
subprocess.run([str(chrome),'--headless','--no-sandbox','--disable-gpu','--no-pdf-header-footer',f'--print-to-pdf={here/"manuscript.pdf"}',(here/'_build.html').as_uri()],check=True)
for f in ('_build.md','_build.html'): (here/f).unlink()
print('wrote', here/'manuscript.pdf')
