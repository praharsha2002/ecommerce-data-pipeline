-- One row per REAL customer (customer_unique_id), not per order.
-- This is the EC-1 "customer_id trap" fixed in the model itself.
with orders as (
    select o.order_id, o.purchased_at, c.customer_unique_id,
           c.zip_code_prefix, c.city, c.state
    from {{ ref('stg_orders') }} as o
    join {{ ref('stg_customers') }} as c using (customer_id)
),

latest_address as (
    -- the address from each person's most recent order
    select distinct on (customer_unique_id)
        customer_unique_id, zip_code_prefix, city, state
    from orders
    order by customer_unique_id, purchased_at desc
),

order_stats as (
    select
        customer_unique_id,
        count(*)            as total_orders,
        min(purchased_at)   as first_order_at,
        max(purchased_at)   as last_order_at
    from orders
    group by 1
)

select
    s.customer_unique_id      as customer_key,
    a.zip_code_prefix,
    a.city,
    a.state,
    s.total_orders,
    s.first_order_at,
    s.last_order_at,
    s.total_orders >= 2       as is_repeat_customer
from order_stats as s
join latest_address as a using (customer_unique_id)