SELECT customer_id, customer_unique_id, customer_zip_code_prefix AS zip_prefix,
       INITCAP(TRIM(customer_city)) AS city, UPPER(customer_state) AS state
FROM {{ source('raw', 'customers') }}
