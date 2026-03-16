-- ──────────────────────────────────────
-- Gold: dim_customers
-- ──────────────────────────────────────
-- Star schema customer dimension.

{{ config(materialized='table') }}

SELECT
    customer_id,
    customer_name,
    email,
    region
FROM {{ ref('stg_customers') }}
