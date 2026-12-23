
{{ config(materialized='table') }}

SELECT
    -- Identifiers
    ticket_id,
    order_id,

    -- Dispute details
    reason,
    status,

    -- Refund measure
    refund_amount,

    -- Ticket creation date
    created_at

FROM {{ source('bronze', 'support_refund_disputes') }}
