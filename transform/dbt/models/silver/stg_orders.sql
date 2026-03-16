-- ──────────────────────────────────────
-- Silver: stg_orders
-- ──────────────────────────────────────

{{ config(materialized='view') }}

SELECT
    order_id,
    customer_id,
    product_id,
    order_date,
    quantity,
    unit_price,
    (quantity * unit_price) AS line_total
FROM {{ source('silver', 'orders') }}
