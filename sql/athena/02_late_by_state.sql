-- EC-8: the EC-6 Q4 answer recomputed in Athena (Trino) on the S3 lake.
-- Cross-platform reconciliation: should match the PostgreSQL result (AL 21.4%).
SELECT
    c.customer_state,
    count(*)                                                        AS delivered_orders,
    round(100.0 * avg(CASE WHEN date(o.order_delivered_customer_date)
                                > date(o.order_estimated_delivery_date)
                           THEN 1 ELSE 0 END), 1)                   AS late_pct
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state
HAVING count(*) >= 100
ORDER BY late_pct DESC
LIMIT 5