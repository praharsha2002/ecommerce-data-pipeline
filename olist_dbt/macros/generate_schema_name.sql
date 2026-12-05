-- By default dbt would build into "staging_staging". This makes +schema: staging
-- mean exactly the schema called "staging" (and later "marts" = "marts").
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}