-- Q6. Do late deliveries hurt reviews?
-- Average review and share of 1-star reviews by how late (or early) the order
-- arrived. A steady drop as lateness grows is stronger evidence than one average.
-- Window functions: SUM() OVER () for each bucket's share of orders
with bucketed as (
    select
        case
            when days_vs_estimate <= 0  then '1. On time or early'
            when days_vs_estimate <= 3  then '2. 1-3 days late'
            when days_vs_estimate <= 7  then '3. 4-7 days late'
            when days_vs_estimate <= 14 then '4. 8-14 days late'
            else                             '5. 15+ days late'
        end                     as delivery_bucket,
        review_score
    from marts.fact_orders
    where is_delivered and review_score is not null
)

select
    delivery_bucket,
    count(*)                                                    as orders,
    round(100.0 * count(*) / sum(count(*)) over (), 1)          as share_of_orders_pct,
    round(avg(review_score), 2)                                 as avg_review,
    round(100.0 * avg((review_score = 1)::int), 1)              as one_star_pct
from bucketed
group by delivery_bucket
order by delivery_bucket;