select
    product_id,
    nullif(product_category_name, '') as product_category_name,
    nullif(product_name_lenght, '')::integer as product_name_length,
    nullif(product_description_lenght, '')::integer as product_description_length,
    nullif(product_photos_qty, '')::integer as product_photos_qty,
    nullif(product_weight_g, '')::integer as product_weight_g,
    nullif(product_length_cm, '')::numeric(10,2) as product_length_cm,
    nullif(product_height_cm, '')::numeric(10,2) as product_height_cm,
    nullif(product_width_cm, '')::numeric(10,2) as product_width_cm
from {{ source('raw', 'products') }}
