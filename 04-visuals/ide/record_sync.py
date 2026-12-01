"""Voice-synced IDE recording (runbook S5/A1): types each narration line's [SQL] WHILE that line plays, in real time
against the chunk's narration timeline, so footage time == voice time (no speed-ups, no guessed timing).
Usage: .venv/bin/python -I 04-visuals/ide/record_sync.py r9      (code-server must be running on :8790)
Script conventions: [V] cue containing "wrong.sql"/"right.sql" opens that file at that line; [SQL] lines before a
narration line are typed during it; a narration line containing RUN_WRONG/RUN_RIGHT trigger text runs the query so
results are on screen when that line starts.
Outputs: out/<chunk>.webm + out/<chunk>.marks.json (sync0 = recording time of the IDE segment's first line start; boxes).
"""
import getpass, json, pathlib, random, re, shutil, sys, time
from playwright.sync_api import sync_playwright

chunk = sys.argv[1]
here = pathlib.Path(__file__).resolve().parent; root = here.parent.parent
ws, out = here / "workspace", here / "out"; out.mkdir(exist_ok=True); shutil.rmtree(out / "raw", ignore_errors=True)
tl = json.loads((root / f"05-audio/shots/{chunk}/build/timeline.json").read_text())
L = [e for e in tl["events"] if e["kind"] == "line"]

# --- parse the script: per narration line -> file to open, SQL to type, run trigger ---
plan, cur_sql, cur_open, n = [], [], None, -1
for ln in (root / f"02-script/v2/{chunk}.md").read_text().splitlines():
    if ln.startswith("[SQL] "): cur_sql.append(ln[6:])
    elif ln.startswith("[V] ") and (m := re.search(r"(\w+\.sql)", ln)): cur_open = m[1]
    elif ln.startswith("> "):
        n += 1; plan.append({"i": n, "open": cur_open, "sql": cur_sql}); cur_sql, cur_open = [], None
RUNS = {"wrong.sql": next(i for i, e in enumerate(L) if "query returns" in e["text"].lower()),
        "right.sql": next(i for i, e in enumerate(L) if e["text"].lower().startswith("let's run"))}
def reveal(e):   # when results must be visible: "Let's run this. Now it's..." -> the first word after "run this."
    n = len(re.split(r"(?<=[.!?])\s", e["text"], maxsplit=1)[0].split())
    return e["words"][n] if e["text"].lower().startswith("let's run") and len(e.get("words", [])) > n else e["start"]
first = next(p["i"] for p in plan if p["open"])                      # IDE segment starts here
T0 = L[first]["start"]
for f in ("wrong.sql", "right.sql"): (ws / f).write_text("")

FORBIDDEN = ["/home/", getpass.getuser()]
SASH_Y = 702   # editor shows 16 lines (88 + 15 x 38 + margin); results header + 1 row fit below
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
    pg0 = b.new_page(viewport={"width": 1920, "height": 1080})          # prep (never recorded): select DB
    pg0.goto(f"http://127.0.0.1:8790/?folder={ws}", wait_until="networkidle"); pg0.wait_for_timeout(7000)
    pg0.keyboard.press("F1"); pg0.wait_for_timeout(600); pg0.keyboard.type("DuckDB: Select Database", delay=10); pg0.wait_for_timeout(900)
    pg0.keyboard.press("Enter"); pg0.wait_for_timeout(1200); pg0.keyboard.type("coffee_shop", delay=20); pg0.wait_for_timeout(600)
    pg0.keyboard.press("Enter"); pg0.wait_for_timeout(1200); pg0.close()

    ctx = b.new_context(viewport={"width": 1920, "height": 1080}, record_video_dir=str(out / "raw"), record_video_size={"width": 1920, "height": 1080})
    pg = ctx.new_page(); rec0 = time.monotonic(); marks, boxes, keys = {}, {}, []
    now = lambda: time.monotonic() - rec0
    def guard(where):
        text = pg.evaluate("document.body.innerText"); hits = [f for f in FORBIDDEN if f in text]
        if hits: raise SystemExit(f"PRIVACY GUARD: {hits} visible at '{where}'; recording rejected")
    def open_file(name):
        pg.keyboard.press("Control+p"); pg.wait_for_timeout(500); pg.keyboard.type(name, delay=15)
        pg.wait_for_timeout(900); pg.keyboard.press("Enter"); pg.wait_for_timeout(900)
    def locate(label, text, exact=True):
        for fr in pg.frames:
            try:
                loc = fr.get_by_text(text, exact=exact)
                if loc.count():
                    bb = loc.last.bounding_box()
                    if bb: boxes[label] = {k: round(v, 1) for k, v in bb.items()}; return
            except Exception: pass
    def fit_results(y=SASH_Y):
        """Editor/results divider at an exact height: the whole query AND the result row stay visible together
        (user R9 v4, my call: the 50/50 split hid the last 4 query lines at the reveal). Keyboard resize steps were too coarse."""
        sb = next(bb for bb in (h.bounding_box() for h in pg.locator(".monaco-sash.horizontal").all()) if bb and bb["width"] > 1000 and 300 < bb["y"] < 900)
        x, y0 = sb["x"] + sb["width"] / 2, sb["y"] + sb["height"] / 2
        pg.mouse.move(x, y0); pg.mouse.down(); pg.mouse.move(x, y, steps=6); pg.mouse.up(); pg.mouse.move(1900, 1070); pg.wait_for_timeout(150)
        got = next((bb["y"] for bb in (h.bounding_box() for h in pg.locator(".monaco-sash.horizontal").all()) if bb and bb["width"] > 1000 and 300 < bb["y"] < 900), -1)
        if abs(got - y) > 6: raise SystemExit(f"LAYOUT GATE: results divider at {got:.0f}, wanted {y}; recording rejected")
    def wait_until(T):                                                   # T = narration timeline time
        d = (sync0 + (T - T0)) - now()
        if d > 0: time.sleep(d)

    pg.goto(f"http://127.0.0.1:8790/?folder={ws}", wait_until="networkidle"); pg.wait_for_timeout(7000)
    if pg.locator(".explorer-folders-view").count(): pg.keyboard.press("Control+b"); pg.wait_for_timeout(500)
    open_file(plan[first]["open"]); guard("setup")
    sync0 = now() + 1.0; marks["sync0"] = round(sync0, 3)               # recording time that maps to narration time T0
    for pl in plan[first:]:
        e = L[pl["i"]]
        if pl["open"] and pl["i"] != first:
            wait_until(e["start"]); pg.keyboard.press("Control+Alt+w"); pg.wait_for_timeout(300); open_file(pl["open"])
            marks[f"open_{pl['open']}"] = round(now(), 3)
        for fname, ri in RUNS.items():                                   # run so results are up as line ri starts
            if pl["i"] == ri:
                want = "342" if fname == "wrong.sql" else "57"
                wait_until(reveal(e) - 3.0); marks[f"run_{fname}"] = round(now(), 3)
                pg.keyboard.press("Control+Enter")
                for _ in range(40):                                          # poll for the result grid (fixed waits made it late)
                    if any(fr.get_by_text(want, exact=True).count() for fr in pg.frames if fr != pg.main_frame): break
                    pg.wait_for_timeout(100)
                pg.keyboard.press("Control+Alt+ArrowDown"); pg.wait_for_timeout(400); pg.keyboard.press("Control+Alt+ArrowUp"); pg.wait_for_timeout(200)
                fit_results()
                marks[f"result_{fname}"] = round(now(), 3); guard(f"result {fname}")
                late = now() - (sync0 + (reveal(e) - T0))
                if late > 0.1: raise SystemExit(f"SYNC GATE: {fname} results {late:.2f} s late for line {ri + 1}")
                if fname == "wrong.sql": locate("wrong_sales", "342"); locate("wrong_refunds", "114")
                else: locate("right_sales", "114"); locate("right_refunds", "57")
        if pl["sql"]:
            text = "".join(s + "\n" for s in pl["sql"]).rstrip("\n") + ("" if pl["sql"][-1].rstrip().endswith(";") else "\n")
            t_start, t_end = e["start"] + 0.3, e["end"] - 0.35
            wait_until(t_start); marks[f"type_{pl['i']}"] = round(now(), 3)
            # human rhythm (user: "not 100% uniform speed"): varied per-key delays, quick runs inside words, hesitation after
            # spaces/punctuation, an occasional short think; scaled to finish inside the line's window. Seeded = reproducible.
            rnd = random.Random(f"{chunk}-{pl['i']}")
            w = []
            for ch in text:
                d = rnd.lognormvariate(0, 0.35)
                if ch in " ,(": d *= 1.6
                elif ch in ".;)\n": d *= 2.2
                if rnd.random() < 0.04: d *= 3.5          # brief think
                w.append(d)
            budget = max(0.5, t_end - t_start); scale = budget / sum(w)
            # ABSOLUTE schedule: key k is due at a fixed narration time; Playwright's per-key overhead is absorbed instead of
            # accumulating (relative sleeps overran line 17 by 1.7 s and pushed every later line + the results late: user, R9 v3)
            due, acc = [], 0.0
            for x in w: due.append(t_start + acc); acc += x * scale
            for ch, T in zip(text, due):
                wait_until(T)
                pg.keyboard.type(ch) if ch != "\n" else pg.keyboard.press("Enter")
                keys.append([round(now(), 3), "space" if ch == " " else "enter" if ch == "\n" else "key"])
            late = now() - (sync0 + (t_end - T0))
            if late > 0.15: raise SystemExit(f"SYNC GATE: typing for line {pl['i'] + 1} overran its narration by {late:.2f} s; recording rejected")
            if "JOIN fact_returns" in "".join(pl["sql"]):          # the editor token itself (a text search once matched nothing)
                for _ in range(20):
                    bb = pg.locator(".view-lines .view-line span span").filter(has_text="fact_returns").first.bounding_box()
                    if bb: boxes["join_returns_line"] = {k: round(v, 1) for k, v in bb.items()}; break
                    pg.wait_for_timeout(100)
    wait_until(L[-1]["end"] + 0.5); guard("end"); marks["end"] = round(now(), 3)
    missing = [k for k in ("join_returns_line", "wrong_sales", "wrong_refunds", "right_sales", "right_refunds") if k not in boxes]
    if missing: raise SystemExit(f"BOX GATE: could not locate {missing} on screen; recording rejected (overlays would vanish)")
    vid = pg.video.path(); ctx.close(); b.close()
shutil.move(vid, out / f"{chunk}.webm"); shutil.rmtree(out / "raw", ignore_errors=True)
(out / f"{chunk}.marks.json").write_text(json.dumps({"first_line": first, "marks": marks, "boxes": boxes, "T0": T0, "keys": keys, "required_boxes": ["join_returns_line", "wrong_sales", "wrong_refunds", "right_sales", "right_refunds"]}, indent=1))
print(json.dumps({"marks": marks, "boxes": list(boxes)}))
