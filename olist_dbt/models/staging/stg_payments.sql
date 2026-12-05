-- One row per payment on an order (an order can be paid in several parts).
select
    order_id,
    payment_sequential::numeric::int        as payment_sequential,
    payment_type,
    payment_installments::numeric::int      as installments,
    payment_value::numeric(10, 2)           as payment_value
from {{ source('raw', 'payments') }}