-- Build the retail star schema from src_* (Kimball conventions; see graph claims).
-- Surrogate keys: sequential integers from 1 (Kimball). Special members: -1 Unknown, -2 Guest checkout (not applicable).
-- Load date: the world is as of 2026-06-30 23:59:59; events after it are 'not yet happened' (-1).
-- Portable standard SQL (runbook S8): CAST not ::, explicit GROUP BY, EXTRACT for date keys, recursive CTEs not generate_series,
-- MERGE for snapshot updates. The only engine-specific calls are day/month NAMES and the ISO weekday (no standard function), marked inline.

-- ===== dim_date (role-played below). Smart YYYYMMDD key is allowed for dates. =====
CREATE TABLE dim_date AS
WITH RECURSIVE days (d) AS (
  SELECT DATE '2026-01-01'
  UNION ALL
  SELECT CAST(d + INTERVAL '1' DAY AS DATE) FROM days WHERE d < DATE '2026-12-31')
SELECT CAST(EXTRACT(YEAR FROM d) * 10000 + EXTRACT(MONTH FROM d) * 100 + EXTRACT(DAY FROM d) AS INT) AS date_key,
       d                                            AS full_date,
       dayname(d)                                   AS day_of_week,       -- engine-specific: day name
       CASE WHEN EXTRACT(ISODOW FROM d) >= 6 THEN 'Weekend' ELSE 'Weekday' END AS weekday_indicator,  -- engine-specific: ISO weekday
       monthname(d)                                 AS month_name,        -- engine-specific: month name
       SUBSTRING(CAST(d AS VARCHAR(10)) FROM 1 FOR 7) AS year_month,
       'Q' || CAST(EXTRACT(QUARTER FROM d) AS VARCHAR(1)) AS calendar_quarter,
       CAST(EXTRACT(YEAR FROM d) AS INT)            AS calendar_year,
       -- fiscal year starts July 1; FY named by the year it ends
       'FY' || CAST(CAST(EXTRACT(YEAR FROM d) AS INT) + CASE WHEN EXTRACT(MONTH FROM d) >= 7 THEN 1 ELSE 0 END AS VARCHAR(4)) AS fiscal_year,
       coalesce(h.holiday_name, 'Not a holiday')    AS holiday_name,
       CASE WHEN h.holiday_name IS NULL THEN 'Non-holiday' ELSE 'Holiday' END AS holiday_indicator
FROM days
LEFT JOIN src_holidays h ON h.holiday_date = days.d;
INSERT INTO dim_date VALUES (-1, NULL, 'Unknown', 'Unknown', 'Unknown', 'Unknown', 'Unknown', NULL, 'Unknown', 'Unknown', 'Unknown');

-- Role-playing views: one physical date dimension, uniquely named columns per role.
CREATE VIEW dim_order_date AS SELECT date_key AS order_date_key, full_date AS order_date, year_month AS order_month, day_of_week AS order_day_of_week FROM dim_date;
CREATE VIEW dim_ship_date  AS SELECT date_key AS ship_date_key,  full_date AS ship_date,  year_month AS ship_month,  day_of_week AS ship_day_of_week  FROM dim_date;

-- ===== dim_product: flattened 3-level hierarchy =====
CREATE TABLE dim_product AS
SELECT CAST(row_number() OVER (ORDER BY p.product_id) AS INT) AS product_key,
       p.product_id, p.sku, p.product_name, s.subcategory_name, c.category_name
FROM src_products p
JOIN src_subcategories s USING (subcategory_id)
JOIN src_categories c USING (category_id);
INSERT INTO dim_product VALUES (-1, NULL, 'Unknown', 'Unknown product', 'Unknown', 'Unknown');  -- default row: no source record, so no natural key

-- Same information as a snowflake (for the contrast demo only).
CREATE TABLE snow_category AS SELECT category_id AS category_key, category_name FROM src_categories;
CREATE TABLE snow_subcategory AS SELECT subcategory_id AS subcategory_key, subcategory_name, category_id AS category_key FROM src_subcategories;
CREATE TABLE snow_product AS
SELECT d.product_key, d.product_name, p.subcategory_id AS subcategory_key
FROM dim_product d JOIN src_products p USING (product_id);

-- ===== dim_store: flattened geography =====
CREATE TABLE dim_store AS
SELECT CAST(row_number() OVER (ORDER BY st.store_id) AS INT) AS store_key,
       st.store_id, st.store_name, c.city_name AS store_city, s.state_code AS store_state, r.region_name AS store_region
FROM src_stores st JOIN src_cities c USING (city_id) JOIN src_states s USING (state_id) JOIN src_regions r USING (region_id);

-- ===== dim_customer: Type 2 on city/segment, durable key per natural key =====
CREATE TABLE dim_customer AS
WITH h AS (
  SELECT h.*, lead(valid_from) OVER (PARTITION BY customer_id ORDER BY valid_from) AS next_from
  FROM src_customer_history h)
SELECT CAST(row_number() OVER (ORDER BY h.customer_id, h.valid_from) AS INT) AS customer_key,
       CAST(dense_rank() OVER (ORDER BY h.customer_id) AS INT)               AS customer_durable_key,
       h.customer_id,
       c.customer_name,
       ci.city_name AS customer_city, s.state_code AS customer_state, r.region_name AS customer_region,
       CASE h.segment_code WHEN 'R' THEN 'Retail' WHEN 'W' THEN 'Wholesale' ELSE 'Unknown' END AS customer_segment,
       h.valid_from                                                  AS row_effective_date,
       CAST(coalesce(h.next_from - INTERVAL '1' DAY, DATE '9999-12-31') AS DATE) AS row_expiration_date,
       CASE WHEN h.next_from IS NULL THEN 'Current' ELSE 'Expired' END AS current_row_indicator
FROM h
JOIN src_customers c USING (customer_id)
JOIN src_cities ci ON ci.city_id = h.city_id
JOIN src_states s ON s.state_id = ci.state_id
JOIN src_regions r ON r.region_id = s.region_id;
INSERT INTO dim_customer VALUES (-1, -1, NULL, 'Unknown customer', 'Unknown', 'Unknown', 'Unknown', 'Unknown', DATE '1900-01-01', DATE '9999-12-31', 'Current');
INSERT INTO dim_customer VALUES (-2, -2, NULL, 'Guest checkout', 'Not applicable', 'Not applicable', 'Not applicable', 'Not applicable', DATE '1900-01-01', DATE '9999-12-31', 'Current');

-- ===== dim_order_profile: junk dimension, only combinations that occur =====
CREATE TABLE dim_order_profile AS
SELECT CAST(row_number() OVER (ORDER BY payment_type_code, is_gift, coupon_used) AS INT) AS order_profile_key,
       CASE payment_type_code WHEN 'CC' THEN 'Credit card' WHEN 'CA' THEN 'Cash' WHEN 'GC' THEN 'Gift card' END AS payment_type,
       CASE is_gift WHEN 'Y' THEN 'Gift order' ELSE 'Not a gift' END AS gift_status,
       CASE WHEN coupon_used THEN 'Coupon used' ELSE 'No coupon' END AS coupon_status,
       payment_type_code, is_gift, coupon_used
FROM (SELECT DISTINCT payment_type_code, is_gift, coupon_code IS NOT NULL AS coupon_used FROM src_orders);

-- ===== dim_promotion =====
CREATE TABLE dim_promotion AS
SELECT CAST(row_number() OVER (ORDER BY promotion_name) AS INT) AS promotion_key, promotion_name
FROM (SELECT DISTINCT promotion_name FROM src_promotions);

-- ===== fact_sales: grain = one row per order line =====
CREATE TABLE fact_sales AS
SELECT CAST(EXTRACT(YEAR FROM o.ordered_at) * 10000 + EXTRACT(MONTH FROM o.ordered_at) * 100 + EXTRACT(DAY FROM o.ordered_at) AS INT) AS order_date_key,
       CASE WHEN o.shipped_at <= TIMESTAMP '2026-06-30 23:59:59' THEN CAST(EXTRACT(YEAR FROM o.shipped_at) * 10000 + EXTRACT(MONTH FROM o.shipped_at) * 100 + EXTRACT(DAY FROM o.shipped_at) AS INT) ELSE -1 END AS ship_date_key,
       CASE WHEN o.customer_id IS NULL THEN -2 ELSE coalesce(dc.customer_key, -1) END AS customer_key,
       dp.product_key, ds.store_key, op.order_profile_key,
       o.order_number,                                 -- degenerate dimension
       l.line_number,
       l.quantity,
       l.quantity * l.unit_price                       AS gross_amount,
       l.discount_amount,
       l.quantity * l.unit_price - l.discount_amount   AS net_amount
FROM src_order_lines l
JOIN src_orders o USING (order_number)
JOIN dim_product dp ON dp.product_id = l.product_id
JOIN dim_store ds ON ds.store_id = o.store_id
JOIN dim_order_profile op ON op.payment_type_code = o.payment_type_code AND op.is_gift = o.is_gift
                         AND op.coupon_used = (o.coupon_code IS NOT NULL)
LEFT JOIN dim_customer dc ON dc.customer_id = o.customer_id
     AND CAST(o.ordered_at AS DATE) BETWEEN dc.row_effective_date AND dc.row_expiration_date;

-- ===== fact_returns: grain = one row per return line (conformed dims) =====
CREATE TABLE fact_returns AS
SELECT CAST(EXTRACT(YEAR FROM r.return_date) * 10000 + EXTRACT(MONTH FROM r.return_date) * 100 + EXTRACT(DAY FROM r.return_date) AS INT) AS return_date_key,
       CASE WHEN o.customer_id IS NULL THEN -2 ELSE coalesce(dc.customer_key, -1) END AS customer_key,
       dp.product_key, ds.store_key,
       r.order_number, r.return_number,
       r.return_quantity, r.refund_amount
FROM src_returns r
JOIN src_order_lines l USING (order_number, line_number)
JOIN src_orders o USING (order_number)
JOIN dim_product dp ON dp.product_id = l.product_id
JOIN dim_store ds ON ds.store_id = o.store_id
LEFT JOIN dim_customer dc ON dc.customer_id = o.customer_id
     AND r.return_date BETWEEN dc.row_effective_date AND dc.row_expiration_date;

-- ===== fact_loyalty_monthly: periodic snapshot, one row per customer per month-end (dense) =====
CREATE TABLE fact_loyalty_monthly AS
WITH RECURSIVE month_starts (m) AS (
  SELECT DATE '2026-01-01'
  UNION ALL
  SELECT CAST(m + INTERVAL '1' MONTH AS DATE) FROM month_starts WHERE m < DATE '2026-06-01'),
months AS (SELECT CAST(m + INTERVAL '1' MONTH - INTERVAL '1' DAY AS DATE) AS month_end FROM month_starts),
cust AS (SELECT DISTINCT customer_id FROM src_customers)
SELECT CAST(EXTRACT(YEAR FROM m.month_end) * 10000 + EXTRACT(MONTH FROM m.month_end) * 100 + EXTRACT(DAY FROM m.month_end) AS INT) AS month_end_date_key,
       dc.customer_key,
       CAST(coalesce(sum(l.points) FILTER (WHERE l.txn_date <= m.month_end), 0) AS INT) AS points_balance,
       CAST(coalesce(sum(l.points) FILTER (WHERE l.txn_type = 'earn' AND EXTRACT(YEAR FROM l.txn_date) = EXTRACT(YEAR FROM m.month_end)
                                                AND EXTRACT(MONTH FROM l.txn_date) = EXTRACT(MONTH FROM m.month_end)), 0) AS INT) AS points_earned
FROM months m CROSS JOIN cust c
JOIN dim_customer dc ON dc.customer_id = c.customer_id AND m.month_end BETWEEN dc.row_effective_date AND dc.row_expiration_date
LEFT JOIN src_loyalty_ledger l ON l.customer_id = c.customer_id
GROUP BY m.month_end, dc.customer_key;

-- ===== fact_promotion_coverage: factless, one row per promoted product per day =====
CREATE TABLE fact_promotion_coverage AS
SELECT dd.date_key, dp.product_key, pr.promotion_key
FROM src_promotions p
JOIN dim_product dp USING (product_id)
JOIN dim_promotion pr USING (promotion_name)
JOIN dim_date dd ON dd.full_date BETWEEN p.start_date AND p.end_date;   -- one row per promoted product per day

-- ===== fact_order_fulfillment: accumulating snapshot, one row per order, updated per load =====
-- Each ETL load reads its watermark from etl_load (standard SQL; no engine macros). The demo loads "as of" two
-- dates and MERGEs the second load into the first, so rows are UPDATEd in place (the accumulating-snapshot pattern).
CREATE TABLE etl_load (load_ts TIMESTAMP);
INSERT INTO etl_load VALUES (TIMESTAMP '2026-06-30 23:59:59');
CREATE VIEW fulfillment_load AS
SELECT o.order_number,
       CASE WHEN o.customer_id IS NULL THEN -2 ELSE coalesce(dc.customer_key, -1) END AS customer_key,
       ds.store_key,
       CAST(EXTRACT(YEAR FROM o.ordered_at) * 10000 + EXTRACT(MONTH FROM o.ordered_at) * 100 + EXTRACT(DAY FROM o.ordered_at) AS INT)                        AS order_date_key,
       CASE WHEN o.shipped_at <= w.load_ts THEN CAST(EXTRACT(YEAR FROM o.shipped_at) * 10000 + EXTRACT(MONTH FROM o.shipped_at) * 100 + EXTRACT(DAY FROM o.shipped_at) AS INT) ELSE -1 END   AS ship_date_key,
       CASE WHEN o.delivered_at <= w.load_ts THEN CAST(EXTRACT(YEAR FROM o.delivered_at) * 10000 + EXTRACT(MONTH FROM o.delivered_at) * 100 + EXTRACT(DAY FROM o.delivered_at) AS INT) ELSE -1 END AS delivered_date_key,
       CASE WHEN o.shipped_at <= w.load_ts THEN CAST(o.shipped_at AS DATE) - CAST(o.ordered_at AS DATE) END   AS days_order_to_ship,
       CASE WHEN o.delivered_at <= w.load_ts THEN CAST(o.delivered_at AS DATE) - CAST(o.ordered_at AS DATE) END AS days_order_to_delivery
FROM src_orders o
CROSS JOIN etl_load w
JOIN dim_store ds ON ds.store_id = o.store_id
LEFT JOIN dim_customer dc ON dc.customer_id = o.customer_id AND CAST(o.ordered_at AS DATE) BETWEEN dc.row_effective_date AND dc.row_expiration_date
WHERE o.ordered_at <= w.load_ts;
