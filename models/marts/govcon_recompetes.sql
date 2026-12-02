-- Federal contracts coming up for recompete, largest potential value first, each with its USAspending link.
select
    award_id,
    incumbent_contractor,
    agency,
    naics_sector,
    set_aside,
    potential_value_usd,
    expiration_date,
    source_url
from {{ ref('stg_expiring_contracts') }}
where expiration_date is not null
order by potential_value_usd desc nulls last
