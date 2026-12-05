-- FACT at the finest grain: one row per item sold.
-- Use it for product, category and seller questions (Q2, Q3).
with items as (
    select * from {{ ref('stg_order_items') }}
),

orders as (
    select * from {{ ref('stg_orders') }}
),

customers as (
    select * from {{ ref('stg_customers') }}
)

select
    i.order_id,
    i.order_item_id,
    c.customer_unique_id                                   as customer_key,
    i.product_id                                           as product_key,
    i.seller_id                                            as seller_key,
    to_char(o.purchased_at, 'YYYYMMDD')::int               as purchase_date_key,
    o.order_status,
    o.counts_as_revenue,
    i.price,
    i.freight_value,
    i.item_revenue
from items as i
join orders as o using (order_id)
join customers as c using (customer_id)