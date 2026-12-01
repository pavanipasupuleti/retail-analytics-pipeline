WITH items AS (
  SELECT order_id, SUM(price) AS revenue, SUM(freight_value) AS freight
  FROM {{ ref('stg_order_items') }} GROUP BY order_id
), pay AS (
  SELECT order_id, SUM(payment_value) AS paid
  FROM {{ ref('stg_payments') }} GROUP BY order_id
)
SELECT o.order_id, o.customer_id, c.state, o.order_status,
       o.purchased_at::DATE AS order_date,
       COALESCE(i.revenue, 0) AS revenue,
       COALESCE(i.freight, 0) AS freight,
       COALESCE(p.paid, 0) AS paid,
       DATEDIFF('day', o.purchased_at, o.delivered_at) AS delivery_days,
       IFF(o.delivered_at IS NULL, NULL,
           o.delivered_at::DATE > o.estimated_at::DATE) AS is_late
FROM {{ ref('stg_orders') }} o
JOIN {{ ref('dim_customers') }} c ON o.customer_id = c.customer_id
LEFT JOIN items i ON o.order_id = i.order_id
LEFT JOIN pay p ON o.order_id = p.order_id
