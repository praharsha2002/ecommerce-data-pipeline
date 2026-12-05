# Data dictionary: Olist Brazilian E-Commerce

| Table | Rows | One row = | Key |
|---|---:|---|---|
| orders | 99,441 | one order | order_id |
| order_items | 112,650 | one item in an order | order_id + order_item_id |
| payments | 103,886 | one payment on an order | order_id + payment_sequential |
| reviews | 99,224 | one review linked to one order | review_id + order_id (review_id alone is NOT unique) |
| customers | 99,441 | one customer **per order** | customer_id (person = customer_unique_id) |
| products | 32,951 | one product | product_id |
| sellers | 3,095 | one seller | seller_id |
| geolocation | 1,000,163 | one zip-prefix coordinate (many per zip) | none |
| category_translation | 71 | Portuguese → English category | product_category_name |

## Profile findings (EC-1)
- **review_id is not unique:** 814 duplicates, so the grain is review + order.
- **Categories:** 610 products (1.9%) have no category; 2 categories have no English name. Both get a fallback in dbt.
- **Customers:** 99,441 customer_ids but 96,096 real people (customer_unique_id). 2,997 people (3.12%) ordered 2+ times. Using customer_id would show 0% repeat purchases.
- **Geolocation:** 261,831 fully duplicate rows (26%). Deduplicate to one coordinate per zip prefix before joining.
- **Delivery dates:** 2,965 orders (3.0%) have no customer delivery date, mostly orders not delivered. Late-delivery metrics use delivered orders only.
- **Coverage:** 2016-09-04 to 2018-10-17. Sep–Dec 2016 and Sep–Oct 2018 are partial (Nov 2016 has no orders). Trend analysis uses Jan 2017 – Aug 2018.
- **Status:** delivered 97.0%; canceled 0.6%; unavailable 0.6%. Canceled and unavailable orders (1,234) are excluded from revenue.
- **Seasonality:** Nov 2017 is the peak month (7,544 orders, Black Friday).
- **Column typos:** product_name_lenght, product_description_lenght. Rename in dbt staging.
- **Referential integrity:** all order, product, seller and customer foreign keys match (0 orphans).