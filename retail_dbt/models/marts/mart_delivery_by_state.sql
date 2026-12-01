SELECT state, COUNT(*) AS delivered_orders, COUNT_IF(is_late) AS late_orders,
       AVG(delivery_days) AS avg_delivery_days
FROM {{ ref('fct_orders') }}
WHERE order_status = 'delivered' AND is_late IS NOT NULL
GROUP BY state
