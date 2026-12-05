-- One row per product. Fixes the "lenght" typos and gives every product
-- an English category: translation -> Portuguese name -> 'unknown'.
select
    p.product_id,
    p.product_category_name                         as category_name_pt,
    coalesce(t.product_category_name_english,
             p.product_category_name,
             'unknown')                             as category_name,
    p.product_name_lenght::numeric::int             as product_name_length,
    p.product_description_lenght::numeric::int      as product_description_length,
    p.product_photos_qty::numeric::int              as photos_qty,
    p.product_weight_g::numeric                     as weight_g,
    p.product_length_cm::numeric                    as length_cm,
    p.product_height_cm::numeric                    as height_cm,
    p.product_width_cm::numeric                     as width_cm
from {{ source('raw', 'products') }} as p
left join {{ source('raw', 'category_translation') }} as t
    on p.product_category_name = t.product_category_name