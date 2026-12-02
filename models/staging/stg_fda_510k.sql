select
    {{ as_text('row_id') }} as row_id,
    {{ as_text('number') }} as clearance_number,
    {{ as_text('pathway') }} as pathway,
    {{ as_text('device_name') }} as device_name,
    {{ as_text('applicant') }} as applicant,
    {{ as_text('decision') }} as decision,
    {{ as_date('decision_date') }} as decision_date,
    {{ as_date('date_received') }} as date_received,
    {{ as_text('product_code') }} as product_code,
    {{ as_text('device_class') }} as device_class,
    {{ as_text('panel') }} as panel,
    {{ as_text('applicant_country') }} as applicant_country,
    {{ as_text('source') }} as source_url
from {{ ref('specstream_fda_510k') }}
