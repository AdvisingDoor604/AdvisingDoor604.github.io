-- Big utilities must appear every year 2013-2024 (catches a year that failed to load).
select n from (
  select count(distinct year) n from {{ ref('mart_peer_bills') }} where utility_name ilike 'Florida Power & Light%'
) where n < 12
