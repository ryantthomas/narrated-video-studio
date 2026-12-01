"""Render ONE shot (one narration line) of a chunk for review. Usage: python3 -I 06-edit/render_shot.py r9 1
Frame range = [this line's start (0 for line 1) , next line's start) so no neighbouring line's audio (e.g. temp voice) leaks in.
Checks: real exit code, file exists. Output: 06-edit/chunks/<chunk>-shotNN.mp4"""
import json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; FPS = 30
chunk, n = sys.argv[1], int(sys.argv[2])
tl = json.loads((ROOT / f"04-visuals/remotion/src/data/{chunk}-timeline.json").read_text())
ev = tl["events"]; lines = [e for e in ev if e["kind"] == "line"]
cur = lines[n - 1]
start = 0 if n == 1 else cur["start"]
nxt = [e["start"] for e in ev if e["kind"] in ("line", "pause") and e["start"] > cur["end"]]
end = (min(nxt) if nxt else tl["duration"]) - 1 / FPS          # stop before ANY next audio event
f0, f1 = int(start * FPS), int(end * FPS)
out = ROOT / f"06-edit/chunks/{chunk}-shot{n:02d}.mp4"
r = subprocess.run(["npx", "remotion", "render", "src/index.tsx", f"chunk-{chunk}", str(out), f"--frames={f0}-{f1}", "--codec=h264", "--crf=18"],
                   cwd=ROOT / "04-visuals/remotion", capture_output=True, text=True)
if r.returncode != 0 or not out.exists(): sys.exit("RENDER FAILED:\n" + r.stderr[-1500:])
print(f"shot {n}: frames {f0}-{f1} ({(f1 - f0 + 1) / FPS:.1f}s) -> {out.relative_to(ROOT)}")
