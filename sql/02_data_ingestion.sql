-- ============================================================================
-- AeroPulse AUH: Hub Operations and Guest Recovery BI Suite
-- Script: sql/02_data_ingestion.sql
-- Purpose: Standard SQLite CLI / Warehouse ingestion commands mapping the
--          processed Star Schema CSV outputs into relational tables.
-- ============================================================================

.mode csv
.headers on

.import --skip 1 data/processed/dim_date.csv dim_date
.import --skip 1 data/processed/dim_aircraft.csv dim_aircraft
.import --skip 1 data/processed/dim_route.csv dim_route
.import --skip 1 data/processed/dim_disruption_cause.csv dim_disruption_cause
.import --skip 1 data/processed/fact_hub_operations.csv fact_hub_operations

-- Post-Load Verification Counts
SELECT 'dim_date' AS table_name, COUNT(*) AS row_count FROM dim_date
UNION ALL
SELECT 'dim_aircraft', COUNT(*) FROM dim_aircraft
UNION ALL
SELECT 'dim_route', COUNT(*) FROM dim_route
UNION ALL
SELECT 'dim_disruption_cause', COUNT(*) FROM dim_disruption_cause
UNION ALL
SELECT 'fact_hub_operations', COUNT(*) FROM fact_hub_operations;
