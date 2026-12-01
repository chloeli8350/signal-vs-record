"""Pick the fonts for the second cinematic cut, seeded so the choice is reproducible.

Seed 984. Four roles, each drawn from a pool of distinctive open-licence typefaces (Fontsource packages):
  display  - big numerals and headings
  serif    - italic subtitles and explanations
  mono     - small data labels
  caption  - the subtitles under the picture (must stay very legible)
Run from video/:  python3 scripts/pick_fonts.py
Writes src/fontPick.json and copies the chosen woff2 files to public/fonts/.
"""
import json, os, random, shutil, subprocess

SEED = 984
POOLS = {
    "display": ["abril-fatface", "gloock", "chonburi", "bowlby-one", "staatliches", "anton", "paytone-one", "righteous", "bungee", "alfa-slab-one"],
    "serif": ["instrument-serif", "dm-serif-display", "playfair-display", "bodoni-moda", "fraunces"],
    "mono": ["space-mono", "dm-mono", "fragment-mono", "red-hat-mono", "sometype-mono"],
    "caption": ["archivo-black", "lilita-one", "righteous", "paytone-one", "bowlby-one", "syne", "unbounded"],
}
pkgs = sorted({p for pool in POOLS.values() for p in pool})
subprocess.run(["npm", "install", "--silent", "--no-audit", "--no-fund"] + [f"@fontsource/{p}" for p in pkgs], check=True)

def files(pkg, italic=False):
    base = f"node_modules/@fontsource/{pkg}/files/{pkg}-latin-400-{'italic' if italic else 'normal'}.woff2"
    return base if os.path.exists(base) else None

rng = random.Random(SEED)
chosen, used = {}, set()
for role, pool in POOLS.items():
    order = pool[:]
    rng.shuffle(order)
    for pkg in order:
        if pkg in used:
            continue
        f = files(pkg, italic=(role == "serif"))
        if f:
            chosen[role] = {"pkg": pkg, "file": os.path.basename(f), "italic": role == "serif"}
            used.add(pkg)
            os.makedirs("public/fonts", exist_ok=True)
            shutil.copy(f, "public/fonts/")
            break
json.dump({"seed": SEED, "fonts": chosen}, open("src/fontPick.json", "w"), indent=1)
print(json.dumps(chosen, indent=1))
