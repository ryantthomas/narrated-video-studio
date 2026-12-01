SELECT sum(s.net_amount)    AS sales,
       sum(r.refund_amount) AS refunds
FROM fact_sales s
JOIN fact_returns r USING (customer_key, product_key)
JOIN dim_customer c USING (customer_key)
JOIN dim_product  p USING (product_key)
WHERE c.customer_name = 'Customer A'
  AND p.product_name LIKE 'Ethiopia%';