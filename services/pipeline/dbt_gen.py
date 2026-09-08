"""dbt model generator: staging + marts with tests + incremental config."""
def staging(source, keys):
    tests = "\n".join(f"  - not_null: {k}" for k in keys)
    return f"{{{{ config(materialized='incremental', unique_key='{keys[0] if keys else 'id'}') }}}}\nselect * from {{{{ source('bronze','orders') }}}}\n# tests:\n{tests}\n"
def mart(name, sql): return f"{{{{ config(materialized='table') }}}}-- {name}\n{sql}\n"
