
{{ config(materialized='table') }}

SELECT
    -- Identifiers
    oi.order_item_id,
    oi.order_id,
    o.restaurant_id,

    -- Product information
    oi.item_name,
    oi.item_category,

    -- Sales measures
    oi.quantity,
    oi.unit_price,
    oi.line_total,

    -- Transaction date
    oi.created_at

FROM {{ source('bronze', 'order_items') }} oi

LEFT JOIN {{ ref('int_orders_enriched') }} o
    ON oi.order_id = o.order_id
