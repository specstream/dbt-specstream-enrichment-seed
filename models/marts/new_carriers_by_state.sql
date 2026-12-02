-- Trucking companies FMCSA newly registers, counted by state and day added.
select
    state,
    added_by_fmcsa,
    count(*) as new_carriers,
    sum(coalesce(power_units, 0)) as power_units
from {{ ref('stg_fmcsa_new_carriers') }}
where state is not null
group by state, added_by_fmcsa
