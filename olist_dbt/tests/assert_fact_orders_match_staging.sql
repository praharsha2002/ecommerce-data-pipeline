-- Reconciliation: the fact table must have exactly one row per staged order.
-- Returns a row (= test fails) if the counts differ.
select
    (select count(*) from {{ ref('stg_orders') }})  as staging_orders,
    (select count(*) from {{ ref('fact_orders') }}) as fact_orders
where (select count(*) from {{ ref('stg_orders') }})
   <> (select count(*) from {{ ref('fact_orders') }})