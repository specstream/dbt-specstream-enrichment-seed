select
    {{ as_text('row_id') }} as row_id,
    {{ as_text('company') }} as company,
    {{ as_text('cik') }} as cik,
    {{ as_date('filed') }} as filed,
    {{ as_text('notice') }} as notice,
    {{ as_text('industry') }} as industry,
    {{ as_text('state') }} as state,
    {{ as_text('revenue_range') }} as revenue_range,
    {{ as_number('offering_amount') }} as offering_amount,
    {{ as_number('amount_sold') }} as amount_sold,
    {{ as_number('investors') }} as investors,
    {{ as_date('first_sale') }} as first_sale,
    {{ as_text('exemptions') }} as exemptions,
    {{ as_text('executives_and_directors') }} as executives_and_directors,
    {{ as_text('source') }} as source_url
from {{ ref('specstream_form_d') }}
