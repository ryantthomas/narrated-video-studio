"""Live mic meter (20 s). Bar should reach the middle when you talk normally; never the end (clipping)."""
import math, pathlib, struct, subprocess, sys, time
_mic = pathlib.Path(__file__).with_name("mic.local")  # optional: your mic's PipeWire node name (pw-cli ls Node); gitignored
TARGET = ["--target", _mic.read_text().strip()] if _mic.exists() else []  # default input otherwise
p = subprocess.Popen(["pw-record", *TARGET, "--rate", "48000", "--channels", "1", "--format", "s16", "-"], stdout=subprocess.PIPE)
print("MIC CHECK: talk normally, 10-15 cm from the Yeti's LOGO side. (20 s)\n")
end, peak_hold = time.time() + 20, -90.0
while time.time() < end:
    buf = p.stdout.read(4800 * 2)                      # 0.1 s
    if not buf: break
    s = struct.unpack(f"<{len(buf)//2}h", buf)
    pk = max(abs(x) for x in s) or 1
    db = 20 * math.log10(pk / 32768); peak_hold = max(peak_hold, db)
    n = int(max(0, db + 60) / 60 * 50)
    zone = "CLIP!" if db > -1 else "good" if db > -18 else "quiet" if db > -40 else "silent"
    sys.stdout.write(f"\r[{'#' * n}{'.' * (50 - n)}] {db:6.1f} dB  {zone:6}  (loudest {peak_hold:5.1f})"); sys.stdout.flush()
p.terminate()
print(f"\n\nLoudest: {peak_hold:.1f} dB → " + ("muted or gain at zero: check the red light (solid = live) and the gain knob" if peak_hold < -40 else
      "too quiet: move closer / gain up" if peak_hold < -18 else "CLIPPING: gain down" if peak_hold > -1 else "GOOD level"))
