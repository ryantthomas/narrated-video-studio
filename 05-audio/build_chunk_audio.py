"""Build a chunk's narration + timeline from shot-by-shot takes (falls back to temp voice for unrecorded lines).
Usage: .venv/bin/python -I 05-audio/build_chunk_audio.py <chunk>
Reads 05-audio/shots/<chunk>/lineNN.wav (+ roomtone.wav). Writes 05-audio/shots/<chunk>/build/{narration.wav,timeline.json}.
Voice chain (user A/B 2026-11-11, "B"): HPF 70 → DeepFilterNet 80% blend → 2:1 comp → per-line loudness -16 LUFS;
room tone gets the same HPF+DeepFilterNet so gaps match the voice. Editing rules (runbook V7): trim silence at take edges (keep 0.2 s);
gaps filled with the take's own ROOM TONE (never digital silence); 20 ms fades at every edit; loudness -14 LUFS at the end.
"""
import json, math, pathlib, re, subprocess, sys, wave, array

ROOT = pathlib.Path(__file__).resolve().parent.parent
chunk = sys.argv[1]; RATE = 48000; GAP = 0.06;  # with 0.10 s head + 0.15 s tail ≈ 0.3 s between sentences (user: flow, no dead air)
_unused_gap_note = 0; FADE = int(0.02 * RATE); XF = int(0.04 * RATE)  # 40 ms equal-power crossfades
shots = ROOT / "05-audio/shots" / chunk; build = shots / "build"; build.mkdir(parents=True, exist_ok=True)
script = ROOT / f"02-script/v2/{chunk}.md"
world = dict(re.findall(r"(\w+): '([^']+)'", (ROOT / "04-visuals/remotion/src/world.ts").read_text()))

def pcm(path, af="anull"):
    return array.array("h", subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-af", af, "-ac", "1", "-ar", str(RATE),
                                             "-f", "s16le", "-"], capture_output=True, check=True).stdout)
def fade(a):
    for i in range(min(FADE, len(a) // 2)):
        g = i / FADE; a[i] = int(a[i] * g); a[-1 - i] = int(a[-1 - i] * g)
    return a
TRIM = "highpass=f=70,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.2,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.25,areverse"
ENH = shots / "enh"; ENH.mkdir(exist_ok=True)
DF = ROOT / ".venv-audio/bin/deepFilter"
def enhance(src, name, voice=True):
    """HPF -> DeepFilterNet (80/20 blend) [-> 2:1 comp -> -16 LUFS for voice]. Cached per take (redo = new mtime)."""
    out_f = ENH / f"{name}_enh.wav"
    if out_f.exists() and out_f.stat().st_mtime > src.stat().st_mtime: return out_f
    hpf = ENH / f"{name}_hpf.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-af", "highpass=f=70", "-ac", "1", "-ar", str(RATE), "-c:a", "pcm_s16le", str(hpf)], check=True)
    subprocess.run([str(DF), str(hpf), "-o", str(ENH)], check=True, capture_output=True)
    tail = ",acompressor=threshold=-24dB:ratio=2:attack=10:release=200:knee=6,loudnorm=I=-16:TP=-1.5:LRA=7" if voice else ""
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(ENH / f"{name}_hpf_DeepFilterNet3.wav"), "-i", str(hpf), "-filter_complex",
                    f"[0]aresample={RATE}[a];[1]aresample={RATE}[b];[a][b]amix=inputs=2:weights='0.8 0.2':normalize=0{tail}", "-ar", str(RATE), str(out_f)], check=True)
    return out_f
tone = pcm(enhance(shots / "roomtone.wav", "roomtone", voice=False)) if (shots / "roomtone.wav").exists() else array.array("h", [0] * RATE)
_tl = math.sqrt(sum(x * x for x in tone) / max(1, len(tone))) if tone else 0
if _tl < 2: print("WARNING: session roomtone.wav is digital silence (mic muted when recorded?). Using room tone from each take instead.")
import math
def xappend(out, seg):
    """Append seg to out with an equal-power crossfade: background never drops out (invisible edits)."""
    n = min(XF, len(out), len(seg))
    if n == 0: out.extend(seg); return out
    base = len(out) - n
    for i in range(n):
        t = (i + 0.5) / n; a, b = math.cos(t * math.pi / 2), math.sin(t * math.pi / 2)
        out[base + i] = max(-32768, min(32767, int(out[base + i] * a + seg[i] * b)))
    out.extend(seg[n:]); return out
def tone_from_take(full):
    """Room tone from the take itself: the longest quiet stretch (>=0.25 s) of the ENHANCED take, so its level and
    character match the voice exactly (same mic, same chain). Falls back to the session room tone."""
    W = int(0.05 * RATE); lv = [level(full[i:i + W]) for i in range(0, len(full) - W, W)]
    if not lv: return None
    thr = sorted(lv)[len(lv) // 10] * 2.0          # within ~6 dB of the quietest windows
    best, run = (0, 0), 0
    for i, v in enumerate(lv):
        run = run + 1 if v <= thr else 0
        if run > best[1]: best = (i - run + 1, run)
    if best[1] * W < int(0.25 * RATE): return None
    return array.array("h", full[best[0] * W + W // 2: (best[0] + best[1]) * W - W // 2])
def level(a):
    return math.sqrt(sum(x * x for x in a) / max(1, len(a))) if a else 0.0
def roomtone(secs, match=None, src=None):
    """Room tone of exactly `secs`, looped with crossfaded seams (no clicks), scaled to `match` (RMS of the
    neighbouring takes' own background) so the background never steps at an edit."""
    core = src if src else (tone[int(0.3 * RATE): -int(0.3 * RATE)] if len(tone) > RATE else tone)
    if match and not src:
        g = match / max(1.0, level(core)); core = array.array("h", (max(-32768, min(32767, int(x * g))) for x in core))
    out = array.array("h", core[:int(secs * RATE) + XF])
    while len(out) < int(secs * RATE) + XF: xappend(out, array.array("h", core))
    return out[:int(secs * RATE) + XF]

# speech-aware trim: cut each take to [first word - 0.10 s, last word + 0.15 s] using Whisper word times (cached).
# Loudness-based trimming kept the Enter-key clicks at take edges (user heard "a click between each clip").
_whisper = None
CUT = []
def speech_span(take):
    cache = ENH / f"{take.stem}.words.json"
    if cache.exists() and cache.stat().st_mtime > take.stat().st_mtime:
        w = json.loads(cache.read_text())
    else:
        global _whisper
        import numpy as np
        from faster_whisper import WhisperModel
        _whisper = _whisper or WhisperModel("small.en", device="cpu", compute_type="int8")
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(take), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        segs, _ = _whisper.transcribe(np.frombuffer(raw, dtype=np.float32), word_timestamps=True, beam_size=5)
        w = [[x.start, x.end] for sg in segs for x in sg.words]
        cache.write_text(json.dumps(w))
    if not w: return None
    # Whisper pins the first word to 0.00 s when a take has no leading silence (unreliable). Cross-check with the
    # audio: voice onset/offset = first/last 50 ms window louder than -28 dBFS. Never keep the keypress zones
    # (first 0.15 s / last 0.30 s of the raw take).
    raw16 = array.array("h", subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(take), "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
                                           capture_output=True, check=True).stdout)
    Wn = int(0.05 * RATE); dur = len(raw16) / RATE
    loud = [i * 0.05 for i in range(len(raw16) // Wn) if 20 * math.log10(max(1, level(raw16[i * Wn:(i + 1) * Wn])) / 32768) > -28]
    first = w[0][0] if w[0][0] >= 0.15 or not loud else max(w[0][0], loud[0])
    last = max(w[-1][1], loud[-1] + 0.05) if loud else w[-1][1]
    # Whisper ends a word before its soft tail ("dollar-s", "dimension-s" ran ~0.6 s past it and got cut: user, R9 v3).
    # Extend to where the voice really decays: last 20 ms window > floor + 15 dB (HPF 120 Hz), within 1.0 s after / 0.25 s before.
    hp = array.array("h", subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(take), "-af", "highpass=f=120", "-ac", "1", "-ar", str(RATE),
                                          "-f", "s16le", "-"], capture_output=True, check=True).stdout)
    W2 = int(0.02 * RATE); db = [20 * math.log10(max(1, level(hp[i:i + W2])) / 32768) for i in range(0, len(hp) - W2, W2)]
    thr = sorted(db)[len(db) // 10] + 15
    k = int(last / 0.02)
    while k + 1 < len(db) and (k + 1) * 0.02 < last + 1.0 and max(db[k + 1:k + 6]) > thr: k += 1
    last = max(last, (k + 1) * 0.02)
    k = int(first / 0.02)
    while k - 1 >= 0 and (k - 1) * 0.02 > first - 0.25 and max(db[max(0, k - 5):k]) > thr: k -= 1
    first = min(first, k * 0.02)
    # gate: voice still sounding at a hard cap (take stopped mid-word) = a cut the user will hear -> fail the build
    cap_out, cap_in = int((dur - 0.30) / 0.02), int(0.15 / 0.02)
    if last + 0.10 > dur - 0.30 and max(db[max(0, cap_out - 2):cap_out + 1]) > thr: CUT.append(f"{take.stem}: voice cut at the END (re-record)")
    if first - 0.10 < 0.15 and max(db[cap_in:cap_in + 3]) > thr and first < 0.3: CUT.append(f"{take.stem}: voice cut at the START (re-record)")
    return (max(first - 0.10, 0.15), min(last + 0.10, dur - 0.30))

# temp-voice fallback lines (Piper) for anything not recorded yet
temp_tl = ROOT / f"05-audio/temp-voice/{chunk}/timeline.json"
subprocess.run([str(ROOT / ".venv/bin/python"), "-I", str(ROOT / "05-audio/temp-voice/synth.py"), str(script), str(temp_tl.parent)],
               check=True, capture_output=True)
out, events, t, idx, beat, seams, prev_bg, last_tone = array.array("h"), [], 0.0, 0, None, [], None, None
for line in script.read_text().splitlines():
    m = re.match(r"## (?:Beat|Chunk) (\w+) · (.+?) \(", line)
    if m: beat = m[1]; events.append({"kind": "beat", "beat": beat, "title": m[2], "start": 0.0}); continue
    p = re.match(r"\[PAUSE (\d+(?:\.\d+)?) s\]", line)
    if p:
        d = float(p[1]); xappend(out, roomtone(d, None, last_tone)); t -= XF / RATE; events.append({"kind": "pause", "beat": beat, "start": round(t, 3), "end": round(t + d, 3)}); t += d; continue
    v = re.match(r"\[(V|CODE)\] (.+)", line)
    if v: events.append({"kind": "visual" if v[1] == "V" else "code", "beat": beat, "start": round(t, 3), "cue": v[2]}); continue
    if not line.startswith("> "): continue
    take = shots / f"line{idx + 1:02d}.wav"
    if take.exists():
        span = speech_span(take)
        a = pcm(enhance(take, take.stem), f"atrim=start={span[0]:.3f}:end={span[1]:.3f},asetpts=PTS-STARTPTS" if span else TRIM)
    else:
        a = pcm(temp_tl.parent / "lines" / f"{idx:03d}.wav")
    dur = len(a) / RATE
    text = re.sub(r"\{\{(\w+)\}\}", lambda m: world[m[1]], re.sub(r"⟦\w+⟧", "", line[2:]).strip())
    own = tone_from_take(pcm(enhance(take, take.stem))) if take.exists() else None   # room tone from this very take
    own = own or last_tone; last_tone = own or last_tone
    edge_in = level(a[:int(0.12 * RATE)]) if take.exists() else None      # take's own background at its edges
    edge_out = level(a[-int(0.15 * RATE):]) if take.exists() else None
    if not out: out.extend(roomtone(0.15, edge_in, own))
    elif edge_in and prev_bg is None: pass
    start_t = len(out) / RATE - XF / RATE
    xappend(out, a); xappend(out, roomtone(GAP, edge_out, own)); prev_bg = edge_out
    if take.exists():                                      # gate user-voice joins against this take's own room floor
        bg = 20 * math.log10(max(1.0, level(own)) / 32768) if own else -70.0
        seams.extend([(start_t, bg), (start_t + len(a) / RATE - XF / RATE, bg)])
    t = start_t
    ev = {"kind": "line", "beat": beat, "idx": idx, "text": text, "start": round(t, 3), "end": round(t + dur, 3),
          "voice": "user" if take.exists() else "temp"}
    if take.exists() and span:   # word onsets on the chunk timeline (Whisper), e.g. to time a reveal to "Now it's $114"
        ev["words"] = [round(t + max(0.0, ws - span[0]), 3) for ws, _ in json.loads((ENH / f"{take.stem}.words.json").read_text())]
    events.append(ev)
    t = len(out) / RATE; idx += 1
raw = build / "narration_raw.wav"
with wave.open(str(raw), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(out.tobytes())
# TWO-pass loudnorm (linear gain): one pass undershot to -17 LUFS (audit R9 v3); YouTube never turns quiet uploads up
_m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                    capture_output=True, text=True).stderr
_m = json.loads(_m[_m.rindex("{"):_m.rindex("}") + 1])
_g = -14.0 - float(_m["input_i"])     # exact gain to -14, then a look-ahead limiter catches the few peaks (linear loudnorm refuses to clip)
def _lufs(f):
    e = subprocess.run(["ffmpeg", "-nostats", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(e[e.rindex("I:"):].split()[1])
for _ in range(4):   # the limiter eats part of the gain on peaky speech: re-measure and top up until within 0.3 LU
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(raw), "-af", f"volume={_g:.2f}dB,alimiter=limit=0.79:attack=5:release=60:level=disabled",
                    "-ar", str(RATE), str(build / "narration.wav")], check=True)
    _d = -14.0 - _lufs(build / "narration.wav")
    if abs(_d) < 0.3: break
    _g += _d
_li = subprocess.run(["ffmpeg", "-nostats", "-i", str(build / "narration.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
_li = float(_li[_li.rindex("I:"):].split()[1])
print(f"loudness: {_li:.1f} LUFS (target -14)")
if abs(_li + 14) > 1: sys.exit("loudness gate: narration is not within 1 LU of -14 LUFS")
(build / "timeline.json").write_text(json.dumps({"duration": round(t, 3), "events": events}, indent=1))
rec = sum(1 for e in events if e.get("voice") == "user")
print(f"{idx} lines ({rec} recorded by user, {idx - rec} temp), {t:.1f}s -> {build}")

# --- seam gates ---
def rms(a): return 20 * math.log10(max(1, math.sqrt(sum(x * x for x in a) / max(1, len(a)))) / 32768)
W = int(0.01 * RATE); bad = []
for sm, bg in seams:
    # a real dropout = the level falls clearly BELOW the room's own background (a hole); speech fades are fine
    c = int(sm * RATE)
    wins = [rms(out[c + k * W: c + (k + 1) * W]) for k in range(-6, 7) if 0 <= c + k * W and c + (k + 1) * W <= len(out)]
    if wins and min(wins) < bg - 10: bad.append(round(sm, 2))
print(f"seam check (your recorded lines): {len(seams)} joins, {len(bad)} with a dropout/jump" + (f" at {bad}" if bad else " ✓"))
W5 = int(0.05 * RATE)
dead = [round(i / RATE, 2) for i in range(0, len(out) - W5, W5) if rms(out[i:i + W5]) < -75]
print("dead-silence scan: " + (f"{len(dead)} dead 50 ms windows, first at {dead[:5]}" if dead else "none ✓"))
print("cut-word gate: " + ("; ".join(CUT) if CUT else "no line cut mid-word ✓"))
if bad or dead or CUT: sys.exit(1)
