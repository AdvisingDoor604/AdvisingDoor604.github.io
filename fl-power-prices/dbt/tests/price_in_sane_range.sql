-- Residential prices outside 3-60 cents/kWh mean a parsing error, not a real price.
select * from {{ ref('stg_sales') }} where cents_per_kwh not between 3 and 60
