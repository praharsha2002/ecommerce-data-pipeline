-- Q3. Which sellers perform best and worst?
-- For sellers with at least 50 orders: revenue, late-delivery rate and average
-- review, ranked, with a performance quartile.
-- Window functions: DENSE_RANK, NTILE
with seller_orders as (
    -- one row per seller per order, so an order with 3 items from the same
    -- seller counts once for late rate and reviews (avoids fan-out)
    select
        i.seller_key,
        i.order_id,
        sum(i.item_revenue)     as revenue,
        bool_or(o.is_late)      as is_late,
        max(o.review_score)     as review_score
    from marts.fact_order_items as i
    join marts.fact_orders as o using (order_id)
    where i.counts_as_revenue
    group by i.seller_key, i.order_id
),

by_seller as (
    select
        seller_key,
        count(*)                                    as orders,
        sum(revenue)                                as revenue,
        avg(is_late::int) filter (where is_late is not null) as late_rate,
        avg(review_score)                           as avg_review
    from seller_orders
    group by seller_key
    having count(*) >= 50
)

select
    dense_rank() over (order by b.revenue desc)          as revenue_rank,
    left(b.seller_key, 8)                                 as seller,
    s.state                                               as seller_state,
    b.orders,
    round(b.revenue, 0)                                   as revenue,
    round(100 * b.late_rate, 1)                           as late_pct,
    round(b.avg_review, 2)                                as avg_review,
    ntile(4) over (order by b.avg_review desc)            as review_quartile  -- 1 = best
from by_seller as b
join marts.dim_seller as s using (seller_key)
order by revenue_rank
limit 15;