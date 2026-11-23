"""
Step 2.1 - Append one row per raw file to docs/data_versions.csv (SHA-256 computed here).

Usage (from project root):
    python scripts/register_raw_files.py data/raw/toxcast/*

Skips files already listed (same local_filename + sha256). Edit the constants if needed.
"""
import csv
import datetime as dt
import hashlib
import os
import sys

OUT = "docs/data_versions.csv"
SOURCE = "EPA ToxCast invitrodb"
RELEASE = "v4.3"
RELEASE_DATE = "2025-08-21"   # from invitrodb_v4_3_release_note_21AUG2025.html - confirm inside the note
URL = "https://www.epa.gov/comptox-tools/exploring-toxcast-data"
BY = ""                       # fill in your name/initials, or edit in the CSV afterwards
HEADER = ["source_name", "release_or_version", "release_date", "source_url", "download_date",
          "local_filename", "sha256", "downloaded_by", "notes"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main(paths):
    existing = set()
    if os.path.exists(OUT) and os.path.getsize(OUT) > 0:
        with open(OUT, newline="") as f:
            for r in csv.DictReader(f):
                existing.add((r["local_filename"], r["sha256"]))
    new = []
    for p in paths:
        if not os.path.isfile(p):
            continue
        digest = sha256(p)
        name = os.path.basename(p)
        if (name, digest) in existing:
            print("already listed:", name)
            continue
        mdate = dt.date.fromtimestamp(os.path.getmtime(p)).isoformat()
        new.append([SOURCE, RELEASE, RELEASE_DATE, URL, mdate, name, digest, BY,
                    "download_date = file modification date on local disk; version confirmed in release note"])
        print("added:", name, digest[:12])
    write_header = not os.path.exists(OUT) or os.path.getsize(OUT) == 0
    with open(OUT, "a", newline="") as f:
        w = csv.writer(f)
        if write_header:
            w.writerow(HEADER)
        w.writerows(new)
    print(f"{len(new)} row(s) appended to {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
