-- Data quality monitor: what the customer paid should equal items + freight.
-- Differences can be legitimate (vouchers, instalment interest), so it WARNS
-- when more than 1% of orders differ by over R$1, and lists them for review.
{{ config(severity = 'warn', warn_if = '>' ~ var('payment_mismatch_threshold', 1000)) }}

select order_id, order_value, payment_value,
       payment_value - order_value as difference
from {{ ref('fact_orders') }}
where payment_value is not null
  and abs(payment_value - order_value) > 1