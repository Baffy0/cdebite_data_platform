
{{ config(materialized='table') }}

SELECT
    payment_method,
    currency,

    COUNT(payment_id) AS total_payment_attempts,

    COUNT(CASE
        WHEN LOWER(TRIM(payment_status)) = 'succeeded'
        THEN payment_id
    END) AS successful_payment_attempts,

    COUNT(CASE
        WHEN LOWER(TRIM(payment_status)) = 'failed'
        THEN payment_id
    END) AS failed_payment_attempts,

    ROUND(
        COUNT(CASE
            WHEN LOWER(TRIM(payment_status)) = 'succeeded'
            THEN payment_id
        END) * 100.0
        / NULLIF(COUNT(payment_id), 0),
        2
    ) AS payment_success_rate,

    SUM(amount) AS total_attempted_amount,

    SUM(CASE
        WHEN LOWER(TRIM(payment_status)) = 'succeeded'
        THEN amount
        ELSE 0
    END) AS successful_payment_amount,

    AVG(amount) AS average_payment_amount

FROM {{ ref('fact_payments') }}

GROUP BY
    payment_method,
    currency
