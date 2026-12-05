-- One row per order. Text -> real timestamps, plus two helper flags.
select
    order_id,
    customer_id,
    order_status,
    order_purchase_timestamp::timestamp       as purchased_at,
    order_approved_at::timestamp              as approved_at,
    order_delivered_carrier_date::timestamp   as shipped_at,
    order_delivered_customer_date::timestamp  as delivered_at,
    order_estimated_delivery_date::timestamp  as estimated_delivery_at,
    order_status = 'delivered'
        and order_delivered_customer_date is not null           as is_delivered,
    order_status not in ('canceled', 'unavailable')             as counts_as_revenue,
    _batch_id
from {{ source('raw', 'orders') }}