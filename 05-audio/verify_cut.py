"""Gate: transcribe the assembled narration and compare each line with the script (catches clipped or leftover words).
Usage: .venv/bin/python -I 05-audio/verify_cut.py 05-audio/takes/<chunk>"""
import difflib, json, pathlib, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
base = pathlib.Path(sys.argv[1]); tl = json.loads((base / "timeline.json").read_text())
pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(base / "narration.wav"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, dtype=np.float32); model = WhisperModel("small.en", device="cpu", compute_type="int8")
NUM = re.compile(r"^(\$?\d[\d,.]*|one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|and|fourteen|fifty|forty|forty-two|twenty|eleven|twelve|thirteen|sixty|seventy|eighty|ninety|dollars?)$")
norm = lambda s: [w for w in re.sub(r"[^a-z0-9$ ]", " ", s.lower().replace("-", " ")).split() if not NUM.match(w)]
bad = 0
for e in (x for x in tl["events"] if x["kind"] == "line"):
    a, b = int(e["start"] * 16000), int(e["end"] * 16000)
    segs, _ = model.transcribe(audio[a:b], beam_size=5)
    heard = " ".join(s.text for s in segs)
    r = difflib.SequenceMatcher(None, norm(e["text"]), norm(heard)).ratio()
    ok = r >= 0.85; bad += not ok
    print(f"{'OK ' if ok else 'BAD'} {r:.2f} [{e['idx']:>2}] {heard.strip()[:95]}")
print(f"\n{bad} line(s) flagged"); sys.exit(1 if bad else 0)
