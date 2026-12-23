{{ config(materialized='view') }}

with raw_source as (
    select * from {{ source('bronze', 'support_refund_disputes') }}
)


SELECT
    ticket_id,
    order_id,

    LOWER(NULLIF(TRIM(reason), '')) AS reason,

    refund_amount,

    LOWER(NULLIF(TRIM(status), '')) AS status,

    created_at

FROM raw_source
