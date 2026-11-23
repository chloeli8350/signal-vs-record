"""Find the mc6 flag ID -> name mapping (and fitc meanings) in the local release documentation.
Usage (project root, .venv active):  python scripts/python/find_flag_names.py
Searches the release note HTML, README PDF text (if pypdf installed) and data dictionaries.
"""
import glob
import html
import re

def text_of(path):
    raw = open(path, encoding="utf-8", errors="ignore").read()
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(p|tr|li|h\d)>", "\n", raw)
    raw = re.sub(r"(?i)</t[dh]>", " | ", raw)
    return html.unescape(re.sub(r"<[^>]+>", " ", raw))

files = glob.glob("data/raw/toxcast/*.html") + glob.glob("data/raw/toxcast/*.csv") + \
        glob.glob("../../NCISC/data_dictionary*.csv") + glob.glob("/Users/*/Documents/NCISC/data_dictionary*.csv")
try:
    from pypdf import PdfReader
    for p in glob.glob("data/raw/toxcast/*.pdf"):
        open(p + ".txt", "w").write("\n".join(pg.extract_text() or "" for pg in PdfReader(p).pages))
        files.append(p + ".txt")
except ImportError:
    print("(pypdf not installed - PDF skipped; run `pip install pypdf` to include it)")

pat = re.compile(r"mc6_mthd_id|mc6 flag|level 6 flag|flag\s*id|fitc|fit categor|"
                 r"singlept|noise|border|efficacy\.?50|overfit|low\.nconc|low\.nrep|gnls\.lowconc|"
                 r"modl\.directionality|multipoint\.neg|bmd\.high|viability\.gnls|no\.med\.gt\.3bmad", re.I)
for f in files:
    if f.endswith("mc5-6_winning_model_fits-flags_invitrodbv4_3_AUG2024.csv"):
        continue
    try:
        lines = text_of(f).splitlines() if f.endswith((".html", ".txt")) else open(f, errors="ignore").read().splitlines()
    except Exception as e:
        print("skip", f, e); continue
    hits = [i for i, l in enumerate(lines) if pat.search(l)]
    if not hits:
        continue
    print("\n" + "=" * 20, f, f"({len(hits)} matching lines)")
    shown = set()
    for i in hits[:60]:
        for j in range(max(0, i - 1), min(len(lines), i + 2)):
            if j not in shown and lines[j].strip():
                print(lines[j].strip()[:220]); shown.add(j)
        print("-")
