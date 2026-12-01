"""Clean reading copy for the narrator. Usage: python3 -I 05-audio/make_reading.py 02-script/v2/<chunk>.md
Writes 05-audio/reading/<chunk>.txt: narration only, numbered, placeholders filled, no tags or cues."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1]); chunk = src.stem
world = dict(re.findall(r"(\w+): '([^']+)'", (root / "04-visuals/remotion/src/world.ts").read_text()))
title = next((m[1] for m in re.finditer(r"^## Chunk \w+ · (.+?) \(", src.read_text(), re.M)), chunk)
out, n = [f"READING COPY · {chunk.upper()} · {title}", "",
          "Pause ~1.5 s between numbered lines. Flub? Pause, then re-read the whole line.",
          "Save as: 05-audio/takes/" + f"{chunk}.wav", "", "-" * 60, ""], 0
for line in src.read_text().splitlines():
    if line.startswith("[PAUSE"):
        out.append("        (just keep going; the edit adds the 'pause and predict' silence here)\n"); continue
    if not line.startswith("> "): continue
    t = re.sub(r"⟦\w+⟧", "", line[2:]).strip()
    t = re.sub(r"\{\{(\w+)\}\}", lambda m: world[m[1]], t)
    t = t[0].upper() + t[1:]
    n += 1; out.append(f"{n:>2}.  {t}\n")
dest = root / "05-audio/reading" / f"{chunk}.txt"; dest.write_text("\n".join(out))
print(dest)
