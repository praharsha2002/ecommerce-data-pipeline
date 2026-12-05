-- One row per item in an order.
select
    order_id,
    order_item_id::numeric::int           as order_item_id,
    product_id,
    seller_id,
    shipping_limit_date::timestamp        as shipping_limit_at,
    price::numeric(10, 2)                 as price,
    freight_value::numeric(10, 2)         as freight_value,
    price::numeric(10, 2)
      + freight_value::numeric(10, 2)     as item_revenue
from {{ source('raw', 'order_items') }}