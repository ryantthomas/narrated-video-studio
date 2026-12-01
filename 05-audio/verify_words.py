"""Word gate: re-transcribe every line of the BUILT narration and compare first/last words + overall match to the script.
Usage: .venv/bin/python -I 05-audio/verify_words.py <chunk>   (catches clipped words the trim/seams introduce; user R9 v3)."""
import json, re, subprocess, sys, difflib, numpy as np
C = sys.argv[1]; bad = 0
from faster_whisper import WhisperModel
tl = json.load(open(f'05-audio/shots/{C}/build/timeline.json'))
raw = subprocess.run(["ffmpeg","-loglevel","error","-i",f"05-audio/shots/{C}/build/narration.wav","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout
a = np.frombuffer(raw, dtype=np.float32); m = WhisperModel("small.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("$", " ")).split()
for e in tl["events"]:
    if e["kind"] != "line": continue
    seg = a[int(e["start"]*16000):int(e["end"]*16000)]
    heard = " ".join(s.text for s in m.transcribe(seg, beam_size=5, language="en")[0])
    A, B = norm(e["text"]), norm(heard)
    sm = difflib.SequenceMatcher(None, A, B); r = sm.ratio()
    edge = A[:1] != B[:1] or A[-1:] != B[-1:]
    bad += edge
    if r < 0.85 or edge: print(f"line {e['idx']+1} ratio {r:.2f} | script: {' '.join(A[:3])} … {' '.join(A[-3:])} | heard: {' '.join(B[:3])} … {' '.join(B[-3:])}")
print("word gate: " + (f"{bad} line(s) with a clipped first/last word" if bad else "every line starts and ends on its scripted word ✓")); sys.exit(1 if bad else 0)
