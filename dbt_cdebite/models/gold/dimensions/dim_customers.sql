
{{ config(materialized='table') }}

SELECT
    user_id AS customer_id,
    full_name AS customer_name,
    email,
    phone_number,
    city AS customer_city,
    account_status,
    signup_at AS customer_signup_at,
    updated_at AS customer_updated_at,

    CASE
        WHEN account_status = 'active' THEN TRUE
        ELSE FALSE
    END AS is_active_customer

FROM {{ source('bronze', 'users') }}
