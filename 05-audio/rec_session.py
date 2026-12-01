"""Interactive narration session (Blue Yeti). Opened in a window by:
   05-audio/rec r9            -> only the lines that still need a take (user: "it made me skip through all the ones I'd recorded")
   05-audio/rec r9 5          -> just line 5 (re-record)      05-audio/rec r9 5,7,12 -> those lines      05-audio/rec r9 all -> every line
Keys:  Enter = start / stop recording · after a take: Enter = keep & next · r = redo · p = play again
       e = edit this line's wording (saved into the script) · t = record room tone (4 s, stay silent) · q = quit
Live meter is always on: it should reach "good" when you talk. Saves 05-audio/shots/<chunk>/lineNN.wav.
"""
import math, pathlib, re, readline, select, struct, subprocess, sys, termios, time, tty, wave

ROOT = pathlib.Path(__file__).resolve().parent.parent
_mic = pathlib.Path(__file__).with_name("mic.local")  # optional: your mic's PipeWire node name (pw-cli ls Node); gitignored
TARGET = ["--target", _mic.read_text().strip()] if _mic.exists() else []  # default input otherwise
RATE = 48000; FRAME = RATE // 20  # 50 ms
chunk = sys.argv[1]; pick = sys.argv[2] if len(sys.argv) > 2 else ""
script = ROOT / f"02-script/v2/{chunk}.md"
world = dict(re.findall(r"(\w+): '([^']+)'", (ROOT / "04-visuals/remotion/src/world.ts").read_text()))
out = ROOT / "05-audio/shots" / chunk; out.mkdir(parents=True, exist_ok=True)

def narration():
    return [l for l in script.read_text().splitlines() if l.startswith("> ")]
def cues_for(idx):
    """Visual cues + exact SQL that accompany narration line idx (cue lines sit just BEFORE their narration line)."""
    vis, sql, n = [], [], -1
    for l in script.read_text().splitlines():
        if l.startswith("> "):
            n += 1
            if n == idx: return vis, sql
            vis, sql = [], []
        elif l.startswith("[SQL] "): sql.append(l[6:])
        elif l.startswith(("[V] ", "[CODE] ", "[PAUSE")): vis.append(l)
    return vis, sql
def spoken(raw):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: world[m[1]], re.sub(r"⟦\w+⟧", "", raw[2:]).strip())
def popup_edit(idx, text):
    """Friendly edit: a pop-up window with just this line, pre-filled (OK saves into the script; Cancel keeps it)."""
    r = subprocess.run(["zenity", "--entry", "--title", f"Edit line {idx + 1}", "--width", "1100",
                        "--text", "Edit the wording, then OK (Cancel = keep as is):", "--entry-text", text], capture_output=True, text=True)
    new = r.stdout.strip()
    if r.returncode == 0 and new and new != text: save_edit(idx, new); print("\n   ✓ saved your new wording into the script"); return True
    print("\n   (no change)"); return False
def save_edit(idx, new_text):
    """Write edited wording back into the script, keeping the claim tags and re-inserting placeholders."""
    lines = script.read_text().splitlines(); raws = [i for i, l in enumerate(lines) if l.startswith("> ")]
    i = raws[idx]; tags = " ".join(re.findall(r"⟦\w+⟧", lines[i]))
    for k, v in world.items(): new_text = re.sub(r"\b" + re.escape(v) + r"\b", "{{" + k + "}}", new_text)  # whole words, exact case
    lines[i] = f"> {new_text.strip()} {tags}"; script.write_text("\n".join(lines) + "\n")

mic = subprocess.Popen(["pw-record", *TARGET, "--rate", str(RATE), "--channels", "1", "--format", "s16", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
def read_frame():
    buf = mic.stdout.read(FRAME * 2); s = struct.unpack(f"<{len(buf)//2}h", buf)
    return buf, 20 * math.log10((max(abs(x) for x in s) or 1) / 32768)
def meter(db, tag):
    n = int(max(0, db + 60) / 60 * 40)
    zone = "CLIP!" if db > -1 else "good" if db > -20 else "quiet" if db > -40 else "silent"
    sys.stdout.write(f"\r  {tag:12} [{'#' * n}{'.' * (40 - n)}] {db:6.1f} dB {zone:6}"); sys.stdout.flush()
def key():
    return sys.stdin.read(1) if select.select([sys.stdin], [], [], 0)[0] else None
def write_wav(path, frames):
    with wave.open(str(path), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(b"".join(frames))
def play(path): subprocess.run(["pw-play", str(path)], check=False)   # default output (computer speakers)

old = termios.tcgetattr(sys.stdin)
try:
    n_lines = len(narration())
    queue = (list(range(1, n_lines + 1)) if pick == "all" else
             [int(x) for x in pick.split(",") if x.strip()] if pick else
             [i for i in range(1, n_lines + 1) if not (out / f"line{i:02d}.wav").exists()])
    if not queue: print(f"\nEvery line of {chunk} already has a take. To redo one: 05-audio/rec {chunk} <line number>")
    print(f"\n{len(queue)} line(s) to record: {', '.join(map(str, queue))}")
    pos = 0
    while True:
        raws = narration()
        if pos >= len(queue): print(f"\n\nDone: {len(queue)} line(s) recorded. Tell Claude 'done recording {chunk}'."); break
        line_no = queue[pos]
        text = spoken(raws[line_no - 1]); dest = out / f"line{line_no:02d}.wav"
        vis, sql = cues_for(line_no - 1)
        print("\n" + "=" * 76 + f"\n LINE {line_no} of {len(raws)}   ·   {pos + 1} of {len(queue)} to record" + ("   (has a take: Enter re-records)" if dest.exists() else ""))
        if line_no > 1: print(f"\n \033[2mJUST BEFORE (for flow): {spoken(raws[line_no - 2])}\033[0m")
        if vis: print("\n ON SCREEN:"); [print("   · " + v.split("] ", 1)[1]) for v in vis]
        if sql: print("\n CODE THAT TYPES OUT WHILE YOU SAY THIS:"); [print("   │ " + q) for q in sql]
        print(f"\n SAY:\n   \033[1m{text}\033[0m\n\n Enter = start · E = edit wording (pop-up) · N = skip · T = room tone · Q = quit\n" + "=" * 76)
        tty.setcbreak(sys.stdin); termios.tcflush(sys.stdin, termios.TCIFLUSH)
        k, heard = None, False
        while k is None:                                   # standby: live meter
            _, db = read_frame(); heard = heard or db > -45
            meter(db, "standby" if heard else "MIC SILENT?"); k = key()
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old)
        if k == "q": break
        if k == "n": pos += 1; continue
        if k == "e":
            popup_edit(line_no - 1, text)
            continue
        if k == "t":
            print("\n   Room tone: stay completely silent for 4 s…"); frames = []
            for _ in range(80): b, db = read_frame(); frames.append(b); meter(db, "ROOM TONE")
            write_wav(out / "roomtone.wav", frames); print("\n   ✓ room tone saved"); continue
        if k not in ("\n", "\r"): continue
        # record until Enter
        tty.setcbreak(sys.stdin); frames, loud = [], -90.0
        while True:
            b, db = read_frame(); frames.append(b); loud = max(loud, db); meter(db, "● REC")
            if key() in ("\n", "\r"): break
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old)
        if dest.exists(): dest.rename(dest.with_suffix(".prev.wav"))
        frames = frames[3:-5] if len(frames) > 12 else frames   # drop ~0.15 s after Enter and ~0.25 s before Enter: no key clicks in takes
        write_wav(dest, frames)
        if loud < -50:
            print(f"\n\n   ⚠  That take was SILENT ({loud:.0f} dB). The Yeti is muted or unplugged:")
            print("      press the Yeti's red mute button (the light must be SOLID red, not blinking), then press Enter to record again.")
            continue
        verdict = "⚠ CLIPPED: turn the gain knob down" if loud > -1 else "⚠ a bit quiet: move closer" if loud < -20 else "✓ level good"
        print(f"\n\n   {verdict}  (loudest {loud:.1f} dB)")
        print("\n   ┌──────────────────────────────────────────────────────┐")
        print("   │  Enter = KEEP it, next line     R = record AGAIN       │")
        print("   │  P = play it (again)            E = edit wording (pop-up)        │")
        print("   │  Q = quit          (any key stops playback instantly)   │")
        print("   └──────────────────────────────────────────────────────┘")
        print("   ▶ playing your take…  (press R right away if you know it was a flub)")
        tty.setcbreak(sys.stdin); termios.tcflush(sys.stdin, termios.TCIFLUSH)
        player = subprocess.Popen(["pw-play", str(dest)])
        while True:
            ans = sys.stdin.read(1).lower()
            if player.poll() is None: player.terminate()
            if ans == "p": print("   ▶ playing…"); player = subprocess.Popen(["pw-play", str(dest)]); continue
            if ans in ("\n", "\r", "r", "q", "e"): break
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old)
        if ans == "q": break
        if ans == "r": print("   ↺ again: press Enter to start recording"); continue
        if ans == "e":
            popup_edit(line_no - 1, text)
            continue
        print("   ✓ kept")
        pos += 1
finally:
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old); mic.terminate()
