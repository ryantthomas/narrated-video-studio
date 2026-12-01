"""Standard-SQL gate (user: "all SQL should be standard … avoid stuff that's not best practice"; runbook S8).
Usage: .venv/bin/python -I 03-demo/sql_gate.py      (run.py calls it; exits 1 on any violation)
1. Bans engine-only shortcuts in every viewer-facing SQL (build_star.sql, asserts.sql, every script's [SQL] lines).
   A line may carry `-- engine-specific: <why>` only where standard SQL has no equivalent (day/month names).
2. Runs every ON-SCREEN query in a second engine (SQLite) on a copy of the star: results must equal DuckDB's.
   If it runs on two different engines with the same answer, it is portable SQL, not a DuckDB dialect."""
import pathlib, re, sqlite3, sys, duckdb
ROOT = pathlib.Path(__file__).resolve().parent.parent
BANNED = {r"GROUP BY ALL": "write the GROUP BY columns", r"::": "use CAST(x AS type)", r"\bANTI JOIN\b|\bSEMI JOIN\b": "use NOT EXISTS / EXISTS",
          r"\(FROM \w|^\s*FROM \w+ (EXCEPT|UNION|INTERSECT)": "FROM-first: write SELECT * FROM", r"\bgenerate_series\b|\brange\(": "use a recursive CTE or the date dimension",
          r"\bstrftime\b|\bdate_diff\b|\blast_day\b|\bdate_trunc\b": "use EXTRACT / date arithmetic", r"\bMACRO\b": "use a view + load watermark",
          r"CREATE OR REPLACE": "plain CREATE (the demo DB is rebuilt from scratch)", r"\bQUALIFY\b|\bEXCLUDE\b|\bILIKE\b|DISTINCT ON": "engine-only syntax",
          r"\bLIMIT\b": "use FETCH FIRST n ROWS ONLY", r"\bINTERVAL \d": "INTERVAL '1' DAY", r"\bduckdb_\w+\(": "use information_schema",
          r"\bUPDATE\b.*\bFROM\b": "use MERGE", r"SELECT \* (EXCLUDE|REPLACE)": "list the columns"}
srcs = [(f, f.read_text().splitlines()) for f in [ROOT / "03-demo/build_star.sql", ROOT / "03-demo/asserts.sql"]]
srcs += [(f, [l[6:] for l in f.read_text().splitlines() if l.startswith("[SQL] ")]) for f in sorted((ROOT / "02-script/v2").glob("*.md"))]
bad = []
for f, lines in srcs:
    for n, l in enumerate(lines, 1):
        code = l.split("--", 1)[0]
        if "-- engine-specific:" in l: continue
        for pat, fix in BANNED.items():
            if re.search(pat, code, re.I): bad.append(f"{f.relative_to(ROOT)}:{n}: `{re.search(pat, code, re.I)[0]}` -> {fix}")
# 2. on-screen queries on a second engine
duck = duckdb.connect(str(ROOT / "03-demo/demo.duckdb"), read_only=True)
lite = sqlite3.connect(":memory:")
for (t,) in duck.execute("SELECT table_name FROM information_schema.tables WHERE table_type = 'BASE TABLE' AND (table_name LIKE 'dim_%' OR table_name LIKE 'fact_%')").fetchall():
    cur = duck.execute(f"SELECT * FROM {t}"); cols = [d[0] for d in cur.description]
    lite.execute(f"CREATE TABLE {t} ({', '.join(cols)})")
    lite.executemany(f"INSERT INTO {t} VALUES ({', '.join('?' * len(cols))})",
                     [tuple(str(v) if hasattr(v, "isoformat") else float(v) if type(v).__name__ == "Decimal" else v for v in r) for r in cur.fetchall()])
norm = lambda rows: sorted(tuple(round(float(v), 2) if isinstance(v, (int, float)) or type(v).__name__ == "Decimal" else v for v in r) for r in rows)
queries = 0
for f in sorted((ROOT / "02-script/v2").glob("*.md")):
    sql = "\n".join(l[6:] for l in f.read_text().splitlines() if l.startswith("[SQL] "))
    for q in [q.strip() for q in sql.split(";") if q.strip()]:
        queries += 1
        try:
            d, s = norm(duck.execute(q).fetchall()), norm(lite.execute(q).fetchall())
            if d != s: bad.append(f"{f.name}: on-screen query #{queries} differs between engines: DuckDB {d[:2]} vs SQLite {s[:2]}")
        except Exception as e: bad.append(f"{f.name}: on-screen query #{queries} is not portable: {str(e).splitlines()[0]}")
print(f"sql gate: {len(srcs)} sources, {queries} on-screen queries on 2 engines: " + ("all standard ✓" if not bad else f"{len(bad)} problem(s)"))
for b in bad: print("  ✗", b)
sys.exit(1 if bad else 0)
