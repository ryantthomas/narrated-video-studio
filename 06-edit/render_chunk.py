"""Resumable, shot-aligned, parallel chunk render (drafts and finals).
Usage: python3 -I 06-edit/render_chunk.py <composition> <out.mp4> [--scale=1] [--parallel=1] [--redo=9,10]
  draft:  python3 -I 06-edit/render_chunk.py chunk-r9-draft 06-edit/chunks/r9-draft.mp4 --scale=0.5 --parallel=3
  final:  python3 -I 06-edit/render_chunk.py chunk-r9 06-edit/chunks/r9.mp4 --scale=2
- Segments = shots (one narration line each), video-only, saved as they finish; re-running skips finished ones (resume).
- Cache dir is keyed by a fingerprint of remotion/src + remotion/public; any edit -> fresh segments, EXCEPT with
  --redo=N,M: shots not listed are reused from the previous render if their frame range is unchanged (timing-safe).
- --parallel=N renders N shots at once (this laptop idles ~60% CPU in one render). Narration muxed once at the end.
- One render at a time (lock + process-name check, runbook R6b/R9); --timeout=120000 (R8).
"""
import concurrent.futures as cf, hashlib, json, os, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RM = ROOT / "04-visuals" / os.environ.get("REMOTION_DIR", "remotion")   # e.g. REMOTION_DIR=remotion-draft
comp, out = sys.argv[1], (ROOT / sys.argv[2]).resolve()
opts = dict((a[2:].split("=", 1) + [""])[:2] for a in sys.argv[3:] if a.startswith("--"))
scale, par = opts.get("scale", "1"), max(1, int(opts.get("parallel", "1")))
redo = {int(x) for x in opts.get("redo", "").split(",") if x.strip()}
chunk = re.sub(r"^chunk-|-(review|draft)$", "", comp)
ps = subprocess.run(["ps", "-eo", "comm=,args="], capture_output=True, text=True).stdout.splitlines()
if "allow-parallel" not in opts and any(l.split(None, 1)[0] == "node" and "remotion render" in l for l in ps if l.strip()):
    sys.exit("Another `remotion render` is running; not starting (runbook R9).")
if subprocess.run([sys.executable, "-I", str(ROOT / "06-edit/check_sync.py"), chunk]).returncode: sys.exit("sync gate failed: not rendering")
lock = ROOT / f"06-edit/.render.{RM.name}.lock"; lock.write_text(f"{comp} -> {out.name}\n")
try:
    table = subprocess.run(["npx", "remotion", "compositions", "src/index.tsx"], cwd=RM, capture_output=True, text=True).stdout
    row = next((l.split() for l in table.splitlines() if l.split()[:1] == [comp]), None)
    if not row: sys.exit(f"composition {comp} not found")
    fps, total = int(row[1]), int(row[3])
    tl = json.loads((RM / f"src/data/{chunk}-timeline.json").read_text())
    starts = sorted({0} | {round(e["start"] * fps) for e in tl["events"] if e["kind"] == "line" and e["start"] > 0})
    shots = [(i + 1, s, (starts[i + 1] if i + 1 < len(starts) else total) - 1) for i, s in enumerate(starts) if s < total]
    h = hashlib.sha256()
    for f in sorted(list((RM / "src").rglob("*")) + list((RM / "public").rglob("*"))):
        if f.is_file(): h.update(str(f.relative_to(RM)).encode()); h.update(f.read_bytes())
    base = ROOT / "06-edit/.segments"; tag = f"{RM.name}_{comp}_s{scale}"
    seg_dir = base / f"{tag}_{h.hexdigest()[:12]}"; seg_dir.mkdir(parents=True, exist_ok=True)
    prev = sorted((d for d in base.glob(f"{tag}_*") if d != seg_dir), key=lambda d: d.stat().st_mtime)[-1:] if redo else []
    name = lambda n, a, b: seg_dir / f"shot{n:02d}_{a}-{b}.mp4"
    todo = []
    for n, a, b in shots:
        seg = name(n, a, b)
        if seg.exists(): continue
        if redo and n not in redo and prev and (old := prev[0] / seg.name).exists():
            shutil.copy(old, seg); print(f"  shot {n}: reused (unchanged range)", flush=True); continue
        todo.append((n, a, b))
    # memory-aware workers (user: "leave some free memory for other tasks"): always keep >= 4 GB free.
    # measured ~1.2 GB per Remotion worker (Chrome tab + share of renderer/encoder) on this chunk.
    avail_gb = int(next(l for l in open("/proc/meminfo") if l.startswith("MemAvailable")).split()[1]) / 1048576
    # measured (R9 draft): ~0.8 GB base per render process (frame cache capped at 512 MB below) + ~0.6 GB per worker
    by_mem = int(max(0.0, (avail_gb - 4.0) / par - 0.8) / 0.6)
    conc = max(1, min((os.cpu_count() or 8) // par, by_mem))
    print(f"memory: {avail_gb:.1f} GB available -> {conc} worker(s) x {par} parallel (keeps >= 4 GB free)", flush=True)
    def render(job):
        n, a, b = job; seg = name(n, a, b); tmp = seg.with_suffix(".part.mp4")
        r = subprocess.run(["npx", "remotion", "render", "src/index.tsx", comp, str(tmp), f"--frames={a}-{b}", "--muted", "--codec=h264",
                            "--crf=20", f"--scale={scale}", f"--concurrency={conc}", "--timeout=120000", "--offthreadvideo-cache-size-in-bytes=536870912"], cwd=RM, capture_output=True, text=True)
        if r.returncode != 0 or not tmp.exists(): return f"shot {n} FAILED (re-run to resume): {r.stderr[-300:]}"
        tmp.rename(seg); return f"  shot {n} done ({(b - a + 1) / fps:.1f}s)"
    print(f"{comp}: {total} frames @ {fps} fps, {len(shots)} shots, {len(todo)} to render, parallel={par}", flush=True)
    fails = []
    with cf.ThreadPoolExecutor(par) as ex:
        for msg in ex.map(render, todo):
            print(msg, flush=True); fails += [msg] if "FAILED" in msg else []
    if fails: sys.exit("\n".join(fails))
    lst = seg_dir / "list.txt"; lst.write_text("".join(f"file '{name(n, a, b)}'\n" for n, a, b in shots))
    # mix EVERY audio track the chunk uses (segments are rendered muted): narration + typing SFX at the level used in Remotion
    audio = RM / f"public/{chunk}/narration.wav"; typing = RM / f"public/{chunk}/typing.wav"
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(audio)]
    if typing.exists():
        cmd += ["-i", str(typing), "-filter_complex", "[2]volume=0.35[k];[1][k]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    subprocess.run(cmd + ["-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", str(out)], check=True)
    print(f"DONE -> {out.relative_to(ROOT)}")
finally:
    lock.unlink(missing_ok=True)
