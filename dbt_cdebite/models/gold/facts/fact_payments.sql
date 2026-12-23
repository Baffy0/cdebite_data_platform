
{{ config(materialized='table') }}

SELECT
    -- Identifiers
    payment_id,
    order_id,

    -- Payment details
    payment_method,
    payment_status,
    currency,
    provider_txn_ref,

    -- Financial measures
    amount,
    attempt_number,

    -- Dates
    created_at,
    updated_at

FROM {{ source('bronze', 'payments') }}
