-- Price and reliability side by side for every Florida utility-year.
select
    s.*,
    r.saidi_with_med, r.saifi_with_med, r.saidi_no_med, r.saifi_no_med,
    s.cents_per_kwh - sum(s.res_revenue_k) over (partition by s.year) * 100.0
        / sum(s.res_sales_mwh) over (partition by s.year)      as cents_vs_state_avg
from {{ ref('stg_sales') }} s
left join {{ ref('stg_reliability') }} r using (year, utility_id)
