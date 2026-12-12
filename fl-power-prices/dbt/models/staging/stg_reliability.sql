-- Outage minutes (SAIDI) and outage count (SAIFI) per customer per year, IEEE standard.
-- "no_med" excludes major event days (hurricanes), so it shows everyday reliability.
select
    year,
    cast(utility_id as integer) as utility_id,
    saidi_with_med, saifi_with_med, saidi_no_med, saifi_no_med,
    source_file
from {{ source('eia', 'raw_reliability') }}
where saidi_no_med is not null
