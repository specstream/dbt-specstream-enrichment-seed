select
    {{ as_text('row_id') }} as row_id,
    {{ as_text('legal_name') }} as legal_name,
    {{ as_text('dba_name') }} as dba_name,
    {{ as_text('usdot_number') }} as usdot_number,
    {{ as_text('city') }} as city,
    {{ as_text('state') }} as state,
    {{ as_text('phone') }} as phone,
    {{ as_text('email') }} as email,
    {{ as_number('power_units') }} as power_units,
    {{ as_number('drivers') }} as drivers,
    {{ as_text('cargo_carried') }} as cargo_carried,
    {{ as_text('operation') }} as operation,
    {{ as_date('added_by_fmcsa') }} as added_by_fmcsa,
    {{ as_number('crashes_24_months') }} as crashes_24_months,
    {{ as_text('source') }} as source_url
from {{ ref('specstream_fmcsa_new_carriers') }}
