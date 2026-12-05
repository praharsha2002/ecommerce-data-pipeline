-- Q5. Do customers come back?
-- Repeat rate, and how long repeat customers take to place their 2nd order.
-- Window functions: ROW_NUMBER, LAG (per customer, with PARTITION BY)
with customer_orders as (
    select
        customer_key,
        purchased_at,
        row_number() over (partition by customer_key order by purchased_at)    as order_number,
        lag(purchased_at) over (partition by customer_key order by purchased_at) as previous_order_at
    from marts.fact_orders
),

second_orders as (
    select
        customer_key,
        extract(epoch from purchased_at - previous_order_at) / 86400.0  as days_to_second
    from customer_orders
    where order_number = 2
)

select
    (select count(*) from marts.dim_customer)                                     as customers,
    (select count(*) from marts.dim_customer where is_repeat_customer)            as repeat_customers,
    round(100.0 * (select count(*) from marts.dim_customer where is_repeat_customer)
          / (select count(*) from marts.dim_customer), 2)                          as repeat_rate_pct,
    round(avg(days_to_second)::numeric, 0)                                        as avg_days_to_2nd,
    round((percentile_cont(0.5) within group (order by days_to_second))::numeric, 0)
                                                                                  as median_days_to_2nd,
    round(100.0 * avg((days_to_second < 1)::int), 1)                              as pct_2nd_same_day
from second_orders;