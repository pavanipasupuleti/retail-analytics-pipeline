SELECT order_date, state, COUNT(*) AS orders, SUM(revenue) AS revenue
FROM {{ ref('fct_orders') }}
WHERE order_status NOT IN ('canceled', 'unavailable')
GROUP BY order_date, state
