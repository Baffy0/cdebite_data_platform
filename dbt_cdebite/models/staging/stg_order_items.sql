{{ config(materialized='view') }}

with raw_source as (
    select * from {{ source('bronze', 'order_items')}}
)




SELECT
    order_item_id,
    order_id,

    NULLIF(TRIM(item_name), '') AS item_name,

    NULLIF(TRIM(item_category), '') AS item_category,

    quantity,
    unit_price,
    line_total,

    created_at

FROM raw_source
