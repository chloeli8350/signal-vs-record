"""Pull live CompTox Dashboard name/CAS for the Tier 1 spot-check sample.
Output: results/tier1_dashboard_pull.csv (raw capture; does not modify tier1_spotcheck.csv)."""
import csv, re, json, time, datetime, urllib.request

import sys
SRC = sys.argv[1] if len(sys.argv) > 1 else "results/tier1_spotcheck.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "results/tier1_dashboard_pull.csv"

def grab(field, seg):
    m = re.search(field + r':"((?:[^"\\]|\\.)*)"', seg)
    if not m:
        return ""
    return json.loads('"' + m.group(1) + '"')

def nuxt_vars(html):
    """Map the page's compressed variable names (ij, m, ...) to their values."""
    m = re.search(r"window\.__NUXT__=\(function\(([^)]*)\)", html)
    if not m: return {}
    names = m.group(1).split(",")
    end = html.rfind("}}}(")
    a = html[end + 4: html.find("</script>", end)]
    vals, i, n = [], 0, len(a)
    while i < n:
        if a[i] == '"':
            j = i + 1
            while a[j] != '"':
                j += 2 if a[j] == "\\" else 1
            vals.append(json.loads(a[i:j + 1])); i = j + 1
        else:
            j = i
            while j < n and a[j] != ",": j += 1
            vals.append(a[i:j]); i = j
        i += 1  # skip comma
    return dict(zip(names, vals))

def grab_var(field, seg, vars_):
    v = grab(field, seg)
    if v: return v
    m = re.search(field + r":([A-Za-z_$][A-Za-z_$0-9]*)[,}]", seg)
    val = vars_.get(m.group(1), "") if m else ""
    return val if isinstance(val, str) and not val.startswith("void") else ""

def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())

rows = list(csv.DictReader(open(SRC)))
out = []
stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
for r in rows:
    url = r["dashboard_url"]
    html, status = "", ""
    for attempt in range(3):
        try:
            resp = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60)
            html, status = resp.read().decode("utf-8", "replace"), resp.status
            break
        except Exception as e:
            status = str(e); time.sleep(3)
    i = html.find("activeChemical:{")
    seg = html[i:i + 4000] if i >= 0 else ""
    V = nuxt_vars(html)
    name, cas = grab_var("preferredName", seg, V), grab_var("casrn", seg, V)
    iupac = grab_var("acdIupacName", seg, V)
    out.append({
        "dtxsid": r["dtxsid"], "our_cas": r.get("cas_number") or r["cas_all"], "our_dsstox_preferred_name": r.get("dsstox_preferred_name", ""), "our_name": r["canonical_name"],
        "dashboard_url": url, "http_status": status, "retrieved_utc": stamp,
        "dashboard_preferred_name": name, "dashboard_iupac_name": iupac, "dashboard_casrn": cas,
        "cas_agrees": ("yes" if cas in re.split(r"[;|,\s]+", (r.get("cas_number") or r["cas_all"])) else "no") if cas else "not independently reviewed",
        "name_agrees_exact": ("yes" if norm(name) == norm(r["canonical_name"]) else "no") if name else "not independently reviewed",
        "review_status": "not independently reviewed",
    })
    time.sleep(1)
def screen(o):  # rule-based desk screen, NOT a reviewer decision
    if o["cas_agrees"] == "no": return "error"
    if o["cas_agrees"] == "yes" and o["name_agrees_exact"] == "yes": return "ok"
    return "unsure"
for o in out:
    o["desk_screen_label"] = screen(o); o["reviewer_label"] = ""  # reviewer_label is for humans
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(len(out), "rows;", sum(1 for o in out if not o["dashboard_casrn"]), "without parsed CAS")
