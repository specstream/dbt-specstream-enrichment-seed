select
    {{ as_text('row_id') }} as row_id,
    {{ as_text('tender') }} as tender,
    {{ as_text('buyer') }} as buyer,
    {{ as_text('country') }} as country,
    {{ as_number('estimated_value') }} as estimated_value,
    {{ as_date('deadline') }} as deadline,
    {{ as_text('cpv_code') }} as cpv_code,
    {{ as_text('cpv_name') }} as cpv_name,
    {{ as_text('sector') }} as sector,
    {{ as_date('published') }} as published,
    {{ as_text('notice_source') }} as notice_source,
    {{ as_text('notice_id') }} as notice_id,
    {{ as_text('source') }} as source_url
from {{ ref('specstream_eu_tenders') }}
