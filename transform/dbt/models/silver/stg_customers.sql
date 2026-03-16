-- ──────────────────────────────────────
-- Silver: stg_customers
-- ──────────────────────────────────────
-- Staging view over silver.customers.
-- Apply light renames / type casts here.

{{ config(materialized='view') }}

SELECT
    customer_id,
    customer_name,
    email,
    region,
    is_active,
    valid_from,
    valid_to
FROM {{ source('silver', 'customers') }}
WHERE is_active = 1
