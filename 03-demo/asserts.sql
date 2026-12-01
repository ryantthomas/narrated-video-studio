-- Contrasting-case proofs. Each block: `-- ok: <condition over evidence columns>`,
-- optional setup statements, then a final SELECT whose columns are the on-screen evidence.
-- Runner wraps the final SELECT as: SELECT *, (<condition>) AS ok FROM (<final>).
-- Each block runs in its own transaction and is rolled back. Run: .venv/bin/python -I 03-demo/run.py

-- assert: star_fk_integrity
-- ok: orphan_keys = 0 AND fact_rows > 0
SELECT (SELECT count(*) FROM fact_sales f WHERE NOT EXISTS (SELECT 1 FROM dim_customer d WHERE d.customer_key = f.customer_key))
     + (SELECT count(*) FROM fact_sales f WHERE NOT EXISTS (SELECT 1 FROM dim_product d WHERE d.product_key = f.product_key))
     + (SELECT count(*) FROM fact_sales f WHERE NOT EXISTS (SELECT 1 FROM dim_store d WHERE d.store_key = f.store_key))
     + (SELECT count(*) FROM fact_sales f WHERE NOT EXISTS (SELECT 1 FROM dim_order_profile d WHERE d.order_profile_key = f.order_profile_key))
     + (SELECT count(*) FROM fact_sales f WHERE NOT EXISTS (SELECT 1 FROM dim_date d WHERE d.date_key = f.order_date_key))
     + (SELECT count(*) FROM fact_sales f WHERE NOT EXISTS (SELECT 1 FROM dim_date d WHERE d.date_key = f.ship_date_key))
     + (SELECT count(*) FROM fact_returns f WHERE NOT EXISTS (SELECT 1 FROM dim_customer d WHERE d.customer_key = f.customer_key))
     + (SELECT count(*) FROM fact_returns f WHERE NOT EXISTS (SELECT 1 FROM dim_date d WHERE d.date_key = f.return_date_key)) AS orphan_keys,
       (SELECT count(*) FROM fact_sales) AS fact_rows;

-- assert: hook_same_answer
-- ok: differing_rows = 0 AND result_rows > 0
-- oltp_joins / star_joins below are counted from these two queries (8 and 3 JOIN clauses)
WITH oltp AS (  -- 8 joins
  SELECT r.region_name, c.category_name, sum(l.quantity * l.unit_price - l.discount_amount) AS revenue
  FROM src_order_lines l
  JOIN src_orders o USING (order_number)
  JOIN src_stores st USING (store_id)
  JOIN src_cities ci ON ci.city_id = st.city_id
  JOIN src_states s ON s.state_id = ci.state_id
  JOIN src_regions r ON r.region_id = s.region_id
  JOIN src_products p ON p.product_id = l.product_id
  JOIN src_subcategories sc ON sc.subcategory_id = p.subcategory_id
  JOIN src_categories c ON c.category_id = sc.category_id
  WHERE o.ordered_at >= DATE '2026-03-01' AND o.ordered_at < DATE '2026-04-01'
  GROUP BY r.region_name, c.category_name),
star AS (       -- 3 joins
  SELECT st.store_region, p.category_name, sum(f.net_amount) AS revenue
  FROM fact_sales f
  JOIN dim_store st USING (store_key)
  JOIN dim_product p USING (product_key)
  JOIN dim_date d ON d.date_key = f.order_date_key
  WHERE d.year_month = '2026-03'
  GROUP BY st.store_region, p.category_name)
SELECT (SELECT count(*) FROM (SELECT * FROM oltp EXCEPT SELECT * FROM star) x) + (SELECT count(*) FROM (SELECT * FROM star EXCEPT SELECT * FROM oltp) y) AS differing_rows,
       (SELECT count(*) FROM star) AS result_rows,
       8 AS oltp_joins, 3 AS star_joins;

-- assert: atomic_rebuilds_summary
-- ok: rebuild_diffs = 0 AND day_level_cols_in_summary = 0 AND weekdays_answerable_from_atomic = 7
CREATE TEMP TABLE agg_sales_month AS
SELECT d.year_month, p.category_name, sum(f.net_amount) AS net_amount
FROM fact_sales f JOIN dim_date d ON d.date_key = f.order_date_key JOIN dim_product p USING (product_key) GROUP BY d.year_month, p.category_name;
SELECT (SELECT count(*) FROM (
          SELECT * FROM agg_sales_month EXCEPT
          SELECT d.year_month, p.category_name, sum(f.net_amount) FROM fact_sales f
          JOIN dim_date d ON d.date_key = f.order_date_key JOIN dim_product p USING (product_key) GROUP BY d.year_month, p.category_name) x) AS rebuild_diffs,
       (SELECT count(*) FROM information_schema.columns WHERE table_name = 'agg_sales_month' AND column_name IN ('day_of_week', 'order_date_key')) AS day_level_cols_in_summary,
       (SELECT count(DISTINCT d.day_of_week) FROM fact_sales f JOIN dim_date d ON d.date_key = f.order_date_key) AS weekdays_answerable_from_atomic;

-- assert: mixed_grain_double_counts
-- ok: mixed_table_revenue = 2 * true_revenue
CREATE TEMP TABLE fact_sales_mixed AS
SELECT 'order line' AS row_type, net_amount FROM fact_sales
UNION ALL
SELECT 'monthly total', sum(f.net_amount) FROM fact_sales f JOIN dim_date d ON d.date_key = f.order_date_key GROUP BY d.year_month;
SELECT (SELECT sum(net_amount) FROM fact_sales)       AS true_revenue,
       (SELECT sum(net_amount) FROM fact_sales_mixed) AS mixed_table_revenue;

-- assert: snowflake_equals_flat
-- ok: differing_rows = 0
WITH flat AS (SELECT p.category_name, sum(f.net_amount) FROM fact_sales f JOIN dim_product p USING (product_key) GROUP BY p.category_name),
snow AS (SELECT c.category_name, sum(f.net_amount) FROM fact_sales f
         JOIN snow_product p USING (product_key) JOIN snow_subcategory s USING (subcategory_key) JOIN snow_category c USING (category_key) GROUP BY c.category_name)
SELECT 1 AS flat_joins, 3 AS snowflake_joins,
       (SELECT count(*) FROM (SELECT * FROM flat EXCEPT SELECT * FROM snow) x) + (SELECT count(*) FROM (SELECT * FROM snow EXCEPT SELECT * FROM flat) y) AS differing_rows;

-- assert: durable_key_spans_versions
-- ok: surrogate_keys = 2 AND durable_keys = 1
SELECT count(DISTINCT customer_key) AS surrogate_keys, count(DISTINCT customer_durable_key) AS durable_keys,
       string_agg(customer_city || ' (' || current_row_indicator || ')', ' -> ' ORDER BY row_effective_date) AS versions
FROM dim_customer WHERE customer_id = 1001;

-- assert: role_playing_views
-- ok: orders_shipped_next_month > 0 AND shared_column_names = 0
SELECT (SELECT count(DISTINCT f.order_number) FROM fact_sales f
        JOIN dim_order_date od USING (order_date_key) JOIN dim_ship_date sd USING (ship_date_key)
        WHERE f.ship_date_key > 0 AND od.order_month <> sd.ship_month) AS orders_shipped_next_month,
       (SELECT count(*) FROM (SELECT column_name FROM information_schema.columns WHERE table_name = 'dim_order_date'
                              INTERSECT SELECT column_name FROM information_schema.columns WHERE table_name = 'dim_ship_date') x) AS shared_column_names;

-- assert: junk_only_observed_combos
-- ok: junk_rows = observed_combos AND junk_rows < cartesian_product
SELECT (SELECT count(*) FROM dim_order_profile) AS junk_rows,
       (SELECT count(*) FROM (SELECT DISTINCT payment_type_code, is_gift, coupon_code IS NOT NULL FROM src_orders)) AS observed_combos,
       (SELECT count(DISTINCT payment_type_code) * count(DISTINCT is_gift) * 2 FROM src_orders) AS cartesian_product;

-- assert: semi_additive_balance
-- ok: june_balance = ledger_truth AND summed_across_months_WRONG <> ledger_truth AND all_customers_june = all_ledger_truth
WITH cust_a AS (SELECT f.* FROM fact_loyalty_monthly f JOIN dim_customer c USING (customer_key) WHERE c.customer_id = 1001)
SELECT (SELECT sum(points_balance) FROM cust_a) AS summed_across_months_WRONG,
       (SELECT points_balance FROM cust_a WHERE month_end_date_key = 20260630) AS june_balance,
       (SELECT sum(points) FROM src_loyalty_ledger WHERE customer_id = 1001) AS ledger_truth,
       (SELECT sum(points_balance) FROM fact_loyalty_monthly WHERE month_end_date_key = 20260630) AS all_customers_june,
       (SELECT sum(points) FROM src_loyalty_ledger) AS all_ledger_truth;

-- assert: ratio_of_sums
-- ok: ratio_of_sums = source_truth AND abs(avg_of_ratios_WRONG - ratio_of_sums) / ratio_of_sums >= 0.2
SELECT round(avg(discount_amount / gross_amount), 4) AS avg_of_ratios_WRONG,
       round(sum(discount_amount) / sum(gross_amount), 4) AS ratio_of_sums,
       (SELECT round(sum(discount_amount) / sum(quantity * unit_price), 4) FROM src_order_lines) AS source_truth
FROM fact_sales;

-- assert: null_fk_drops_rows
-- ok: revenue_with_unknown_row = source_truth AND revenue_with_null_fks_WRONG < source_truth
SELECT (SELECT sum(f.net_amount) FROM fact_sales f JOIN dim_customer d ON d.customer_key = CASE WHEN f.customer_key < 0 THEN NULL ELSE f.customer_key END) AS revenue_with_null_fks_WRONG,
       (SELECT sum(f.net_amount) FROM fact_sales f JOIN dim_customer d USING (customer_key)) AS revenue_with_unknown_row,
       (SELECT count(*) FROM fact_sales f JOIN dim_customer d USING (customer_key) WHERE d.customer_name = 'Guest checkout') AS guest_lines,
       (SELECT sum(quantity * unit_price - discount_amount) FROM src_order_lines) AS source_truth;

-- assert: accumulating_row_updated
-- ok: delivered_key_jun25 = -1 AND delivered_key_jun30 > 0 AND rows_for_order = 1 AND one_row_per_order
UPDATE etl_load SET load_ts = TIMESTAMP '2026-06-25 23:59:59';     -- load 1 (June 25)
CREATE TEMP TABLE fulfillment AS SELECT * FROM fulfillment_load;
CREATE TEMP TABLE watched AS
SELECT * FROM fulfillment WHERE delivered_date_key = -1 AND order_number IN
  (SELECT order_number FROM src_orders WHERE delivered_at <= TIMESTAMP '2026-06-30 23:59:59') ORDER BY order_number FETCH FIRST 1 ROW ONLY;
UPDATE etl_load SET load_ts = TIMESTAMP '2026-06-30 23:59:59';     -- load 2 (June 30): MERGE updates rows in place
MERGE INTO fulfillment f USING fulfillment_load n ON f.order_number = n.order_number
WHEN MATCHED THEN UPDATE SET ship_date_key = n.ship_date_key, delivered_date_key = n.delivered_date_key,
     days_order_to_ship = n.days_order_to_ship, days_order_to_delivery = n.days_order_to_delivery
WHEN NOT MATCHED THEN INSERT (order_number, customer_key, store_key, order_date_key, ship_date_key, delivered_date_key, days_order_to_ship, days_order_to_delivery)
     VALUES (n.order_number, n.customer_key, n.store_key, n.order_date_key, n.ship_date_key, n.delivered_date_key, n.days_order_to_ship, n.days_order_to_delivery);
SELECT w.order_number, 'June 25' AS load_1, 'June 30' AS load_2,
       w.delivered_date_key AS delivered_key_jun25,
       f.delivered_date_key AS delivered_key_jun30,
       (SELECT count(*) FROM fulfillment x WHERE x.order_number = w.order_number) AS rows_for_order,
       (SELECT count(*) FROM fulfillment) = (SELECT count(*) FROM src_orders) AS one_row_per_order
FROM watched w JOIN fulfillment f USING (order_number);

-- assert: factless_not_happened
-- ok: promo_days_with_no_sale = source_check AND promo_days_with_no_sale > 0
WITH not_sold AS (
  SELECT date_key, product_key FROM fact_promotion_coverage
  EXCEPT SELECT order_date_key, product_key FROM fact_sales),
brute AS (  -- independent check straight from source
  SELECT count(*) AS n FROM src_promotions p JOIN dim_date dd ON dd.full_date BETWEEN p.start_date AND p.end_date
  WHERE NOT EXISTS (SELECT 1 FROM src_order_lines l JOIN src_orders o USING (order_number)
                    WHERE l.product_id = p.product_id AND CAST(o.ordered_at AS DATE) = dd.full_date))
SELECT (SELECT count(*) FROM fact_promotion_coverage) AS promo_product_days,
       (SELECT count(*) FROM not_sold) AS promo_days_with_no_sale,
       (SELECT n FROM brute) AS source_check;

-- assert: type1_restates_history
-- ok: q1_city_before_overwrite = 'Austin' AND q1_city_after_overwrite = 'Denver' AND q1_revenue_after = q1_revenue
-- A Type 1 dimension as loaded on Mar 31: one row per customer, values as of that day.
CREATE TEMP TABLE dim_customer_t1 AS
SELECT customer_durable_key, customer_name, customer_city FROM dim_customer
WHERE DATE '2026-03-31' BETWEEN row_effective_date AND row_expiration_date;
CREATE TEMP TABLE q1_before AS
SELECT t.customer_city, sum(f.net_amount) AS q1_revenue FROM fact_sales f
JOIN dim_customer c USING (customer_key) JOIN dim_customer_t1 t USING (customer_durable_key)
WHERE c.customer_id = 1001 AND f.order_date_key BETWEEN 20260101 AND 20260331 GROUP BY t.customer_city;
-- April 1: Customer A relocates. Type 1 = overwrite.
UPDATE dim_customer_t1 SET customer_city = 'Denver' WHERE customer_name = 'Customer A';
SELECT b.customer_city AS q1_city_before_overwrite, b.q1_revenue,
       a.customer_city AS q1_city_after_overwrite, a.q1_revenue AS q1_revenue_after
FROM q1_before b,
     (SELECT t.customer_city, sum(f.net_amount) AS q1_revenue FROM fact_sales f
      JOIN dim_customer c USING (customer_key) JOIN dim_customer_t1 t USING (customer_durable_key)
      WHERE c.customer_id = 1001 AND f.order_date_key BETWEEN 20260101 AND 20260331 GROUP BY t.customer_city) a;

-- assert: type2_as_was
-- ok: q1_city = 'Austin' AND q2_city = 'Denver' AND city_rows = 2
WITH r AS (SELECT CASE WHEN f.order_date_key < 20260401 THEN 'Q1' ELSE 'Q2' END AS qtr, c.customer_city, sum(f.net_amount) AS revenue
           FROM fact_sales f JOIN dim_customer c USING (customer_key) WHERE c.customer_id = 1001
           GROUP BY CASE WHEN f.order_date_key < 20260401 THEN 'Q1' ELSE 'Q2' END, c.customer_city)
SELECT (SELECT customer_city FROM r WHERE qtr = 'Q1') AS q1_city, (SELECT revenue FROM r WHERE qtr = 'Q1') AS q1_revenue,
       (SELECT customer_city FROM r WHERE qtr = 'Q2') AS q2_city, (SELECT revenue FROM r WHERE qtr = 'Q2') AS q2_revenue,
       (SELECT count(*) FROM r) AS city_rows;

-- assert: drill_across_correct
-- ok: drill_across_sales = source_sales AND drill_across_refunds = source_refunds AND customer_a_101_sales = 114 AND customer_a_101_refunds = 57
WITH s AS (SELECT p.product_name, sum(f.net_amount) AS sales FROM fact_sales f JOIN dim_product p USING (product_key) GROUP BY p.product_name),
     r AS (SELECT p.product_name, sum(f.refund_amount) AS refunds FROM fact_returns f JOIN dim_product p USING (product_key) GROUP BY p.product_name),
     x AS (SELECT product_name, s.sales, r.refunds FROM s FULL OUTER JOIN r USING (product_name))
SELECT (SELECT sum(f.net_amount) FROM fact_sales f JOIN dim_customer c USING (customer_key) JOIN dim_product p USING (product_key) WHERE c.customer_id = 1001 AND p.product_id = 101) AS customer_a_101_sales,
       (SELECT sum(f.refund_amount) FROM fact_returns f JOIN dim_customer c USING (customer_key) JOIN dim_product p USING (product_key) WHERE c.customer_id = 1001 AND p.product_id = 101) AS customer_a_101_refunds,
       (SELECT sum(sales) FROM x) AS drill_across_sales,
       (SELECT sum(quantity * unit_price - discount_amount) FROM src_order_lines) AS source_sales,
       (SELECT sum(refunds) FROM x) AS drill_across_refunds,
       (SELECT sum(refund_amount) FROM src_returns) AS source_refunds;

-- assert: fact_to_fact_join_inflates
-- ok: joined_rows = sales_rows * return_rows AND joined_sales_WRONG = true_sales * return_rows AND joined_refunds_WRONG = true_refunds * sales_rows
WITH customer_a_101 AS (
  SELECT c.customer_key, p.product_key FROM dim_customer c, dim_product p
  WHERE c.customer_id = 1001 AND p.product_id = 101),
s AS (SELECT f.* FROM fact_sales f JOIN customer_a_101 USING (customer_key, product_key)),
r AS (SELECT f.* FROM fact_returns f JOIN customer_a_101 USING (customer_key, product_key)),
j AS (SELECT s.net_amount, r.refund_amount FROM s JOIN r USING (customer_key, product_key))
SELECT (SELECT count(*) FROM s) AS sales_rows, (SELECT count(*) FROM r) AS return_rows, (SELECT count(*) FROM j) AS joined_rows,
       (SELECT sum(net_amount) FROM s) AS true_sales, (SELECT sum(net_amount) FROM j) AS joined_sales_WRONG,
       (SELECT sum(refund_amount) FROM r) AS true_refunds, (SELECT sum(refund_amount) FROM j) AS joined_refunds_WRONG;

-- assert: nothing_after_load_date
-- ok: future_ship_keys = 0 AND future_returns = 0 AND future_orders = 0
SELECT (SELECT count(*) FROM fact_sales WHERE ship_date_key > 20260630) AS future_ship_keys,
       (SELECT count(*) FROM fact_returns WHERE return_date_key > 20260630) AS future_returns,
       (SELECT count(*) FROM fact_sales WHERE order_date_key > 20260630) AS future_orders;

-- assert: drill_across_groups_by_durable_key
-- ok: customer_a_sales = 114 AND customer_a_refunds = 57 AND customer_a_versions = 2 AND customer_a_sales_key1 = 169 AND customer_a_sales_key2 = 56 AND customer_a_all_sales = 225 AND drill_rows = expected_rows
-- The on-screen right.sql (standard SQL: explicit GROUP BY, keys only; names joined at the end as labels, current row).
-- Plus why the durable key: Customer A moved -> 2 customer_key versions; grouping by customer_key splits them ($169 / $56).
WITH sales AS (
  SELECT customer_durable_key, product_key, sum(net_amount) AS sales
  FROM fact_sales JOIN dim_customer USING (customer_key)
  GROUP BY customer_durable_key, product_key),
refunds AS (
  SELECT customer_durable_key, product_key, sum(refund_amount) AS refunds
  FROM fact_returns JOIN dim_customer USING (customer_key)
  GROUP BY customer_durable_key, product_key),
x AS (
  SELECT customer_name, product_name, sales, refunds
  FROM sales FULL JOIN refunds USING (customer_durable_key, product_key)
  JOIN dim_customer USING (customer_durable_key)
  JOIN dim_product  USING (product_key)
  WHERE current_row_indicator = 'Current')
SELECT (SELECT sales FROM x WHERE customer_name = 'Customer A' AND product_name LIKE 'Ethiopia%') AS customer_a_sales,
       (SELECT refunds FROM x WHERE customer_name = 'Customer A' AND product_name LIKE 'Ethiopia%') AS customer_a_refunds,
       (SELECT count(*) FROM dim_customer WHERE customer_id = 1001) AS customer_a_versions,
       (SELECT sum(net_amount) FROM fact_sales JOIN dim_customer USING (customer_key) WHERE customer_id = 1001 AND row_effective_date < DATE '2026-04-01') AS customer_a_sales_key1,
       (SELECT sum(net_amount) FROM fact_sales JOIN dim_customer USING (customer_key) WHERE customer_id = 1001 AND row_effective_date >= DATE '2026-04-01') AS customer_a_sales_key2,
       (SELECT sum(net_amount) FROM fact_sales JOIN dim_customer USING (customer_key) WHERE customer_id = 1001) AS customer_a_all_sales,
       (SELECT count(*) FROM x) AS drill_rows,
       (SELECT count(*) FROM (SELECT DISTINCT customer_durable_key, product_key FROM fact_sales JOIN dim_customer USING (customer_key)
                              UNION SELECT DISTINCT customer_durable_key, product_key FROM fact_returns JOIN dim_customer USING (customer_key))) AS expected_rows;

