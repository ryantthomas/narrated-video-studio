"""Leak gate: fails if any file git would publish (tracked + staged) contains a local path, the username,
a word from .git/info/leak-words (e.g. your private email; also checked on every commit's author), a hardware serial, or is a private input/output kind of file (sources/, takes, media).
Runs as the pre-commit and pre-push hook (python3 -I tools/leak_gate.py --install sets them up)."""
import getpass, os, pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout
if "--install" in sys.argv:
    for h in ("pre-commit", "pre-push"):
        f = ROOT / ".git/hooks" / h; f.write_text("#!/bin/sh\nexec python3 -I tools/leak_gate.py\n"); f.chmod(0o755)
    sys.exit(print("leak gate installed as pre-commit + pre-push hooks"))
# extra private words (emails, real names, device ids), one per line, kept OUTSIDE the repo content:
words = ROOT / ".git/info/leak-words"
private = [w.strip() for w in words.read_text().splitlines() if w.strip()] if words.exists() else []
# the local username (skipped in CI, where the login is the runner's: it has no private meaning there)
me = [] if os.environ.get("CI") else [(rf"\b{re.escape(getpass.getuser())}\b", re.I)]
BAD = [(r"/home/\w", 0), *me, *[(re.escape(w), re.I) for w in private], (r"\d{3}_\d{4}_\d{2}_\d{2}_\d{5}", 0), (r"skl_hda", 0)]
MEDIA = re.compile(r"\.(mp4|m4a|webm|duckdb)$|^(?!05-audio/shots/_beeps/|05-audio/sfx/keys_synth/).*\.wav$|^sources/|^05-audio/(shots/(?!_beeps/)|takes/|sfx/keys/|sfx/keys_raw/)")
files = sorted(set(git("ls-files", "-z").split("\0")) - {""})
leaks = [f"{f}: private input/output kind of file" for f in files if MEDIA.search(f)]
for f in files:
    p = ROOT / f
    if not p.is_file() or p.suffix in {".wav", ".png", ".woff2"} or f.endswith("package-lock.json") or f == "tools/leak_gate.py": continue
    for i, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
        rules = [r for r in BAD if r not in me] if f == "LICENSE" else BAD   # LICENSE names the author on purpose (user 2026-12-01)
        if any(re.search(b, line, fl) for b, fl in rules): leaks.append(f"{f}:{i}: {line.strip()[:110]}")
for sha, who in (l.split(" ", 1) for l in git("log", "--all", "--format=%h %ae %ce").splitlines()):
    if any(w.lower() in who.lower() for w in private): leaks.append(f"commit {sha}: author/committer email {who} is private")
if leaks: sys.exit("LEAK GATE FAILED (nothing committed/pushed):\n" + "\n".join(leaks))
print(f"leak gate: {len(files)} tracked files clean ✓")
