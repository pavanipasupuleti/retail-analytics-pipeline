SELECT o.state, p.category, SUM(i.price) AS revenue
FROM {{ ref('stg_order_items') }} i
JOIN {{ ref('fct_orders') }} o ON i.order_id = o.order_id
JOIN {{ ref('stg_products') }} p ON i.product_id = p.product_id
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY o.state, p.category
