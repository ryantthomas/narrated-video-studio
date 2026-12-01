WITH sales AS (
  SELECT customer_durable_key, product_key,
         sum(net_amount) AS sales
  FROM fact_sales JOIN dim_customer USING (customer_key)
  GROUP BY customer_durable_key, product_key),
refunds AS (
  SELECT customer_durable_key, product_key,
         sum(refund_amount) AS refunds
  FROM fact_returns JOIN dim_customer USING (customer_key)
  GROUP BY customer_durable_key, product_key)
SELECT customer_name, product_name, sales, refunds
FROM sales FULL JOIN refunds USING (customer_durable_key, product_key)
JOIN dim_customer USING (customer_durable_key)
JOIN dim_product  USING (product_key)
WHERE current_row_indicator = 'Current'
  AND customer_name = 'Customer A' AND product_name LIKE 'Ethiopia%';