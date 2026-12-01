"""Prototype IDE demo for Rule 9 (fan-out vs drill across), recorded with Playwright in code-server.
Usage: .venv/bin/python -I 04-visuals/ide/record_r9.py   (code-server must be running on :8790)
Outputs: 04-visuals/ide/out/r9.webm + stage screenshots.
"""
import getpass, json, pathlib, shutil, time
from playwright.sync_api import sync_playwright

here = pathlib.Path(__file__).resolve().parent
ws, out = here / "workspace", here / "out"
out.mkdir(exist_ok=True)
shutil.rmtree(out / "raw", ignore_errors=True)  # never pick up a leftover from a rejected run
TYPE_MS = 38  # fast human typing

WRONG = [  # typed clause by clause; a pause after each lets narration land
    "SELECT sum(s.net_amount)    AS sales,\n",
    "       sum(r.refund_amount) AS refunds\n",
    "FROM fact_sales s\n",
    "JOIN fact_returns r USING (customer_key, product_key)\n",
    "JOIN dim_customer c USING (customer_key)\n",
    "JOIN dim_product  p USING (product_key)\n",
    "WHERE c.customer_name = 'Customer A'\n",
    "  AND p.product_name LIKE 'Ethiopia%';",
]
RIGHT = [  # drill across: total each fact table by the conformed columns, then line them up
    "WITH sales AS (\n",
    "  SELECT customer_durable_key, customer_name, product_name,\n",
    "         sum(net_amount) AS sales\n",
    "  FROM fact_sales JOIN dim_customer USING (customer_key)\n",
    "                  JOIN dim_product  USING (product_key)\n",
    "  GROUP BY ALL),\n",
    "refunds AS (\n",
    "  SELECT customer_durable_key, customer_name, product_name,\n",
    "         sum(refund_amount) AS refunds\n",
    "  FROM fact_returns JOIN dim_customer USING (customer_key)\n",
    "                    JOIN dim_product  USING (product_key)\n",
    "  GROUP BY ALL)\n",
    "SELECT customer_name, product_name, sales, refunds\n",
    "FROM sales FULL JOIN refunds\n",
    "  USING (customer_durable_key, customer_name, product_name)\n",
    "WHERE customer_name = 'Customer A' AND product_name LIKE 'Ethiopia%';",
]

for name in ("wrong.sql", "right.sql"):
    (ws / name).write_text("")

def prep(b):
    """Off-camera setup (never recorded): pick the database once; VS Code remembers it server-side."""
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.goto(f"http://127.0.0.1:8790/?folder={ws}", wait_until="networkidle"); pg.wait_for_timeout(7000)
    pg.keyboard.press("F1"); pg.wait_for_timeout(600)
    pg.keyboard.type("DuckDB: Select Database", delay=10); pg.wait_for_timeout(900)
    pg.keyboard.press("Enter"); pg.wait_for_timeout(1200)
    pg.keyboard.type("coffee_shop", delay=20); pg.wait_for_timeout(600); pg.keyboard.press("Enter"); pg.wait_for_timeout(1200)
    pg.close()

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
    prep(b)
    ctx = b.new_context(viewport={"width": 1920, "height": 1080}, record_video_dir=str(out / "raw"),
                        record_video_size={"width": 1920, "height": 1080})
    pg = ctx.new_page()
    t0 = time.monotonic(); marks, boxes = {}, {}
    mark = lambda k: marks.__setitem__(k, round(time.monotonic() - t0, 3))
    pg.goto(f"http://127.0.0.1:8790/?folder={ws}", wait_until="networkidle")
    pg.wait_for_timeout(7000)
    FORBIDDEN = ["/home/", getpass.getuser()]  # never show local paths or the username on screen
    def guard(where):
        text = pg.evaluate("document.body.innerText")
        hits = [f for f in FORBIDDEN if f in text]
        if hits: raise SystemExit(f"PRIVACY GUARD: {hits} visible at '{where}'; recording rejected")
    def snap(n):
        guard(n); pg.screenshot(path=str(out / f"{n}.png"))

    def open_file(fname):
        pg.keyboard.press("Control+p"); pg.wait_for_timeout(700)
        pg.keyboard.type(fname, delay=20); pg.wait_for_timeout(1200)
        pg.keyboard.press("Enter"); pg.wait_for_timeout(1500)

    def type_query(chunks):
        for c in chunks:
            pg.keyboard.type(c, delay=TYPE_MS)
            pg.wait_for_timeout(450)

    def locate(label, text):
        for fr in pg.frames:
            try:
                loc = fr.get_by_text(text, exact=True)
                if loc.count():
                    bb = loc.last.bounding_box()
                    if bb: boxes[label] = {k: round(v, 1) for k, v in bb.items()}; return
            except Exception: pass

    def run():
        pg.keyboard.press("Control+Enter"); pg.wait_for_timeout(2500)
        pg.keyboard.press("Control+Alt+ArrowDown"); pg.wait_for_timeout(1200)   # results into the group below
        pg.keyboard.press("Control+Alt+ArrowUp"); pg.wait_for_timeout(300)      # focus back on the editor

    if pg.locator(".explorer-folders-view").count(): pg.keyboard.press("Control+b"); pg.wait_for_timeout(600)
    snap("0_loaded")
    open_file("wrong.sql")
    mark("wrong_type_start"); type_query(WRONG); mark("wrong_type_end"); snap("1_wrong_typed")
    mark("wrong_run"); run(); mark("wrong_result"); snap("2_wrong_result")
    locate("wrong_sales", "342"); locate("wrong_refunds", "114")
    pg.wait_for_timeout(3000); mark("wrong_hold_end")   # hold on results: safe window to freeze on
    pg.keyboard.press("Control+Alt+W"); pg.wait_for_timeout(600)
    open_file("right.sql")
    mark("right_type_start"); type_query(RIGHT); mark("right_type_end"); snap("3_right_typed")
    mark("right_run"); run(); mark("right_result"); snap("4_right_result")
    locate("right_sales", "114"); locate("right_refunds", "57")
    pg.wait_for_timeout(3000); mark("right_hold_end")
    pg.wait_for_timeout(1500); guard("end"); mark("end")
    vid_path = pg.video.path()
    ctx.close(); b.close()

vid = pathlib.Path(vid_path)
shutil.move(str(vid), out / "r9.webm"); shutil.rmtree(out / "raw", ignore_errors=True)
(out / "r9.marks.json").write_text(json.dumps({"marks": marks, "boxes": boxes}, indent=1))
print("recorded", out / "r9.webm"); print(json.dumps({"marks": marks, "boxes": boxes}))
