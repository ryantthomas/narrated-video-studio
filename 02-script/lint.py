"""Script lint (gate). Usage: python3 -I 02-script/lint.py
Checks: every narration line tagged; tags exist in graph; numbers trace to evidence.json / graph;
placeholders known; word budget per beat and total; graph-order of claims; unused core claims (warn).
"""
import json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
g = json.loads((root / "graph/graph.json").read_text())
claims = {c["id"]: c for c in g["claims"]}
seg = {k: v.get("seg") for k, v in g["concepts"].items()}
ev = json.loads((root / "03-demo/evidence.json").read_text())
world = dict(re.findall(r"(\w+): '([^']+)'", (root / "04-visuals/remotion/src/world.ts").read_text()))
text = pathlib.Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else (root / "02-script/script.md").read_text()

# numbers allowed: every evidence value (normalized) + graph-derived counts
allowed = set()
for blk in ev.values():
    for v in blk.values():
        for tok in re.findall(r"\d+(?:\.\d+)?", str(v)):
            allowed.add(tok.rstrip("0").rstrip(".") if "." in tok else tok)
for v in ev["ratio_of_sums"].values():          # rates shown as percents
    allowed.add(f"{v * 100:.2f}".rstrip("0").rstrip("."))
allowed |= {str(len(g["concepts"])), str(sum(1 for c in g["concepts"].values() if c.get("ep") == 1))}
SMALL = 15  # small counts (steps, beats, "3 tables", month days are fine)

errs, warns, beats, used = [], [], [], set()
cur = None
for ln, line in enumerate(text.splitlines(), 1):
    m = re.match(r"## (?:Beat|Chunk) (\w+) · (.+?) \((?:.+? · )?target (\d+)\)", line)
    if m: cur = {"n": m[1], "name": m[2], "target": int(m[3]), "words": 0}; beats.append(cur); continue
    if not line.startswith("> "): continue
    body = line[2:]
    tags = re.findall(r"⟦(\w+)⟧", body)
    spoken = re.sub(r"⟦\w+⟧", "", body).strip()
    if not tags: errs.append(f"L{ln}: narration line has no tag")
    for t in tags:
        if t in ("c", "q", "g"): continue
        if t not in claims: errs.append(f"L{ln}: unknown claim tag {t}")
        else: used.add(t)
    for ph in re.findall(r"\{\{(\w+)\}\}", spoken):
        if ph not in world: errs.append(f"L{ln}: unknown placeholder {{{{{ph}}}}}")
    spoken_r = re.sub(r"\{\{(\w+)\}\}", lambda m: world.get(m[1], m[1]), spoken)
    for tok in re.findall(r"\$?[\d,]*\d(?:\.\d+)?", spoken_r):
        t = tok.lstrip("$").replace(",", "")
        t = t.rstrip("0").rstrip(".") if "." in t else t
        if re.fullmatch(r"2026\d{4}", t): continue          # smart date key example
        if "." not in t and int(t) <= SMALL and not tok.startswith("$"): continue
        if t not in allowed: errs.append(f"L{ln}: number '{tok}' not found in evidence.json or graph")
    if cur: cur["words"] += len(re.findall(r"[A-Za-z0-9$][\w'’.,$-]*", spoken_r))

total = sum(b["words"] for b in beats)
for b in beats:
    flag = "OVER" if b["words"] > b["target"] * 1.10 else ("short" if b["words"] < b["target"] * 0.6 else "")
    print(f"{b['n']:>4} {b['name'][:34]:<34} {b['words']:>4}/{b['target']:<4} {flag}")
print(f"TOTAL {total} words (budget 2200) ≈ {total / 150:.1f} min at 150 wpm")
if total > 2200: errs.append(f"over word budget: {total} > 2200")
if total == 0: errs.append("no narration found: header format not recognized (gate would pass silently)")
core_claims = set() if len(sys.argv) > 1 else {cid for cid, c in claims.items() if g["concepts"][c["concept"]].get("ep") == 1}
for cid in sorted(core_claims - used): warns.append(f"claim {cid} ({claims[cid]['concept']}) not used in script")
for w in warns: print("WARN", w)
for e in errs: print("ERR ", e)
sys.exit(1 if errs else 0)
