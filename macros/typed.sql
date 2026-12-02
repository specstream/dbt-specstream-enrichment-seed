{# A text cell as a number or a date, NULL when blank or malformed, on DuckDB, Postgres, Snowflake and BigQuery. #}
{% macro as_number(column) %}{{ return(adapter.dispatch('as_number')(column)) }}{% endmacro %}
{% macro default__as_number(column) %}try_cast(nullif(trim(cast({{ column }} as varchar)), '') as double){% endmacro %}
{% macro postgres__as_number(column) %}case when trim({{ column }}::text) ~ '^-?[0-9]+(\.[0-9]+)?$' then trim({{ column }}::text)::numeric end{% endmacro %}
{% macro snowflake__as_number(column) %}try_to_double(nullif(trim({{ column }}::varchar), '')){% endmacro %}
{% macro bigquery__as_number(column) %}safe_cast(nullif(trim(cast({{ column }} as string)), '') as float64){% endmacro %}

{% macro as_date(column) %}{{ return(adapter.dispatch('as_date')(column)) }}{% endmacro %}
{% macro default__as_date(column) %}try_cast(nullif(trim(cast({{ column }} as varchar)), '') as date){% endmacro %}
{% macro postgres__as_date(column) %}case when trim({{ column }}::text) ~ '^\d{4}-\d{2}-\d{2}' then left(trim({{ column }}::text), 10)::date end{% endmacro %}
{% macro snowflake__as_date(column) %}try_to_date(nullif(trim({{ column }}::varchar), '')){% endmacro %}
{% macro bigquery__as_date(column) %}safe_cast(nullif(trim(cast({{ column }} as string)), '') as date){% endmacro %}

{% macro as_text(column) %}nullif(trim(cast({{ column }} as {{ dbt.type_string() }})), ''){% endmacro %}
