-- Q1. How are sales trending?
-- Monthly revenue, orders and AOV, with month-over-month growth,
-- a 3-month moving average and a running total.
-- Window functions: LAG, AVG() OVER (ROWS ...), SUM() OVER (ORDER BY ...)
with monthly as (
    select
        d.year_month,
        count(*)                                        as orders,
        sum(f.revenue)                                  as revenue
    from marts.fact_orders as f
    join marts.dim_date as d on d.date_key = f.purchase_date_key
    where f.counts_as_revenue
      and d.date_day between '2017-01-01' and '2018-08-31'   -- full months only (EC-1)
    group by d.year_month
)

select
    year_month,
    orders,
    round(revenue, 0)                                               as revenue,
    round(revenue / orders, 2)                                      as aov,
    round(100.0 * (revenue - lag(revenue) over (order by year_month))
          / lag(revenue) over (order by year_month), 1)             as mom_growth_pct,
    round(avg(revenue) over (order by year_month
                             rows between 2 preceding and current row), 0)
                                                                    as revenue_3m_avg,
    round(sum(revenue) over (order by year_month), 0)               as running_revenue
from monthly
order by year_month;