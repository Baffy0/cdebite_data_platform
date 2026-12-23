
{{ config(materialized='table') }}

SELECT
    order_id,
    placed_at,
    restaurant_id,
    customer_id,
    order_status,

    subtotal_amount,
    delivery_fee,
    discount_amount,
    total_amount,

    CASE
        WHEN LOWER(TRIM(order_status)) = 'delivered'
            THEN TRUE
        ELSE FALSE
    END AS is_completed_order

FROM {{ ref('fact_orders') }}
