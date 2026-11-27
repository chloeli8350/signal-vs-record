"""Checking loop for the multi-agent extension (Amendment N). Run after every agent finishes and before synthesis:
    python3 scripts/21_agent_loop_check.py
Reads docs/novel_analysis_registry.csv and the repo; exits non-zero on any problem. It checks that agents
(1) do not repeat each other's question, (2) write only inside their own script/output prefix,
(3) did not read another agent's results before finishing (no cross-contamination), (4) delivered every declared output when DONE,
(5) reached directions that do not contradict each other on the same quantity.
Agents record conclusions in results/step21<letter>_conclusion.json: {"id","quantity","direction":-1|0|1,"statement","n_tests_run"}."""
import itertools, json, os, re, subprocess, sys
import pandas as pd

reg = pd.read_csv("docs/novel_analysis_registry.csv", dtype=str, keep_default_na=False)
problems = []
def words(s): return set(re.findall(r"[a-z]{4,}", s.lower())) - {"with", "that", "than", "after", "which", "their", "among", "from", "have", "does"}

# 1. no repeated question / overlapping scope
for a, b in itertools.combinations(reg.itertuples(), 2):
    ja = len(words(a.question) & words(b.question)) / max(1, len(words(a.question) | words(b.question)))
    if ja > 0.35: problems.append(f"{a.id}/{b.id}: questions overlap (Jaccard {ja:.2f})")
    if a.output_prefix == b.output_prefix or a.script == b.script: problems.append(f"{a.id}/{b.id}: same script or output prefix")
    if a.quantity == b.quantity: problems.append(f"{a.id}/{b.id}: same quantity '{a.quantity}' claimed twice")

# 2. each agent writes only inside its own prefix (checks files modified since the registry commit, plus untracked)
changed = subprocess.run("git status --porcelain", shell=True, capture_output=True, text=True).stdout.split("\n")
files = [l[3:].strip() for l in changed if l.strip()]
protected = ("data/processed/", "results/step13", "results/step14", "results/step16", "results/step17", "results/step18",
             "results/step19", "results/step20", "scripts/1", "scripts/20", "docs/methodology", "docs/decision_log.md")
for f in files:
    owners = [r for r in reg.itertuples() if f.startswith(r.output_prefix) or f == r.script or f.startswith(r.script.rsplit(".", 1)[0])]
    if f.startswith(protected) and not f.startswith("scripts/21"):
        problems.append(f"{f}: modifies a frozen or shared file (agents must not)")
    if f.startswith("results/step21") and not owners:
        problems.append(f"{f}: output belongs to no registered agent")
    if len(owners) > 1: problems.append(f"{f}: claimed by several agents {[o.id for o in owners]}")

# 3. no agent reads another agent's results
for r in reg.itertuples():
    if os.path.exists(r.script):
        src = open(r.script).read()
        for o in reg.itertuples():
            if o.id != r.id and o.output_prefix in src:
                problems.append(f"{r.id}: script reads {o.id}'s outputs ({o.output_prefix})")

# 4/5. deliverables and contradictions
concl = []
for r in reg.itertuples():
    if r.status != "DONE": continue
    p = f"{r.output_prefix}conclusion.json"
    if not os.path.exists(r.script): problems.append(f"{r.id}: DONE but script missing")
    if not os.path.exists(p): problems.append(f"{r.id}: DONE but {p} missing"); continue
    c = json.load(open(p)); concl.append(c)
    if c.get("id") != r.id: problems.append(f"{r.id}: conclusion id mismatch")
    if "n_tests_run" not in c: problems.append(f"{r.id}: n_tests_run missing (needed for multiplicity)")
for a, b in itertools.combinations(concl, 2):
    if a["quantity"] == b["quantity"] and a["direction"] * b["direction"] < 0:
        problems.append(f"{a['id']}/{b['id']}: contradictory directions on {a['quantity']}")
n_tests = sum(c.get("n_tests_run", 0) for c in concl)
print(f"agents registered {len(reg)}, DONE {int((reg.status == 'DONE').sum())}, total tests across agents {n_tests}")
if problems:
    print("PROBLEMS:"); [print(" -", p) for p in problems]; sys.exit(1)
print("loop check passed")
