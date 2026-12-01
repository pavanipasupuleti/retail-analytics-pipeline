SELECT * FROM {{ ref('fct_orders') }} WHERE revenue < 0
