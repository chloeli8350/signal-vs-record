"""
Append the three CTD files to docs/data_versions.csv (sha256, file-header release stamp, file date).
Run once from the project root:  python3 scripts/log_ctd_data_versions.py
Skips any CTD file already listed, so running it twice does not duplicate rows.
"""
import csv
import datetime
import glob
import gzip
import hashlib
import os
import re

PATH = "docs/data_versions.csv"

with open(PATH, newline="") as fh:
    existing = {(r[0], r[5]) for r in csv.reader(fh) if len(r) > 5}

rows = []
for f in sorted(glob.glob("data/raw/ctd/*.gz")):
    name = os.path.basename(f)
    if ("CTD", name) in existing:
        print("already logged, skipping:", name)
        continue
    h = hashlib.sha256()
    with open(f, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    created = None
    with gzip.open(f, "rt", encoding="utf-8") as fh:
        for line in fh:
            if not line.startswith("#"):
                break
            if "Report created" in line:
                created = line.split(":", 1)[1].strip()
    iso = ""
    if created:
        m = re.search(r"([A-Z][a-z]{2}) (\d{1,2}) [\d:]+ \w+ (\d{4})", created)
        if m:
            iso = datetime.datetime.strptime(" ".join(m.groups()), "%b %d %Y").date().isoformat()
    mtime = datetime.date.fromtimestamp(os.path.getmtime(f)).isoformat()
    rows.append(["CTD",
                 ("report created " + created) if created else "report-created stamp not found in header",
                 iso, "https://ctdbase.org/downloads/", mtime, name, h.hexdigest(), "CL",
                 "download_date = file modification date on local disk; "
                 "release label = 'Report created' timestamp in the file header"])

if rows:
    with open(PATH, "rb") as fh:
        ends_with_newline = fh.read().endswith(b"\n")
    with open(PATH, "a", newline="") as out:
        if not ends_with_newline:
            out.write("\n")
        csv.writer(out, lineterminator="\n").writerows(rows)

for r in rows:
    print(r[5], "|", r[1], "|", r[2], "|", r[4], "|", r[6][:12] + "...")
print("added", len(rows), "row(s) to", PATH)
