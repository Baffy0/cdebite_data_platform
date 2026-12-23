{{
    config(
        materialized='view'
    )
}}

WITH payments AS (

    SELECT *
    FROM {{ ref('stg_payments') }}

),

orders AS (

    SELECT
        order_id,
        order_status,
        subtotal_amount,
        delivery_fee,
        discount_amount,
        total_amount,
        placed_at
    FROM {{ ref('stg_orders') }}

)

SELECT
    p.payment_id,
    p.order_id,
    p.payment_method,
    p.payment_status,
    p.amount,
    p.currency,
    p.provider_txn_ref,
    p.attempt_number,
    p.created_at AS payment_created_at,
    p.updated_at AS payment_updated_at,

    o.order_status,
    o.subtotal_amount,
    o.delivery_fee,
    o.discount_amount,
    o.total_amount,
    o.placed_at AS order_placed_at

FROM payments p

LEFT JOIN orders o
    ON p.order_id = o.order_id