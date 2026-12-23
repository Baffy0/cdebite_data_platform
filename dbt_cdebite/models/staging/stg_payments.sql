{{ config(materialized='view') }}

with raw_source as (
    select * from {{ source('bronze', 'payments')}}
)


SELECT
    payment_id,
    order_id,

    NULLIF(TRIM(payment_method), '') AS payment_method,

    NULLIF(TRIM(payment_status), '') AS payment_status,

    amount,

    UPPER(NULLIF(TRIM(currency), '')) AS currency,

    NULLIF(TRIM(provider_txn_ref), '') AS provider_txn_ref,

    attempt_number,

    created_at,
    updated_at

FROM raw_source