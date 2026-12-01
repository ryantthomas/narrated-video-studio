"""Slice recorded keyboard rounds into a sample library: 05-audio/sfx/keys_raw/{typing,space,enter}.wav ->
05-audio/sfx/keys/{key,space,enter}NN.wav. Onset = a >= 8 dB step between consecutive 5 ms windows, > floor + 15 dB, >= 70 ms apart; clip = 5 ms pre-roll +
85 ms (key down+up), 25 ms fade-out; clips overlapping the next keystroke are skipped; loudness matched (RMS)."""
import array, math, pathlib, shutil, subprocess, wave
ROOT = pathlib.Path(__file__).resolve().parent.parent; RAW = ROOT / "05-audio/sfx/keys_raw"; OUT = ROOT / "05-audio/sfx/keys"
R = 48000; W = int(0.005 * R); PRE, LEN, FADE = int(0.005 * R), int(0.085 * R), int(0.025 * R)
def load(p): return array.array("h", subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-ac", "1", "-ar", str(R), "-f", "s16le", "-"], capture_output=True, check=True).stdout)
def rms(a): return math.sqrt(sum(x * x for x in a) / max(1, len(a)))
db = lambda v: 20 * math.log10(max(1.0, v) / 32768)
synth = ROOT / "05-audio/sfx/keys_synth"
if not synth.exists(): shutil.copytree(OUT, synth)          # keep the old synthesized set as a fallback
for f in OUT.glob("*.wav"): f.unlink()
summary = {}
for name, prefix, cap in (("typing", "key", 40), ("space", "space", 12), ("enter", "enter", 10)):
    a = load(RAW / f"{name}.wav"); lv = [db(rms(a[i:i + W])) for i in range(0, len(a) - W, W)]
    floor = sorted(lv)[len(lv) // 5]; onsets, last = [], -10 ** 9
    for k in range(4, len(lv)):
        if lv[k] - lv[k - 1] >= 8 and lv[k] > floor + 15 and (k - last) * W > int(0.07 * R):   # sharp rise (continuous typing has decay before each key)
            onsets.append(k * W); last = k
    clips = []
    for i, o in enumerate(onsets):
        nxt = onsets[i + 1] if i + 1 < len(onsets) else len(a)
        if nxt - o < LEN: continue                          # overlaps the next keystroke
        c = a[max(0, o - PRE): o - PRE + LEN + PRE]
        if len(c) < LEN: continue
        clips.append(array.array("h", c))
    target = sorted(rms(c) for c in clips)[len(clips) // 2] if clips else 1
    clips = sorted(clips, key=lambda c: abs(db(rms(c)) - db(target)))[:cap]    # most typical first
    for j, c in enumerate(clips, 1):
        g = target / max(1.0, rms(c))
        c = array.array("h", (max(-32768, min(32767, int(v * g * (min(1.0, (len(c) - i) / FADE)) * min(1.0, i / 48)))) for i, v in enumerate(c)))
        with wave.open(str(OUT / f"{prefix}{j:02d}.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(c.tobytes())
    summary[name] = (len(onsets), len(clips))
print({k: f"{v[0]} keystrokes found, {v[1]} clean samples kept" for k, v in summary.items()})
