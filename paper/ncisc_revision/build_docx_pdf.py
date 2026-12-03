"""Build NCISC_research_paper.docx and .pdf from 06_final_paper.md (pandoc + python-docx + LibreOffice).
Run from paper/ncisc_revision/:  python3 build_docx_pdf.py"""
import subprocess, tempfile, os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC, OUT = '06_final_paper.md', 'NCISC_research_paper.docx'
tmp = tempfile.mkdtemp()
ref, raw = os.path.join(tmp, 'ref.docx'), os.path.join(tmp, 'raw.docx')
open(ref, 'wb').write(subprocess.run(['pandoc', '--print-default-data-file', 'reference.docx'], capture_output=True, check=True).stdout)

def set_font(style, name='Times New Roman'):
    style.font.name = name
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.append(rf)
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    for a in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'): rf.set(qn(a), name)

d = Document(ref)
for s in d.styles:
    if s.type == 1:
        try:
            set_font(s)
            if s.name.startswith('Heading') or s.name in ('Title', 'Subtitle'): s.font.color.rgb = RGBColor(0, 0, 0)
        except Exception: pass
for n, v in {'Normal': 11, 'Body Text': 11, 'First Paragraph': 11, 'Compact': 10, 'Title': 18, 'Subtitle': 13,
             'Heading 1': 14, 'Heading 2': 12, 'Heading 3': 11, 'Image Caption': 9.5, 'Table Caption': 10}.items():
    try: d.styles[n].font.size = Pt(v)
    except KeyError: pass
for n in ('Body Text', 'First Paragraph'):
    d.styles[n].paragraph_format.space_after = Pt(6); d.styles[n].paragraph_format.line_spacing = 1.15
for sec in d.sections: sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Inches(1)
d.save(ref)
subprocess.run(['pandoc', SRC, '-o', raw, '--reference-doc=' + ref, '--resource-path=.'], check=True)

WIDTHS = {4: None, 5: [2.0, 1.0, 1.3, 1.1, 1.1], 7: None}
by_first = {'Stage': [3.5, 0.9, 0.9, 1.2], 'Level': [0.95, 0.9, 0.6, 1.0, 1.0, 1.4, 0.65],
            'Model': [1.5, 2.2, 1.4, 1.4], 'Rank': [0.4, 1.9, 0.8, 0.9, 0.7, 0.8, 1.0], 'Chemical': [2.0, 1.0, 1.3, 1.1, 1.1]}
d = Document(raw)
for t in d.tables:
    w = by_first.get(t.rows[0].cells[0].text.strip())
    t.autofit = False
    tblPr = t._tbl.tblPr
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tblPr.append(lay)
    b = OxmlElement('w:tblBorders')
    for e in ('top', 'bottom', 'insideH'):
        x = OxmlElement('w:' + e); x.set(qn('w:val'), 'single'); x.set(qn('w:sz'), '4'); x.set(qn('w:color'), '888888'); b.append(x)
    tblPr.append(b)
    for i, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr(); trPr.append(OxmlElement('w:cantSplit'))
        if i == 0: trPr.append(OxmlElement('w:tblHeader'))
        for j, c in enumerate(row.cells):
            if w: c.width = Inches(w[j])
            for p in c.paragraphs:
                p.paragraph_format.space_after = Pt(1)
                for r in p.runs:
                    r.font.size = Pt(8.5)
                    if i == 0: r.font.bold = True
    if w:
        grid = t._tbl.tblGrid
        for gc, wi in zip(grid.findall(qn('w:gridCol')), w): gc.set(qn('w:w'), str(int(wi * 1440)))
for p in d.paragraphs:
    if p.text.startswith('Table ') and len(p.text) > 20: p.paragraph_format.keep_with_next = True
d.save(OUT)
subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', OUT], check=True, capture_output=True)
print('built', OUT, 'and PDF')
