SELECT order_id, customer_id, LOWER(order_status) AS order_status,
       order_purchase_timestamp AS purchased_at,
       order_delivered_customer_date AS delivered_at,
       order_estimated_delivery_date AS estimated_at
FROM {{ source('raw', 'orders') }}
QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id
                           ORDER BY order_purchase_timestamp DESC) = 1
