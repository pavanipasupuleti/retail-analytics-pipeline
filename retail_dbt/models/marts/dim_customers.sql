{{ config(post_hook=[
  "ALTER TABLE {{ this }} MODIFY COLUMN customer_unique_id SET MASKING POLICY RETAIL_DB.GOVERNANCE.MASK_PII",
  "ALTER TABLE {{ this }} MODIFY COLUMN zip_prefix SET MASKING POLICY RETAIL_DB.GOVERNANCE.MASK_PII"
]) }}

SELECT customer_id, customer_unique_id, zip_prefix, city, state
FROM {{ ref('stg_customers') }}
