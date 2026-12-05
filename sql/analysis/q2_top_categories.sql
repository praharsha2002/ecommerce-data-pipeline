-- Q2. Which categories sell most?
-- Revenue by category with rank, share of total and cumulative share (Pareto).
-- Window functions: RANK, SUM() OVER () for the grand total, running SUM
with by_category as (
    select
        p.category_name,
        count(*)                as items_sold,
        sum(f.item_revenue)     as revenue
    from marts.fact_order_items as f
    join marts.dim_product as p on p.product_key = f.product_key
    where f.counts_as_revenue
    group by p.category_name
),

ranked as (
    select
        category_name,
        items_sold,
        revenue,
        rank() over (order by revenue desc)                         as revenue_rank,
        100.0 * revenue / sum(revenue) over ()                      as share_pct,
        100.0 * sum(revenue) over (order by revenue desc
                                   rows between unbounded preceding and current row)
              / sum(revenue) over ()                                as cumulative_share_pct
    from by_category
)

select
    revenue_rank,
    category_name,
    items_sold,
    round(revenue, 0)                as revenue,
    round(share_pct, 1)              as share_pct,
    round(cumulative_share_pct, 1)   as cumulative_share_pct
from ranked
where revenue_rank <= 10
order by revenue_rank;