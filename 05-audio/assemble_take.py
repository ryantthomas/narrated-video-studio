"""Build a chunk's narration from the user's take using an edit decision list (EDL).
Usage: .venv/bin/python -I 05-audio/assemble_take.py 02-script/v2/<chunk>.md 05-audio/takes/<chunk>
  needs <chunk>_clean.wav, <chunk>_clean.words.json, <chunk>.edl.json  -> writes <chunk>/narration.wav + timeline.json
EDL: one entry per script narration line: {"groups": [first, last], "cut_after": "word"|null}; groups = pause-separated
word groups (gap > 0.7 s) of the transcript. Takes the chosen span, pads it, joins lines with uniform gaps,
inserts the script's [PAUSE n s] silences, and emits a timeline identical in shape to the temp-voice one."""
import json, pathlib, re, subprocess, sys, wave
root = pathlib.Path(__file__).resolve().parent.parent
script, base = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
words = json.loads((base.parent / f"{base.name}_clean.words.json").read_text())
edl = json.loads((base.parent / f"{base.name}.edl.json").read_text())
groups = [[words[0]]]
for a, b in zip(words, words[1:]):
    (groups.append([b]) if b["s"] - a["e"] > 0.7 else groups[-1].append(b))
RATE, PRE, POST, GAP = 48000, 0.12, 0.22, 0.4
pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(base.parent / f"{base.name}_clean.wav"), "-ac", "1", "-ar", str(RATE),
                      "-f", "s16le", "-"], capture_output=True, check=True).stdout
cut = lambda a, b: pcm[int(a * RATE) * 2: int(b * RATE) * 2]
sil = lambda s: b"\x00\x00" * int(s * RATE)
world = dict(re.findall(r"(\w+): '([^']+)'", (root / "04-visuals/remotion/src/world.ts").read_text()))
out, events, t, li, beat = [], [], 0.0, 0, None
for line in script.read_text().splitlines():
    m = re.match(r"## (?:Beat|Chunk) (\w+) · (.+?) \(", line)
    if m: beat = m[1]; events.append({"kind": "beat", "beat": beat, "title": m[2], "start": 0.0}); continue
    p = re.match(r"\[PAUSE (\d+(?:\.\d+)?) s\]", line)
    if p:
        d = float(p[1]); out.append(sil(d)); events.append({"kind": "pause", "beat": beat, "start": round(t, 3), "end": round(t + d, 3)}); t += d; continue
    v = re.match(r"\[(V|CODE)\] (.+)", line)
    if v: events.append({"kind": "visual" if v[1] == "V" else "code", "beat": beat, "start": round(t, 3), "cue": v[2]}); continue
    if not line.startswith("> "): continue
    e = edl[li]; g0, g1 = groups[e["groups"][0]], groups[e["groups"][1]]
    s0, s1 = g0[0]["s"] - PRE, g1[-1]["e"] + POST
    if e.get("cut_after"):
        w = next(w for w in g1 if w["w"].lower().strip(".,?!") == e["cut_after"])
        nxt = g1[g1.index(w) + 1] if g1.index(w) + 1 < len(g1) else None
        s1 = w["e"] + (min(POST, (nxt["s"] - w["e"]) * 0.6) if nxt else POST)
    seg = cut(max(0, s0), s1); dur = len(seg) / 2 / RATE
    text = re.sub(r"\{\{(\w+)\}\}", lambda m: world[m[1]], re.sub(r"⟦\w+⟧", "", line[2:]).strip())
    out += [seg, sil(GAP)]
    events.append({"kind": "line", "beat": beat, "idx": li, "text": text, "start": round(t, 3), "end": round(t + dur, 3), "src": [round(s0, 2), round(s1, 2)]})
    t += dur + GAP; li += 1
assert li == len(edl), f"script has {li} lines, EDL has {len(edl)}"
base.mkdir(parents=True, exist_ok=True)
with wave.open(str(base / "narration.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(b"".join(out))
(base / "timeline.json").write_text(json.dumps({"duration": round(t, 3), "events": events, "voice": "user"}, indent=1))
print(f"{li} lines, {t:.1f}s -> {base}/narration.wav")
