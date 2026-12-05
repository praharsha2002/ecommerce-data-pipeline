-- Reconciliation: no money may be lost or double-counted between layers.
-- Total item revenue must match across staging, fact_order_items and fact_orders.
with totals as (
    select
        (select sum(item_revenue) from {{ ref('stg_order_items') }})  as staging_total,
        (select sum(item_revenue) from {{ ref('fact_order_items') }}) as items_fact_total,
        (select sum(order_value)  from {{ ref('fact_orders') }})      as orders_fact_total
)
select *
from totals
where staging_total <> items_fact_total
   or staging_total <> orders_fact_total