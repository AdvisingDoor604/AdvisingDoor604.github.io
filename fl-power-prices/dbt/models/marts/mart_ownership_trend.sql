-- Statewide residential price by ownership type (investor-owned, municipal, co-op) per year.
select
    year, ownership,
    count(*)                                         as utilities,
    sum(res_customers)                               as customers,
    sum(res_revenue_k) * 100.0 / sum(res_sales_mwh)  as cents_per_kwh,
    sum(res_revenue_k) * 1000.0 / sum(res_customers) / 12 as avg_monthly_bill
from {{ ref('fct_utility_year') }}
group by year, ownership
