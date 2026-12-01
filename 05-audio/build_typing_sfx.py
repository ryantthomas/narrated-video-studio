"""Keyboard-sound track from the IDE recorder's keystroke log (user: typing sound effect).
Usage: .venv/bin/python -I 05-audio/build_typing_sfx.py r9  -> 04-visuals/remotion/public/r9/typing.wav
Each keystroke at recording time t maps to narration time T0 + (t - sync0) (the footage is voice-synced 1:1).
Varied samples + small level jitter (seeded); level is set in Remotion (<Audio volume>), kept subtle under the voice."""
import array, json, pathlib, random, subprocess, sys, wave

ROOT = pathlib.Path(__file__).resolve().parent.parent; RATE = 48000
chunk = sys.argv[1]
rec = json.loads((ROOT / f"04-visuals/ide/out/{chunk}.marks.json").read_text())
tl = json.loads((ROOT / f"05-audio/shots/{chunk}/build/timeline.json").read_text())
load = lambda p: array.array("h", subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
                                                 capture_output=True, check=True).stdout)
kdir = ROOT / "05-audio/sfx/keys"
keys = [load(p) for p in sorted(kdir.glob("key*.wav"))]      # the user's own keyboard (05-audio/slice_keys.py)
spaces = [load(p) for p in sorted(kdir.glob("space*.wav"))]; enters = [load(p) for p in sorted(kdir.glob("enter*.wav"))]
# anchor = start of the first line that types code, in the CURRENT narration (earlier lines may have been re-recorded)
L = [e for e in tl["events"] if e["kind"] == "line"]; T0_now = L[rec.get("first_line", 5)]["start"]
out = array.array("h", [0] * int((tl["duration"] + 1) * RATE)); rnd = random.Random(chunk)
for t_rec, kind in rec["keys"]:
    T = T0_now + (t_rec - rec["marks"]["sync0"]); i0 = int(T * RATE)
    pool = spaces if kind == "space" else enters if kind == "enter" else keys
    smp = rnd.choice(pool)
    g = rnd.uniform(0.7, 1.0)
    for j, v in enumerate(smp):
        k = i0 + j
        if 0 <= k < len(out): out[k] = max(-32768, min(32767, out[k] + int(v * g)))
dest = ROOT / f"04-visuals/remotion/public/{chunk}/typing.wav"
with wave.open(str(dest), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(out.tobytes())
print(f"{len(rec['keys'])} keystrokes -> {dest.relative_to(ROOT)}")
