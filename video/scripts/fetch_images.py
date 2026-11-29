"""Fetch the web photos used in the video from Wikimedia Commons and record credits.

Run from the video/ folder:  python3 scripts/fetch_images.py
Writes public/img/*.jpg|png and public/img/credits.json (license + author for each photo).
"""
import json, os, re, sys, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "signal-vs-record-video/1.0 (student research project; image fetch)"}

# name, search text, text that must appear in the file title
PHOTOS = [
    ("aisle", "Drinks aisle Smith's Food and Drug Gillette Wyoming", "Drinks aisle of Smith"),
    ("pipette", "Pipetting.jpg", "File:Pipetting.jpg"),
    ("plate", "96-well plate.jpg", "File:96-well plate.jpg"),
    ("library", "Collecting books for readers in the reserve stacks 1964", "Collecting books for readers"),
    ("cdc", "CDC scientist transfers H7N9", "CDC scientist transfers H7N9"),
    ("keyboard", "Laptop keyboard abstraction", "Laptop keyboard abstraction"),
    ("dna", "DNA double helix model Berlin", "20251019 Replica DNA double helix model Berlin 04"),
    ("microscope", "Man using microscope in laboratory LCCN2016882745", "Man using microscope in laboratory"),
]


def get(url):
    import time
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5:
                raise
            time.sleep(30 * (attempt + 1))  # Wikimedia asks clients to back off
    raise RuntimeError("unreachable")


def find(search, must):
    q = urllib.parse.urlencode({
        "action": "query", "generator": "search", "gsrnamespace": 6, "gsrlimit": 8,
        "gsrsearch": search, "prop": "imageinfo", "iiprop": "url|extmetadata|size",
        "iiurlwidth": 1920, "format": "json",
    })
    pages = json.loads(get(API + "?" + q)).get("query", {}).get("pages", {})
    for p in pages.values():
        if must.lower() in p["title"].lower():
            return p
    raise SystemExit(f"no match for {search!r}")


os.makedirs("public/img", exist_ok=True)
credits = json.load(open("public/img/credits.json")) if os.path.exists("public/img/credits.json") else {}
import time
for name, search, must in PHOTOS:
    if name in credits and os.path.exists(credits[name]["file"]):
        continue  # already fetched
    time.sleep(45)  # be polite: Wikimedia rate-limits quick bursts
    p = find(search, must)
    ii = p["imageinfo"][0]
    meta = ii["extmetadata"]
    url = ii["thumburl"].split("?")[0].replace("//thumb.wikimedia.org/", "//upload.wikimedia.org/")
    ext = os.path.splitext(url)[1].lower() or ".jpg"
    path = f"public/img/{name}{ext}"
    with open(path, "wb") as f:
        f.write(get(url))
    author = re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "unknown")).strip()
    credits[name] = {
        "file": path,
        "title": p["title"],
        "license": meta.get("LicenseShortName", {}).get("value"),
        "author": author,
        "page": ii.get("descriptionurl"),
    }
    print(name, path, credits[name]["license"], "|", author[:50])
json.dump(credits, open("public/img/credits.json", "w"), indent=1)
