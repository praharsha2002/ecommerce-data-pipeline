-- Data quality monitor: orders marked 'delivered' should have a delivery date.
-- A few source rows break this rule, so it WARNS (tracked, visible) instead of failing.
{{ config(severity = 'warn') }}

select order_id, order_status
from {{ ref('stg_orders') }}
where order_status = 'delivered'
  and delivered_at is null