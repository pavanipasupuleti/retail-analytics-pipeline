SELECT p.product_id,
       COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category
FROM {{ source('raw', 'products') }} p
LEFT JOIN {{ source('raw', 'category_translation') }} t
  ON p.product_category_name = t.product_category_name
