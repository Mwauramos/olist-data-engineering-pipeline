select
    order_id,
    customer_id,
    lower(trim(order_status)) as order_status,
    nullif(order_purchase_timestamp, '')::timestamp as order_purchase_at,
    nullif(order_approved_at, '')::timestamp as order_approved_at,
    nullif(order_delivered_carrier_date, '')::timestamp as delivered_to_carrier_at,
    nullif(order_delivered_customer_date, '')::timestamp as delivered_to_customer_at,
    nullif(order_estimated_delivery_date, '')::timestamp as estimated_delivery_at
from {{ source('raw', 'orders') }}
