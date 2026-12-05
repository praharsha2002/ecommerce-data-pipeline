-- Q4. Where are deliveries late?
-- Late rate and average delay by customer state (delivered orders only),
-- compared with the national rate.
-- Window functions: RANK, AVG() OVER () for the national benchmark
with by_state as (
    select
        customer_state,
        count(*)                                                as delivered_orders,
        avg(is_late::int)                                       as late_rate,
        avg(days_vs_estimate) filter (where is_late)            as avg_days_late,
        avg(delivery_days)                                      as avg_delivery_days
    from marts.fact_orders
    where is_delivered
    group by customer_state
    having count(*) >= 100
),

national as (
    select avg(is_late::int) as national_late_rate
    from marts.fact_orders
    where is_delivered
)

select
    rank() over (order by b.late_rate desc)                     as late_rank,
    b.customer_state,
    b.delivered_orders,
    round(100 * b.late_rate, 1)                                 as late_pct,
    round(100 * (b.late_rate - n.national_late_rate), 1)        as vs_national_pts,
    round(b.avg_days_late, 1)                                   as avg_days_late,
    round(b.avg_delivery_days, 1)                               as avg_delivery_days
from by_state as b
cross join national as n
order by late_rank;