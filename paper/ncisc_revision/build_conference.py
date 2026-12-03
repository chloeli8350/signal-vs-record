"""Build the two-column conference version (docx + pdf) from a Pandoc markdown file.

Run from paper/ncisc_revision/:
    python3 build_conference.py 11_conference_paper.md NCISC_conference_paper

Layout: US letter, 0.75 in margins, Times New Roman 10 pt, title block and abstract full width, body in two columns,
wide figures and tables span both columns (continuous section breaks), numbered ALL-CAPS section headings.
"""
import copy, os, re, subprocess, sys, tempfile
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC = sys.argv[1] if len(sys.argv) > 1 else '11_conference_paper.md'
OUT = (sys.argv[2] if len(sys.argv) > 2 else 'NCISC_conference_paper')
WIDE_FIGS = {1, 4, 5, 6}             # figures that span both columns
WIDE_W = {1: 5.0, 4: 5.2, 5: 6.4, 6: 5.4}  # displayed width (in) of each wide figure
WIDE_TABLES = {2, 5}              # tables that span both columns
PAGE_W, MARGIN, GAP = 8.5, 0.75, 0.25
FULL = PAGE_W - 2 * MARGIN                      # 7.0 in
COL = (FULL - GAP) / 2                           # 3.375 in
FONT = 'Times New Roman'
WEIGHTS = {'Stage': [3.5, .9, .9, 1.2], 'Level': [.95, .9, .6, 1, 1, 1.4, .65], 'Model': [1.5, 2.2, 1.4, 1.4],
           'Rank': [.4, 1.9, .8, .9, .7, .8, 1.0], 'Chemical': [2, 1, 1.3, 1.1, 1.1]}

tmp = tempfile.mkdtemp()
ref, raw = os.path.join(tmp, 'ref.docx'), os.path.join(tmp, 'raw.docx')
open(ref, 'wb').write(subprocess.run(['pandoc', '--print-default-data-file', 'reference.docx'], capture_output=True, check=True).stdout)


def set_font(style, name=FONT):
    style.font.name = name
    rpr = style.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.append(rf)
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    for a in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'): rf.set(qn(a), name)


d = Document(ref)
STY = {st.name.lower(): st for st in d.styles}
def sty(name): return STY[name.lower()]
for s in d.styles:
    if s.type == 1:
        try:
            set_font(s)
            s.font.color.rgb = RGBColor(0, 0, 0)
        except Exception:
            pass
sizes = {'Normal': 10, 'Body Text': 10, 'First Paragraph': 10, 'Compact': 9, 'Title': 20, 'Subtitle': 12, 'Author': 11,
         'Date': 9, 'Abstract': 9, 'Heading 1': 10, 'Heading 2': 10, 'Heading 3': 10, 'Image Caption': 8, 'Table Caption': 8,
         'Captioned Figure': 10, 'Figure': 10}
for n, v in sizes.items():
    try: sty(n).font.size = Pt(v)
    except KeyError: pass
for n in ('Body Text', 'First Paragraph', 'Normal'):
    pf = sty(n).paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(0), Pt(3), 1.0
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
h1 = sty('Heading 1'); h1.font.bold = True; h1.font.all_caps = True
h1.paragraph_format.space_before, h1.paragraph_format.space_after = Pt(8), Pt(3); h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
h2 = sty('Heading 2'); h2.font.bold = True; h2.font.italic = True
h2.paragraph_format.space_before, h2.paragraph_format.space_after = Pt(5), Pt(2); h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
for sec in d.sections:
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Inches(MARGIN)
d.save(ref)
subprocess.run(['pandoc', SRC, '-o', raw, '--reference-doc=' + ref, '--resource-path=.', '--wrap=none'], check=True)

doc = Document(raw)
body = doc.element.body


def text(el):
    return ''.join(t.text or '' for t in el.iter(qn('w:t')))


def has_img(el):
    return el.tag == qn('w:p') and any(True for _ in el.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}blip'))


def sect(cols, first=False):
    """A paragraph whose sectPr closes a section with `cols` columns."""
    p = OxmlElement('w:p')
    ppr = OxmlElement('w:pPr')
    sp = OxmlElement('w:spacing'); sp.set(qn('w:before'), '0'); sp.set(qn('w:after'), '0'); sp.set(qn('w:line'), '20'); sp.set(qn('w:lineRule'), 'exact')
    ppr.append(sp)
    ppr.append(make_sectpr(cols, first))
    p.append(ppr)
    return p


def make_sectpr(cols, first=False):
    sp = OxmlElement('w:sectPr')
    if not first:
        ty = OxmlElement('w:type'); ty.set(qn('w:val'), 'continuous'); sp.append(ty)
    pg = OxmlElement('w:pgSz'); pg.set(qn('w:w'), '12240'); pg.set(qn('w:h'), '15840'); sp.append(pg)
    m = OxmlElement('w:pgMar')
    for k in ('top', 'right', 'bottom', 'left'): m.set(qn('w:' + k), str(int(MARGIN * 1440)))
    m.set(qn('w:header'), '720'); m.set(qn('w:footer'), '720'); m.set(qn('w:gutter'), '0'); sp.append(m)
    c = OxmlElement('w:cols'); c.set(qn('w:num'), str(cols))
    if cols > 1:
        c.set(qn('w:space'), str(int(GAP * 1440)))
    sp.append(c)
    return sp


children = [c for c in body if c.tag != qn('w:sectPr')]
final_sectpr = body.find(qn('w:sectPr'))
for c in list(final_sectpr): final_sectpr.remove(c)
for c in make_sectpr(2): final_sectpr.append(c)

# ---- find the end of the title block (the 'Keywords' paragraph) and mark blocks
kw = next((c for c in children if c.tag == qn('w:p') and text(c).lstrip('*_ ').startswith('Keywords')), None)
assert kw is not None, "no 'Keywords' paragraph found: the abstract must be followed by a 'Keywords—' line"
idx_kw = children.index(kw)

# title block: center title, subtitle, authors; justify abstract
for c in children[:idx_kw + 1]:
    if c.tag == qn('w:p'):
        ppr = c.find(qn('w:pPr'))
        st = ppr.find(qn('w:pStyle')).get(qn('w:val')) if ppr is not None and ppr.find(qn('w:pStyle')) is not None else ''
        if st in ('Title', 'Subtitle', 'Author', 'Date') or (c not in (kw,) and len(text(c)) < 120):
            if ppr is None:
                ppr = OxmlElement('w:pPr'); c.insert(0, ppr)
            jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'center'); ppr.append(jc)

blocks = []   # (start_el, end_el) of wide blocks, in document order
i = idx_kw + 1
while i < len(children):
    c = children[i]
    if has_img(c):
        # figure: image paragraph + caption paragraph (next)
        cap = children[i + 1] if i + 1 < len(children) else c
        m = re.match(r'\s*(Fig\.|Figure)\s*(\d+)', text(cap))
        n = int(m.group(2)) if m else None
        # shrink to column width unless wide
        wide = n in WIDE_FIGS
        for ext in c.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent'):
            cx, cy = int(ext.get('cx')), int(ext.get('cy'))
            target = int((WIDE_W.get(n, FULL) if wide else COL) * 914400)
            ext.set('cx', str(target)); ext.set('cy', str(int(cy * target / cx)))
        for ext in c.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}ext'):
            if ext.get('cx'):
                cx, cy = int(ext.get('cx')), int(ext.get('cy'))
                target = int((WIDE_W.get(n, FULL) if wide else COL) * 914400)
                ext.set('cx', str(target)); ext.set('cy', str(int(cy * target / cx)))
        if wide: blocks.append((c, cap))
        i += 2
        continue
    m = re.match(r'\s*Table\s*(\d+)', text(c)) if c.tag == qn('w:p') else None
    if m and i + 1 < len(children) and children[i + 1].tag == qn('w:tbl'):
        n = int(m.group(1))
        end = children[i + 1]
        if i + 2 < len(children) and children[i + 2].tag == qn('w:p') and not (children[i + 2].find(qn('w:pPr')) is not None and children[i + 2].find(qn('w:pPr')).find(qn('w:pStyle')) is not None and children[i + 2].find(qn('w:pPr')).find(qn('w:pStyle')).get(qn('w:val')).startswith('Heading')):
            end = children[i + 2]
            for r in end.iter(qn('w:r')):
                rp = r.find(qn('w:rPr'))
                if rp is None:
                    rp = OxmlElement('w:rPr'); r.insert(0, rp)
                for t in ('w:sz','w:szCs'):
                    e = OxmlElement(t); e.set(qn('w:val'), '16'); rp.append(e)
        if n in WIDE_TABLES: blocks.append((c, end))
        i += 1
        continue
    i += 1

# table formatting
from docx.table import Table
for t_el in [c for c in body if c.tag == qn('w:tbl')]:
    t = Table(t_el, doc)
    prev = t_el.getprevious()
    n = int(re.match(r'\s*Table\s*(\d+)', text(prev)).group(1)) if prev is not None and re.match(r'\s*Table\s*(\d+)', text(prev)) else 0
    avail = FULL if n in WIDE_TABLES else COL
    w = WEIGHTS.get(t.rows[0].cells[0].text.strip()) or [1] * len(t.columns)
    w = [x / sum(w) * avail for x in w]
    t.autofit = False
    tblPr = t_el.tblPr
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tblPr.append(lay)
    bd = OxmlElement('w:tblBorders')
    for e in ('top', 'bottom', 'insideH'):
        x = OxmlElement('w:' + e); x.set(qn('w:val'), 'single'); x.set(qn('w:sz'), '4'); x.set(qn('w:color'), '888888'); bd.append(x)
    tblPr.append(bd)
    mar = OxmlElement('w:tblCellMar')
    for side in ('left', 'right'):
        x = OxmlElement('w:' + side); x.set(qn('w:w'), '50'); x.set(qn('w:type'), 'dxa'); mar.append(x)
    tblPr.append(mar)
    for ri, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr(); trPr.append(OxmlElement('w:cantSplit'))
        if ri == 0: trPr.append(OxmlElement('w:tblHeader'))
        for ci, cell in enumerate(row.cells):
            cell.width = Inches(w[ci])
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0); p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs:
                    r.font.size = Pt(7.5 if avail == COL else 8)
                    if ri == 0: r.font.bold = True
    grid = t_el.tblGrid
    for gc, wi in zip(grid.findall(qn('w:gridCol')), w): gc.set(qn('w:w'), str(int(wi * 1440)))

# captions: small, justified left; keep table caption with table
for c in body:
    if c.tag == qn('w:p'):
        tx = text(c)
        if re.match(r'\s*(Table\s*\d+\.|Fig\.\s*\d+\.|Figure\s*\d+\.)', tx):
            ppr = c.find(qn('w:pPr'))
            if ppr is None:
                ppr = OxmlElement('w:pPr'); c.insert(0, ppr)
            if tx.lstrip().startswith('Table'):
                kn = OxmlElement('w:keepNext'); ppr.append(kn)
            for r in c.iter(qn('w:r')):
                rpr = r.find(qn('w:rPr'))
                if rpr is None:
                    rpr = OxmlElement('w:rPr'); r.insert(0, rpr)
                sz = OxmlElement('w:sz'); sz.set(qn('w:val'), '16'); rpr.append(sz)

# ---- insert section breaks (build from the end so indices stay valid)
kw.addnext(sect(1, first=True)) if False else None
kw_ppr = kw.find(qn('w:pPr'))
if kw_ppr is None:
    kw_ppr = OxmlElement('w:pPr'); kw.insert(0, kw_ppr)
kw_ppr.append(make_sectpr(1, first=True))
for start, end in blocks:
    start.addprevious(sect(2))
    end.addnext(sect(1))

doc.save(OUT + '.docx')
subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', os.path.dirname(os.path.abspath(OUT)), OUT + '.docx'], check=True, capture_output=True)
print('built', OUT + '.docx', 'and', OUT + '.pdf')
