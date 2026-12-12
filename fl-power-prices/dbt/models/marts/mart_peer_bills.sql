-- What a household using the same 1,000 kWh/month would pay at each big utility's average rate.
with peers as (
    select * from {{ ref('fct_utility_year') }}
    where utility_name ilike 'Gainesville Regional%'
       or utility_name ilike 'Florida Power & Light%'
       or utility_name ilike 'Duke Energy Florida%'
       or utility_name ilike 'Tampa Electric%'
       or utility_name ilike 'JEA%'
       or utility_name ilike 'Orlando Utilities%'
)
select
    year, utility_id, utility_name, ownership, cents_per_kwh, avg_monthly_kwh, avg_monthly_bill,
    cents_per_kwh * 10                                              as bill_at_1000_kwh,
    cents_per_kwh * 10 - min(cents_per_kwh * 10) over (partition by year) as premium_vs_cheapest,
    saidi_no_med, saidi_with_med
from peers
