-- ============================================================================
-- AeroPulse AUH: Hub Operations and Guest Recovery BI Suite
-- Script: sql/01_ddl_star_schema.sql
-- Purpose: Defines the relational Star Schema (4 Dimensions + 1 Fact Table)
--          with primary keys, foreign key constraints, and analytical indexes.
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_hub_operations;
DROP TABLE IF EXISTS dim_disruption_cause;
DROP TABLE IF EXISTS dim_route;
DROP TABLE IF EXISTS dim_aircraft;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_date (
    date_key        INTEGER PRIMARY KEY,
    full_date       TEXT    NOT NULL UNIQUE,
    year_num        INTEGER NOT NULL,
    quarter_label   TEXT    NOT NULL,
    month_num       INTEGER NOT NULL,
    month_name      TEXT    NOT NULL,
    year_month      TEXT    NOT NULL,
    day_of_week     TEXT    NOT NULL,
    is_peak_season  INTEGER NOT NULL CHECK (is_peak_season IN (0, 1))
);

CREATE TABLE dim_aircraft (
    aircraft_key            INTEGER PRIMARY KEY,
    aircraft_type           TEXT    NOT NULL,
    fleet_category          TEXT    NOT NULL,
    seat_capacity           INTEGER NOT NULL,
    target_turnaround_mins  INTEGER NOT NULL,
    delay_cost_per_min_aed  REAL    NOT NULL
);

CREATE TABLE dim_route (
    route_key         INTEGER PRIMARY KEY,
    route_code        TEXT    NOT NULL UNIQUE,
    origin_iata       TEXT    NOT NULL,
    destination_iata  TEXT    NOT NULL,
    region_corridor   TEXT    NOT NULL,
    stage_length_km   INTEGER NOT NULL,
    terminal_pier     TEXT    NOT NULL
);

CREATE TABLE dim_disruption_cause (
    cause_key        INTEGER PRIMARY KEY,
    iata_delay_code  TEXT    NOT NULL UNIQUE,
    cause_category   TEXT    NOT NULL,
    is_controllable  INTEGER NOT NULL CHECK (is_controllable IN (0, 1))
);

CREATE TABLE fact_hub_operations (
    flight_op_id            INTEGER PRIMARY KEY,
    flight_number           TEXT    NOT NULL,
    date_key                INTEGER NOT NULL,
    aircraft_key            INTEGER NOT NULL,
    route_key               INTEGER NOT NULL,
    cause_key               INTEGER NOT NULL,
    booked_guests           INTEGER NOT NULL,
    target_turnaround_mins  INTEGER NOT NULL,
    actual_turnaround_mins  INTEGER NOT NULL,
    departure_delay_mins    INTEGER NOT NULL,
    is_otp_d15              INTEGER NOT NULL CHECK (is_otp_d15 IN (0, 1)),
    irrops_impacted_guests  INTEGER NOT NULL,
    duty_crew_repositioned  INTEGER NOT NULL,
    baseline_delay_cost_aed REAL    NOT NULL,
    mitigated_savings_aed   REAL    NOT NULL,
    net_disruption_cost_aed REAL    NOT NULL,
    guest_recovery_sla_met  INTEGER NULL CHECK (guest_recovery_sla_met IN (0, 1)),
    FOREIGN KEY (date_key)     REFERENCES dim_date(date_key),
    FOREIGN KEY (aircraft_key) REFERENCES dim_aircraft(aircraft_key),
    FOREIGN KEY (route_key)    REFERENCES dim_route(route_key),
    FOREIGN KEY (cause_key)    REFERENCES dim_disruption_cause(cause_key)
);

CREATE INDEX idx_fact_date     ON fact_hub_operations(date_key);
CREATE INDEX idx_fact_aircraft ON fact_hub_operations(aircraft_key);
CREATE INDEX idx_fact_route    ON fact_hub_operations(route_key);
CREATE INDEX idx_fact_cause    ON fact_hub_operations(cause_key);
