-- EC-8: the same question on raw CSV vs curated Parquet.
-- CSV:      16.84 MB scanned (reads every column)
-- Parquet:  17.96 KB scanned (reads only order_status), about 940x less, identical answer.
-- Note: Athena bills a 10 MB minimum per query; the saving matters at scale.
CREATE DATABASE IF NOT EXISTS olist_raw;

CREATE EXTERNAL TABLE IF NOT EXISTS olist_raw.orders_csv (
    order_id                      string,
    customer_id                   string,
    order_status                  string,
    order_purchase_timestamp      string,
    order_approved_at             string,
    order_delivered_carrier_date  string,
    order_delivered_customer_date string,
    order_estimated_delivery_date string
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"')
LOCATION 's3://YOUR-BUCKET/raw/orders/'
TBLPROPERTIES ('skip.header.line.count' = '1');

SELECT order_status, count(*) FROM olist_raw.orders_csv GROUP BY 1;

SELECT order_status, count(*) FROM olist_curated.orders GROUP BY 1;