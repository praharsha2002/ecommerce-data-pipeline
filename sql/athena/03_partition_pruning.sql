-- EC-8: partition pruning. orders is partitioned by purchase_year.
-- All years:   99,441 orders, 3.21 MB scanned
-- 2018 only:   54,011 orders, 1.75 MB scanned (45% less: the 2016/2017 folders are skipped)
SELECT count(DISTINCT order_id) FROM orders;

SELECT count(DISTINCT order_id) FROM orders WHERE purchase_year = '2018';