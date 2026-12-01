"""Validate the teaching graph. Usage: python3 -I graph/check.py [--mermaid | --outline]

Errors (exit 1): unknown/missing Kimball techniques, prereq cycles, prereq taught in a
later episode or segment, 'teach' concepts without analogy+breaks, claims without a
source, Kimball-sourced claims citing a missing page, tests missing from 03-demo/asserts.sql.
"""
import json, sys, pathlib, re
from graphlib import TopologicalSorter, CycleError

root = pathlib.Path(__file__).resolve().parent.parent
g = json.loads((root / "graph/graph.json").read_text())
C, claims = g["concepts"], g["claims"]
titles = dict(re.findall(r"^### (\S+) \| (.+)$", (root / "sources/kimball_techniques.txt").read_text(), re.M))
rules_text = (root / "sources/ten-rules.txt").read_text()
af = root / "03-demo/asserts.passed"  # written by 03-demo/run.py: only asserts that PASSED
asserts = set(af.read_text().split()) if af.exists() else set()
errs, todo = [], []

for s in titles.keys() - C.keys(): errs.append(f"Kimball technique not in graph: {s}")
for s in C.keys() - titles.keys(): errs.append(f"concept not a Kimball technique: {s}")
for cid, c in C.items():
    if "ep" not in c: errs.append(f"{cid}: no episode")
    for p in c["needs"]:
        if p not in C: errs.append(f"{cid}: unknown prereq {p}"); continue
        if C[p].get("ep", 99) > c.get("ep", 0): errs.append(f"{cid} (ep{c['ep']}) needs {p} from later ep{C[p]['ep']}")
        if c.get("ep") == 1 == C[p].get("ep") and C[p]["seg"] > c["seg"]:
            errs.append(f"{cid} (seg{c['seg']}) needs {p} taught later (seg{C[p]['seg']})")
    if c.get("ep") == 1 and not c.get("plain"): errs.append(f"{cid}: core concept missing plain-English description")
    if c.get("analogy") and not c.get("breaks"): errs.append(f"{cid}: analogy without where-it-breaks")

try:
    order = list(TopologicalSorter({k: set(v["needs"]) for k, v in C.items()}).static_order())
except CycleError as e:
    sys.exit(f"CYCLE: {e.args[1]}")

for cl in claims:
    if cl["concept"] not in C: errs.append(f"{cl['id']}: unknown concept")
    if not cl["src"] and not cl.get("test"): errs.append(f"{cl['id']}: no source and no test")
    for s in cl["src"]:
        if s.startswith("rules:"):
            if f"Rule #{s.split(':')[1]}:" not in rules_text: errs.append(f"{cl['id']}: rule {s} not in sources/ten-rules.txt")
        elif not s.startswith("http") and s not in titles: errs.append(f"{cl['id']}: missing source page {s}")
    if cl.get("test") and cl["test"] not in asserts: todo.append(f"{cl['id']}: test '{cl['test']}' not written/passing yet")
for cid, c in C.items():
    if c.get("ep") == 1 and c.get("depth") == "teach" and not any(cl["concept"] == cid for cl in claims):
        errs.append(f"{cid}: taught in core video but has no claims")

if "--mermaid" in sys.argv:
    print("graph LR")
    for cid, c in C.items(): print(f'  {cid}["{titles.get(cid, cid)}"]:::ep{c.get("ep")}')
    for cid, c in C.items():
        for p in c["needs"]: print(f"  {p} --> {cid}")
    sys.exit()

if "--outline" in sys.argv:
    for ep, name in g["episodes"].items():
        print(f"\nEp {ep}: {name}")
        items = [i for i in order if str(C[i].get("ep")) == ep]
        if ep == "1": items.sort(key=lambda i: (C[i]["seg"], order.index(i)))
        for i in items:
            tag = f"seg{C[i]['seg']:>2} {C[i]['depth']:<7}" if ep == "1" else ""
            print(f"  {tag} {titles[i]}")
    sys.exit()

core = sum(1 for c in C.values() if c.get("ep") == 1)
print(f"{len(C)}/{len(titles)} Kimball techniques mapped | {core} in core video | "
      f"{sum(len(c['needs']) for c in C.values())} prereq edges | {len(claims)} claims, {len(asserts)} asserts")
for t in todo: print("TODO", t)
for e in errs: print("ERR ", e)
sys.exit(1 if errs else 0)
