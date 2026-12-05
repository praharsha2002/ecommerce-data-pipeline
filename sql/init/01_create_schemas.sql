-- Runs automatically the FIRST time the warehouse container starts.
-- Three layers, one schema each (a schema is a folder inside the database):
CREATE SCHEMA IF NOT EXISTS raw;      -- EC-3: CSVs loaded as they are
CREATE SCHEMA IF NOT EXISTS staging;  -- EC-4: cleaned and typed by dbt
CREATE SCHEMA IF NOT EXISTS marts;    -- EC-5: star schema for the dashboard