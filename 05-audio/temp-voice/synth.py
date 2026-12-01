"""Temp narration (offline Piper TTS). Usage: .venv/bin/python -I 05-audio/temp-voice/synth.py [script.md] [out_dir]
Writes lines/*.wav, narration.wav and timeline.json (start/end of every line, pauses, beats).
The user's real narration later replaces this; Whisper timings then replace timeline.json.
"""
import json, pathlib, re, sys, wave
from piper import PiperVoice

here = pathlib.Path(__file__).resolve().parent
root = here.parent.parent
world = dict(re.findall(r"(\w+): '([^']+)'", (root / "04-visuals/remotion/src/world.ts").read_text()))
voice = PiperVoice.load(str(here / "model/en_US-lessac-medium.onnx"))
RATE = voice.config.sample_rate
LINE_GAP, BEAT_GAP = 0.35, 0.9

# How things should SOUND (screen text keeps the exact form)
SAY = [(r"\bdbt\b", "D B T"), (r"\bDuckDB\b", "Duck D B"), (r"StatsOnStatsOnStats", "Stats on Stats on Stats"),
       (r"\b20260315\b", "2026, 0 3, 15"), (r"\bSQL\b", "sequel"), (r"\bNULL\b", "null"), (r"\bY and N\b", "Y and N"),
       (r"\bQ1\b", "Q 1"), (r"\bQ2\b", "Q 2")]

def spoken(t: str) -> str:
    t = re.sub(r"⟦\w+⟧", "", t)
    t = re.sub(r"\{\{(\w+)\}\}", lambda m: world[m[1]], t)
    for a, b in SAY: t = re.sub(a, b, t)
    return re.sub(r"\s+", " ", t).strip()

script = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / "02-script/script.md"
dest = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else here
dest.mkdir(parents=True, exist_ok=True)
out = dest / "lines"; out.mkdir(exist_ok=True)
for f in out.glob("*.wav"): f.unlink()
events, t, beat, frames_all = [], 0.0, None, []
silence = lambda s: b"\x00\x00" * int(s * RATE)
for line in script.read_text().splitlines():
    m = re.match(r"## (?:Beat|Chunk) (\w+) · (.+?) \(", line)
    if m:
        if beat is not None: frames_all.append(silence(BEAT_GAP)); t += BEAT_GAP
        beat = m[1]; events.append({"kind": "beat", "beat": beat, "title": m[2], "start": round(t, 3)}); continue
    p = re.match(r"\[PAUSE (\d+(?:\.\d+)?) s\]", line)
    if p:
        d = float(p[1]); frames_all.append(silence(d))
        events.append({"kind": "pause", "beat": beat, "start": round(t, 3), "end": round(t + d, 3)}); t += d; continue
    v = re.match(r"\[(V|CODE)\] (.+)", line)
    if v: events.append({"kind": "visual" if v[1] == "V" else "code", "beat": beat, "start": round(t, 3), "cue": v[2]}); continue
    if not line.startswith("> "): continue
    text = re.sub(r"⟦\w+⟧", "", line[2:]).strip()
    text = re.sub(r"\{\{(\w+)\}\}", lambda m: world[m[1]], text)
    idx = sum(1 for e in events if e["kind"] == "line")
    path = out / f"{idx:03d}.wav"
    with wave.open(str(path), "wb") as w: voice.synthesize_wav(spoken(line[2:]), w)
    with wave.open(str(path)) as r: pcm = r.readframes(r.getnframes()); dur = r.getnframes() / r.getframerate()
    frames_all += [pcm, silence(LINE_GAP)]
    events.append({"kind": "line", "beat": beat, "idx": idx, "text": text, "start": round(t, 3), "end": round(t + dur, 3)})
    t += dur + LINE_GAP

with wave.open(str(dest / "narration.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(b"".join(frames_all))
(dest / "timeline.json").write_text(json.dumps({"duration": round(t, 3), "events": events}, indent=1))
n = sum(1 for e in events if e["kind"] == "line")
print(f"{n} lines, narration+pauses = {t / 60:.2f} min ({t:.1f}s)")
for b in dict.fromkeys(e['beat'] for e in events):
    bs = [e for e in events if e["beat"] == b and e["kind"] in ("line", "pause")]
    print(f"  {b:>4}: {bs[0]['start']:7.1f}s → {bs[-1]['end']:7.1f}s")
