# AeroPulse AUH: Hub Operations & Guest Recovery BI Suite

An end-to-end **Aviation Hub Operations & Irregular Operations (IRROPS) Business Intelligence Suite** modeled for **Zayed International Airport (AUH)**. Built with a zero-dependency Python ETL engine, an ANSI-compliant relational SQLite Star Schema warehouse, automated UAT reconciliation, an executive Full HD (`1920 x 1080`) Power BI dashboard, and a live interactive GitHub Pages web suite.

> **Live Interactive Web Dashboard:** [**Click Here to Launch AeroPulse AUH Live BI Suite**](https://am-aerolyze.github.io/aeropulse-auh-operations-bi/) *(Interactive Fiscal Year, Terminal Pier & Fleet Category slicers powered by `aeropulse_auh.db`)*

![AeroPulse AUH Executive Dashboard Preview](docs/dashboard_preview.png)

---

## Executive KPI Benchmarks (Single Source of Truth)

| Executive Metric | FY 2025 Baseline | FY 2026 Performance | YoY Change / Impact | Blended 2-Year Total / Avg |
| :--- | :---: | :---: | :---: | :---: |
| **Scheduled Hub Departures** | `18,250` | `18,250` | `0.00%` | **`36,500` Flights** |
| **On-Time Performance (OTP D15 %)** | `81.40%` | `86.90%` | **`+5.50 pp`** | **`84.15%`** |
| **Avg Turnaround Variance (Mins)** | `+8.40 mins` | `+2.10 mins` | **`-75.00%`** | **`+5.25 mins`** |
| **Mitigated Disruption Cost Avoidance** | `AED 6,200,000.00` | `AED 12,250,000.00` | **`+97.58%`** | **`AED 18,450,000.00`** |
| **Guest Recovery SLA Compliance %** | `78.49%` | `94.19%` | **`+15.70 pp`** | **`84.98%`** |
| **Disrupted Guests Protected** | `89,400` | `53,400` | **`-40.27%`** | **`142,800` Guests** |
| **Duty Crew Repositioned** | `3,890` | `2,530` | **`-34.96%`** | **`6,420` Crew** |

---

## System Architecture & Star Schema Design

```text
+-----------------------+       +-------------------------------+       +-----------------------+

|       dim_date        |       |      fact_hub_operations      |       |     dim_aircraft      |
|-----------------------|       |-------------------------------|       |-----------------------|
| PK date_key (730)     |---1:* | PK flight_op_id (36,500)      | *:1---| PK aircraft_key (12) |
|    full_date          |       | FK date_key                   |       |    aircraft_type      |
|    year_num           |       | FK aircraft_key               |       |    fleet_category     |
|    quarter_label      |       | FK route_key                  |       |    seat_capacity      |
|    month_num / name   |       | FK cause_key                  |       |    target_turnaround  |
|    year_month         |       |    booked_guests              |       |    cost_per_min_aed   |
|    is_peak_season     |       |    target / actual_turnaround |       +-----------------------+
+-----------------------+       |    departure_delay_mins       |

                                |    is_otp_d15                 |       +-----------------------+
+-----------------------+       |    irrops_impacted_guests     |       |       dim_route       |

| dim_disruption_cause  |       |    duty_crew_repositioned     |       |-----------------------|
|-----------------------|       |    baseline_delay_cost_aed    | *:1---| PK route_key (24)     |
| PK cause_key (8)      |---1:* |    mitigated_savings_aed      |       |    route_code         |
|    iata_delay_code    |       |    net_disruption_cost_aed    |       |    origin / dest_iata |
|    cause_category     |       |    guest_recovery_sla_met     |       |    region_corridor    |
|    is_controllable    |       +-------------------------------+       |    terminal_pier      |
+-----------------------+                                               +-----------------------+
```

---

## Repository Structure

```text
aeropulse-auh-operations-bi/
├── data/
│   └── processed/                      # Generated Star Schema CSVs & SQLite warehouse (aeropulse_auh.db)
├── docs/
│   ├── dashboard_data.js               # Aggregated telemetry payload powering index.html
│   ├── dashboard_preview.png           # Full HD executive dashboard preview screenshot
│   ├── Executive_Insights_Briefing.md  # Boardroom findings & FY 2027 A-CDM strategic roadmap
│   └── UI_Layout_Specification.md      # Pixel-exact C-Suite UI & color specification
├── powerbi/
│   └── AeroPulse_AUH_Executive_Suite.pbix  # Full HD (1920x1080) C-Suite Power BI report
├── sql/
│   ├── 01_ddl_star_schema.sql          # Relational DDL with PK/FK constraints & analytical indexes
│   ├── 02_data_ingestion.sql           # Warehouse CSV ingestion & post-load audit script
│   └── 03_executive_kpi_queries.sql    # CTE & Window Function queries for YoY & Pareto reconciliation
├── src/
│   ├── __init__.py                     # Package initializer
│   ├── config.py                       # Locked Single Source of Truth benchmarks & fleet/route masters
│   ├── generate_telemetry.py           # Pure-Python generator for the 4 Star Schema Dimension tables
│   ├── etl_pipeline.py                 # Deterministic calibration engine for 36,500 flight operations
│   ├── uat_validation_suite.py         # Automated unittest suite verifying 100.00% KPI & FK parity
│   ├── build_sql_warehouse.py          # Automated SQLite warehouse builder & query runner
│   └── export_web_payload.py           # Exports SQLite aggregations into docs/dashboard_data.js
├── index.html                          # Zero-CDN interactive web dashboard (GitHub Pages)
├── requirements.txt                    # Python environment specification
└── README.md
```

---

## Quickstart & Reproducibility

1. **Generate Star Schema CSVs (`36,500` Fact Rows + `4` Dimensions):**
   ```powershell
   python -m src.etl_pipeline
   ```
2. **Run Automated UAT Data & KPI Reconciliation Audit:**
   ```powershell
   python -m src.uat_validation_suite
   ```
3. **Build Relational SQLite Warehouse & Execute Executive SQL Queries:**
   ```powershell
   python -m src.build_sql_warehouse
   ```
4. **Refresh Live Web Dashboard Data Payload:**
   ```powershell
   python -m src.export_web_payload
   ```
5. **Explore Interactive Dashboards:**
   * **Live Web Suite:** Open [**AeroPulse AUH Live BI Suite**](https://am-aerolyze.github.io/aeropulse-auh-operations-bi/) directly in any browser.
   * **Power BI Desktop:** Open `powerbi/AeroPulse_AUH_Executive_Suite.pbix`.

---

## Data Governance & Synthetic Telemetry Disclaimer

* **Simulated Operational Telemetry:** All flight schedules, turnaround timestamps, disruption logs, and AED financial figures in this repository are **synthetically generated** using deterministic calibration (`RANDOM_SEED = 42`) under simulated carrier prefix **`AP`**.
* **Domain Modeling:** While route corridors (`GCC and Middle East`, `Indian Subcontinent`, `Europe`, `North America`, `Asia Pacific`), terminal piers (`Pier A`–`Pier D`), and IATA delay taxonomies reflect realistic operational patterns at **Zayed International Airport (AUH)**, this project does not represent proprietary, confidential, or live operational data from any real-world airline or airport authority.
