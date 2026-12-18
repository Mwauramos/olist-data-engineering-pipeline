select
    order_id,
    payment_sequential::integer as payment_sequential,
    lower(trim(payment_type)) as payment_type,
    nullif(payment_installments, '')::integer as payment_installments,
    nullif(payment_value, '')::numeric(12,2) as payment_value
from {{ source('raw', 'order_payments') }}
