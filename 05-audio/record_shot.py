"""Shot-by-shot narration recorder (audible countdown: tick tick tick GO … low beep = stopped) (Blue Yeti via PipeWire). Run in YOUR terminal (it shows a live countdown):
    python3 ~/dimensional-modeling-video/05-audio/record_shot.py r9 1        # record line 1 of chunk r9
Re-run the same command to redo a line (the old take is kept as .prev.wav).
Saves 05-audio/shots/<chunk>/line01.wav (raw) and plays it back. First run also records room tone.
"""
import json, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
_mic = pathlib.Path(__file__).with_name("mic.local")  # optional: your mic's PipeWire node name (pw-cli ls Node); gitignored
TARGET = ["--target", _mic.read_text().strip()] if _mic.exists() else []  # default input otherwise
chunk, n = sys.argv[1], int(sys.argv[2])
world = dict(re.findall(r"(\w+): '([^']+)'", (ROOT / "04-visuals/remotion/src/world.ts").read_text()))
lines = [re.sub(r"\{\{(\w+)\}\}", lambda m: world[m[1]], re.sub(r"⟦\w+⟧", "", l[2:]).strip())
         for l in (ROOT / f"02-script/v2/{chunk}.md").read_text().splitlines() if l.startswith("> ")]
if not 1 <= n <= len(lines): sys.exit(f"line must be 1..{len(lines)}")
text = lines[n - 1]
out = ROOT / "05-audio/shots" / chunk; out.mkdir(parents=True, exist_ok=True)

def record(path, secs):
    subprocess.run(["timeout", "-s", "INT", str(secs), "pw-record", *TARGET, "--rate", "48000",
                    "--channels", "2", "--format", "s24", str(path)], check=False)

def levels(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "astats=metadata=0", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    peak = float(re.findall(r"Peak level dB: (-?[\d.inf]+)", r)[-1])
    return peak

BEEP = ROOT / "05-audio/shots/_beeps"
beep = lambda name: subprocess.run(["pw-play", str(BEEP / f"{name}.wav")], check=False)

def countdown(msg):
    """Audible countdown (works even when nobody sees the terminal): tick, tick, tick, GO."""
    print(msg, flush=True)
    for i in (3, 2, 1):
        print(f"   {i}…", flush=True); beep("tick"); time.sleep(0.65)
    beep("go")

tone = out / "roomtone.wav"
if not tone.exists():
    print("\nFirst, 4 seconds of ROOM TONE. Sit as if recording, and stay completely silent.")
    countdown("Silence in:"); print("   ● recording room tone…", flush=True)
    record(tone, 4); beep("stop"); print("   done.\n"); time.sleep(1.5)

words = len(text.split()); secs = round(words / 2.2 + 2.5)
dest = out / f"line{n:02d}.wav"
if dest.exists(): dest.rename(dest.with_suffix(".prev.wav"))
print("=" * 72); print(f"LINE {n} of {len(lines)}   ({secs} s window, take your time)\n"); print(f"   {text}\n"); print("=" * 72)
countdown("Speak after the countdown:"); print("   ● RECORDING", flush=True)
record(dest, secs); beep("stop")
peak = levels(dest)
verdict = ("CLIPPED: turn the Yeti gain knob DOWN and redo" if peak > -1 else
           "too quiet: move closer (10–15 cm) or turn gain up slightly" if peak < -18 else "level OK")
print(f"\n   peak {peak:.1f} dBFS → {verdict}")
print("   ▶ playing back…", flush=True)
subprocess.run(["pw-play", str(dest)], check=False)
print(f"\nSaved {dest.relative_to(ROOT)}. Happy? Tell Claude 'line {n} done'. Redo? Run the same command again.")
