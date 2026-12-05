# Olist data profile (EC-1)

## 1. Table overview

| Table | Rows | Columns | Fully duplicate rows |
|---|---:|---:|---:|
| orders | 99,441 | 8 | 0 |
| order_items | 112,650 | 7 | 0 |
| payments | 103,886 | 5 | 0 |
| reviews | 99,224 | 7 | 0 |
| customers | 99,441 | 5 | 0 |
| products | 32,951 | 9 | 0 |
| sellers | 3,095 | 4 | 0 |
| geolocation | 1,000,163 | 5 | 261,831 |
| category_translation | 71 | 2 | 0 |

**Columns with nulls:**

- orders.order_approved_at: 160 (0.2%)
- orders.order_delivered_carrier_date: 1,783 (1.8%)
- orders.order_delivered_customer_date: 2,965 (3.0%)
- reviews.review_comment_title: 87,656 (88.3%)
- reviews.review_comment_message: 58,247 (58.7%)
- products.product_category_name: 610 (1.9%)
- products.product_name_lenght: 610 (1.9%)
- products.product_description_lenght: 610 (1.9%)
- products.product_photos_qty: 610 (1.9%)
- products.product_weight_g: 2 (0.0%)
- products.product_length_cm: 2 (0.0%)
- products.product_height_cm: 2 (0.0%)
- products.product_width_cm: 2 (0.0%)

## 2. Primary key checks

| Table | Key | Duplicate keys | Unique? |
|---|---|---:|---|
| orders | order_id | 0 | yes |
| order_items | order_id + order_item_id | 0 | yes |
| payments | order_id + payment_sequential | 0 | yes |
| reviews | review_id | 814 | **NO** |
| customers | customer_id | 0 | yes |
| products | product_id | 0 | yes |
| sellers | seller_id | 0 | yes |
| category_translation | product_category_name | 0 | yes |

## 3. Orphan checks (foreign key -> parent)

| Child column | Parent | Orphan values | Null (not counted) |
|---|---|---:|---:|
| order_items.order_id | orders.order_id | 0 | 0 |
| order_items.product_id | products.product_id | 0 | 0 |
| order_items.seller_id | sellers.seller_id | 0 | 0 |
| payments.order_id | orders.order_id | 0 | 0 |
| reviews.order_id | orders.order_id | 0 | 0 |
| orders.customer_id | customers.customer_id | 0 | 0 |
| products.product_category_name | category_translation.product_category_name | 2 | 610 |

## 4. Coverage

- First order: 2016-09-04 21:15:19
- Last order:  2018-10-17 17:30:18

**Orders per month:**

| Month | Orders |
|---|---:|
| 2016-09 | 4 |
| 2016-10 | 324 |
| 2016-12 | 1 |
| 2017-01 | 800 |
| 2017-02 | 1,780 |
| 2017-03 | 2,682 |
| 2017-04 | 2,404 |
| 2017-05 | 3,700 |
| 2017-06 | 3,245 |
| 2017-07 | 4,026 |
| 2017-08 | 4,331 |
| 2017-09 | 4,285 |
| 2017-10 | 4,631 |
| 2017-11 | 7,544 |
| 2017-12 | 5,673 |
| 2018-01 | 7,269 |
| 2018-02 | 6,728 |
| 2018-03 | 7,211 |
| 2018-04 | 6,939 |
| 2018-05 | 6,873 |
| 2018-06 | 6,167 |
| 2018-07 | 6,292 |
| 2018-08 | 6,512 |
| 2018-09 | 16 |
| 2018-10 | 4 |

**Order status mix:**

| Status | Orders | Share |
|---|---:|---:|
| delivered | 96,478 | 97.0% |
| shipped | 1,107 | 1.1% |
| canceled | 625 | 0.6% |
| unavailable | 609 | 0.6% |
| invoiced | 314 | 0.3% |
| processing | 301 | 0.3% |
| created | 5 | 0.0% |
| approved | 2 | 0.0% |

## 5. customer_id vs customer_unique_id

- Distinct customer_id:        99,441
- Distinct customer_unique_id: 96,096
- People with 2+ orders:       2,997 (3.12% of 96,096 buyers)
- Repeat rate if you wrongly use customer_id: 0% (each customer_id has exactly one order)
