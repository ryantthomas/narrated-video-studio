"""Sync gate (user R9 v3: checkmarks circled nothing because the IDE footage ran 4 s behind the voice).
Usage: python3 -I 06-edit/check_sync.py <chunk>   -- exits 1 on any drift. Called by render_chunk.py before every render.
Checks the files Remotion actually uses (src/data timeline + marks): every typed line starts at its narration line
(+0.3 s, ±0.15 s), every query's results are on screen before its reveal line starts, and the marks were recorded
against THIS timeline (narration rebuilt after the IDE take => re-record the IDE: 04-visuals/ide/sync_chunk.sh)."""
import json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent / "04-visuals/remotion/src/data"
chunk = sys.argv[1]; mp = R / f"{chunk}-marks.json"
if not mp.exists(): print(f"sync: no IDE marks for {chunk} (nothing to check)"); sys.exit(0)
rec = json.loads(mp.read_text()); M = rec["marks"]
L = [e for e in json.loads((R / f"{chunk}-timeline.json").read_text())["events"] if e["kind"] == "line"]
T0 = L[rec.get("first_line", 5)]["start"]; nt = lambda m: T0 + (m - M["sync0"]); bad = []
for k, v in M.items():
    if k.startswith("type_"):
        i = int(k[5:]); d = nt(v) - (L[i]["start"] + 0.3)
        if abs(d) > 0.15: bad.append(f"line {i + 1}: typing starts {d:+.2f} s off its narration")
reveal = {"result_wrong.sql": next(i for i, e in enumerate(L) if "query returns" in e["text"].lower()),
          "result_right.sql": next(i for i, e in enumerate(L) if e["text"].lower().startswith("let's run"))}
def due(e):     # same rule as record_sync.reveal(): "Let's run this. Now..." -> results due at "Now"
    n = len(re.split(r"(?<=[.!?])\s", e["text"], maxsplit=1)[0].split())
    return e["words"][n] if e["text"].lower().startswith("let's run") and len(e.get("words", [])) > n else e["start"]
for k, i in reveal.items():
    if k in M and nt(M[k]) > due(L[i]) + 0.1: bad.append(f"{k}: results appear {nt(M[k]) - due(L[i]):.2f} s after they're due (line {i + 1})")
bad += [f"box '{k}' missing (its overlay would silently vanish)" for k in rec.get("required_boxes", []) if k not in rec["boxes"]]
print("sync gate: " + ("; ".join(bad) if bad else f"{sum(k.startswith('type_') for k in M)} typed lines + results in sync ✓"))
sys.exit(1 if bad else 0)
