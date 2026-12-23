{{ config(materialized='view') }}

with raw_source as (
    select * from {{ source('bronze', 'users') }}
)

SELECT
    user_id,

    NULLIF(TRIM(full_name), '') AS full_name,

    LOWER(NULLIF(TRIM(email), '')) AS email,

    NULLIF(TRIM(phone_number), '') AS phone_number,

    NULLIF(TRIM(city), '') AS city,

    signup_at,
    account_status,
    updated_at

FROM raw_source
