-- Data quality: no order can be purchased in the future.
-- ERROR severity (the default): a failure blocks the build.
select order_id, purchased_at
from {{ ref('stg_orders') }}
where purchased_at > now()