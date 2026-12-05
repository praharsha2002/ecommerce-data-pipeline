-- One row per product.
select
    product_id                  as product_key,
    category_name,
    category_name_pt,
    product_name_length,
    product_description_length,
    photos_qty,
    weight_g,
    length_cm,
    height_cm,
    width_cm
from {{ ref('stg_products') }}