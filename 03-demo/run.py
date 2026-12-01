"""Rebuild source + star from scratch, run every assert, record passes.
Usage: .venv/bin/python -I 03-demo/run.py   (writes 03-demo/asserts.passed + evidence.json)
"""
import json, pathlib, re, subprocess, sys
import duckdb

here = pathlib.Path(__file__).resolve().parent
db = here / "demo.duckdb"
subprocess.run([sys.executable, "-I", str(here / "generate_source.py"), str(db)], check=True)
con = duckdb.connect(str(db))
con.execute((here / "build_star.sql").read_text())

blocks = re.split(r"^-- assert: (\S+)\n", (here / "asserts.sql").read_text(), flags=re.M)[1:]
passed, evidence, failed = [], {}, 0
for name, sql in zip(blocks[::2], blocks[1::2]):
    cond = re.search(r"^-- ok: (.+)$", sql, flags=re.M).group(1)
    stmts = [s for s in re.split(r";\s*\n", sql.strip().rstrip(";")) if s.strip()]
    con.execute("BEGIN")
    try:
        for s in stmts[:-1]: con.execute(s)
        last = stmts[-1]
        # keep a leading WITH in front; wrap only the final SELECT
        i = [m.start() for m in re.finditer(r"^SELECT ", last, flags=re.M)][-1]
        cur = con.execute(f"{last[:i]}SELECT *, ({cond}) AS ok FROM (\n{last[i:]}\n)")
        row = dict(zip([d[0] for d in cur.description], cur.fetchone()))
        ok = row.pop("ok") is True
    except Exception as e:
        row, ok = {"error": str(e).splitlines()[0]}, False
    con.execute("ROLLBACK")
    evidence[name] = {k: (str(v) if not isinstance(v, (int, float, str, type(None))) else v) for k, v in row.items()}
    print(("PASS " if ok else "FAIL ") + name.ljust(28), evidence[name])
    if ok: passed.append(name)
    else: failed += 1

(here / "asserts.passed").write_text("\n".join(passed) + "\n")

# IDE copy: the VS Code DuckDB extension bundles an older engine, so write a v1.1-compatible file.
con.close()
ide = here / "demo_ide.duckdb"; ide.unlink(missing_ok=True)
c2 = duckdb.connect()
c2.execute(f"ATTACH '{db}' AS src (READ_ONLY)"); c2.execute(f"ATTACH '{ide}' AS ide (STORAGE_VERSION 'v1.1.0')")
c2.execute("COPY FROM DATABASE src TO ide"); c2.close()
import shutil; shutil.copy(ide, here.parent / "04-visuals/ide/workspace/coffee_shop.duckdb")  # neutral name, no personal path on screen
(here / "evidence.json").write_text(json.dumps(evidence, indent=1))
print(f"\n{len(passed)} passed, {failed} failed")
gate = subprocess.run([sys.executable, "-I", str(here / "sql_gate.py")]).returncode   # standard SQL everywhere (runbook S8)
failed += gate
sys.exit(1 if failed else 0)
