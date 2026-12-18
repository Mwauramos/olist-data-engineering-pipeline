select i.order_id, i.order_item_id, o.customer_id, o.order_status, o.order_purchase_at,
       i.product_id, p.product_category_name, t.product_category_name_english,
       i.seller_id, s.seller_state as seller_state,
       i.item_price, i.freight_value, i.item_price + i.freight_value as item_total
from {{ ref('stg_order_items') }} i
join {{ ref('stg_orders') }} o using (order_id)
left join {{ ref('stg_products') }} p using (product_id)
left join {{ ref('stg_sellers') }} s using (seller_id)
left join {{ ref('stg_category_translation') }} t using (product_category_name)
