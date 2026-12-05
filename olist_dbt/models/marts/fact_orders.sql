-- FACT at order grain: one row per order, with money, delivery and review
-- measures rolled up. Use it for trend, delivery, repeat and review questions
-- (Q1, Q4, Q5, Q6).
with orders as (
    select * from {{ ref('stg_orders') }}
),

customers as (
    select * from {{ ref('stg_customers') }}
),

item_totals as (
    select
        order_id,
        count(*)              as items_count,
        sum(price)            as items_value,
        sum(freight_value)    as freight_value,
        sum(item_revenue)     as order_value
    from {{ ref('stg_order_items') }}
    group by 1
),

payment_totals as (
    select order_id, sum(payment_value) as payment_value
    from {{ ref('stg_payments') }}
    group by 1
),

review_scores as (
    -- a few orders have more than one review, so take the average
    select order_id, avg(review_score)::numeric(3, 2) as review_score
    from {{ ref('stg_reviews') }}
    group by 1
)

select
    o.order_id,
    c.customer_unique_id                                        as customer_key,
    to_char(o.purchased_at, 'YYYYMMDD')::int                    as purchase_date_key,
    c.state                                                     as customer_state,
    o.order_status,
    o.counts_as_revenue,
    o.is_delivered,
    o.purchased_at,
    o.delivered_at,
    o.estimated_delivery_at,

    -- money
    coalesce(i.items_count, 0)                                  as items_count,
    coalesce(i.items_value, 0)                                  as items_value,
    coalesce(i.freight_value, 0)                                as freight_value,
    coalesce(i.order_value, 0)                                  as order_value,
    case when o.counts_as_revenue then coalesce(i.order_value, 0) else 0 end
                                                                as revenue,
    p.payment_value,

    -- delivery (only meaningful for delivered orders)
    case when o.is_delivered
         then o.delivered_at::date - o.purchased_at::date end   as delivery_days,
    case when o.is_delivered
         then o.delivered_at::date - o.estimated_delivery_at::date end
                                                                as days_vs_estimate,
    case when o.is_delivered
         then o.delivered_at::date > o.estimated_delivery_at::date end
                                                                as is_late,

    -- review
    r.review_score
from orders as o
join customers as c using (customer_id)
left join item_totals as i using (order_id)
left join payment_totals as p using (order_id)
left join review_scores as r using (order_id)