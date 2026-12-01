---
name: video-sql-standards
description: Rules for any SQL written for the video series, its demos, proofs and tutorial repo — portable standard SQL, Kimball/textbook best practice, keys not names. Use whenever writing or editing SQL in ~/dimensional-modeling-video (03-demo/*.sql, [SQL] lines in scripts) or reviewing on-screen code.
---

# SQL standards (runbook S3, S8)

Gate: `.venv/bin/python -I 03-demo/sql_gate.py` (run.py runs it). It bans engine shortcuts and runs every ON-SCREEN query on DuckDB AND SQLite — same answer required.

## Portable standard SQL
- `CAST(x AS type)`, never `::`. Explicit `GROUP BY` columns, never `GROUP BY ALL`.
- `SELECT * FROM a EXCEPT SELECT * FROM b`, never FROM-first. `NOT EXISTS`, never `ANTI JOIN`.
- `FETCH FIRST n ROWS ONLY`, not `LIMIT`. `MERGE` for upserts, not `UPDATE … FROM`. `INTERVAL '1' DAY`.
- Dates: `EXTRACT(...)` arithmetic for YYYYMMDD keys; recursive CTEs or the date dimension instead of `generate_series`.
- `information_schema`, not engine catalog functions. No macros: parameterize with a load-watermark table + view.
- Only where no standard exists (day/month names, ISO weekday): mark the line `-- engine-specific: <why>`.

## Modeling best practice (Kimball)
- Join and group on KEYS; names are labels joined at the END (from the current row for Type 2 dims).
- Integer surrogate keys from 1; −1 Unknown, −2 Not applicable; date key YYYYMMDD.
- Facts store only surrogate keys; reach the durable key through the dimension (Type 7 durable key on facts = optional, labelled).
- Drill across: aggregate each fact separately to the same conformed keys, then FULL JOIN on those keys; never join facts directly.
- Every on-screen query is itself an assert in `03-demo/asserts.sql`.
- Efficiency note: aggregate-then-join is the efficient pattern; filters after a FULL JOIN can't be pushed down (fine for reports).
