select
    {{ as_text('row_id') }} as row_id,
    {{ as_date('expiration_date') }} as expiration_date,
    {{ as_date('potential_end') }} as potential_end,
    {{ as_text('award_id') }} as award_id,
    {{ as_text('incumbent_contractor') }} as incumbent_contractor,
    {{ as_text('uei') }} as uei,
    {{ as_text('agency') }} as agency,
    {{ as_text('sub_agency') }} as sub_agency,
    {{ as_text('naics') }} as naics,
    {{ as_text('naics_sector') }} as naics_sector,
    {{ as_number('total_obligated_usd') }} as total_obligated_usd,
    {{ as_number('potential_value_usd') }} as potential_value_usd,
    {{ as_text('scope') }} as scope,
    {{ as_text('place_state') }} as place_state,
    {{ as_text('set_aside') }} as set_aside,
    {{ as_text('business_size') }} as business_size,
    {{ as_text('source') }} as source_url
from {{ ref('specstream_expiring_contracts') }}
