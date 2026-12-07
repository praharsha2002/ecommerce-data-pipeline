-- EC-8: reconcile the S3 lake (Glue/Athena, database olist_curated) with the source CSVs.
-- Result: all 9 tables match EC-1 exactly (reviews 99,224 = line breaks preserved by Parquet).
SELECT 'orders' AS table_name, count(*) AS row_count FROM orders
UNION ALL SELECT 'customers', count(*) FROM customers
UNION ALL SELECT 'order_items', count(*) FROM order_items
UNION ALL SELECT 'payments', count(*) FROM payments
UNION ALL SELECT 'reviews', count(*) FROM reviews
UNION ALL SELECT 'products', count(*) FROM products
UNION ALL SELECT 'sellers', count(*) FROM sellers
UNION ALL SELECT 'geolocation', count(*) FROM geolocation
UNION ALL SELECT 'category_translation', count(*) FROM category_translation