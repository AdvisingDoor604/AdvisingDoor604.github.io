-- One row per Florida utility per year: residential price, usage and bill.
select
    year,
    cast(utility_id as integer)                         as utility_id,
    utility_name,
    ownership,
    res_customers,
    res_sales_mwh,
    res_revenue_k,
    res_revenue_k / res_sales_mwh * 100                 as cents_per_kwh,
    res_sales_mwh * 1000 / res_customers / 12           as avg_monthly_kwh,
    res_revenue_k * 1000 / res_customers / 12           as avg_monthly_bill,
    source_file
from {{ source('eia', 'raw_sales') }}
where res_customers > 0 and res_sales_mwh > 0 and res_revenue_k > 0
  -- EIA adds rooftop-solar sellers (Behind the Meter, one row per balancing area) and statistical
  -- 'Adjustment' rows (utility_id 99999). Neither is a utility sending a household a bill.
  and coalesce(ownership, '') <> 'Behind the Meter'
  and utility_id <> 99999

