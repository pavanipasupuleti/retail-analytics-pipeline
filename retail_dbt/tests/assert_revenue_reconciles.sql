WITH a AS (
  SELECT SUM(revenue) AS total FROM {{ ref('mart_daily_sales') }}
), b AS (
  SELECT SUM(i.price) AS total
  FROM {{ ref('stg_order_items') }} i
  JOIN {{ ref('stg_orders') }} o ON i.order_id = o.order_id
  WHERE o.order_status NOT IN ('canceled', 'unavailable')
)
SELECT a.total AS mart_total, b.total AS source_total
FROM a CROSS JOIN b
WHERE a.total <> b.total
