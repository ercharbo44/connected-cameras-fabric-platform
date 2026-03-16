-- ──────────────────────────────────────
-- Gold: fct_orders
-- ──────────────────────────────────────
-- Order fact table joining to dim_customers.

{{ config(materialized='table') }}

SELECT
    o.order_id,
    o.customer_id,
    o.product_id,
    o.order_date,
    o.quantity,
    o.unit_price,
    o.line_total,
    c.region AS customer_region
FROM {{ ref('stg_orders') }} o
LEFT JOIN {{ ref('dim_customers') }} c
    ON o.customer_id = c.customer_id
