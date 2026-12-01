"""Real rows for R9's on-screen tables (numbers on screen = the demo DB; totals cross-checked against evidence.json).
Usage: .venv/bin/python -I 03-demo/export_r9_rows.py  -> 04-visuals/remotion/src/data/r9-rows.json"""
import json, pathlib, duckdb
ROOT = pathlib.Path(__file__).resolve().parent.parent
c = duckdb.connect(str(ROOT / "03-demo/demo.duckdb"), read_only=True)
q = lambda sql: [dict(zip([d[0] for d in r.description], row)) for r in [c.execute(sql)] for row in r.fetchall()]
A = "customer_id = 1001"; P = "product_id = 101"
out = {
 "sales": q(f"""SELECT order_number, strftime(d.full_date, '%Y-%m-%d') AS order_date, quantity, net_amount::DOUBLE AS net_amount
   FROM fact_sales f JOIN dim_customer USING (customer_key) JOIN dim_product USING (product_key) JOIN dim_date d ON d.date_key = f.order_date_key
   WHERE {A} AND {P} ORDER BY order_number"""),
 "returns": q(f"""SELECT return_number, strftime(d.full_date, '%Y-%m-%d') AS return_date, return_quantity, refund_amount::DOUBLE AS refund_amount
   FROM fact_returns f JOIN dim_customer USING (customer_key) JOIN dim_product USING (product_key) JOIN dim_date d ON d.date_key = f.return_date_key
   WHERE {A} AND {P} ORDER BY return_number"""),
 "versions": q(f"""SELECT customer_key, customer_durable_key, customer_city || ', ' || customer_state AS city, current_row_indicator AS row
   FROM dim_customer WHERE {A} ORDER BY customer_key"""),
 "sales_by_key": q(f"""SELECT customer_key, sum(net_amount)::DOUBLE AS sales FROM fact_sales JOIN dim_customer USING (customer_key)
   WHERE {A} GROUP BY 1 ORDER BY 1"""),
}
out["sales_total"] = sum(r["net_amount"] for r in out["sales"]); out["refund_total"] = sum(r["refund_amount"] for r in out["returns"])
out["all_sales"] = sum(r["sales"] for r in out["sales_by_key"])
ev = json.loads((ROOT / "03-demo/evidence.json").read_text())["drill_across_groups_by_durable_key"]
assert out["sales_total"] == float(ev["customer_a_sales"]) and out["refund_total"] == float(ev["customer_a_refunds"])
assert [r["sales"] for r in out["sales_by_key"]] == [float(ev["customer_a_sales_key1"]), float(ev["customer_a_sales_key2"])]
dest = ROOT / "04-visuals/remotion/src/data/r9-rows.json"; dest.write_text(json.dumps(out, indent=1, default=str))
print("rows ->", dest.relative_to(ROOT), {k: v for k, v in out.items() if not isinstance(v, list)})
