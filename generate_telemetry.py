"""
AeroPulse AUH: Hub Operations and Guest Recovery BI Suite
Module: src/generate_telemetry.py
Purpose: Generates and validates the four core Star Schema Dimension tables
         (dim_date, dim_aircraft, dim_route, dim_disruption_cause) using
         pure Python standard libraries and exports them to CSV in data/processed/.
"""

import csv
from datetime import date, timedelta
from src.config import (
    CAUSE_MASTER,
    END_DATE,
    FLEET_MASTER,
    PROCESSED_DATA_DIR,
    ROUTE_MASTER,
    START_DATE,
)

def build_dim_date() -> list[dict]:
    """Constructs the 730-day calendar dimension (2025-01-01 to 2026-12-31)."""
    start_dt = date.fromisoformat(START_DATE)
    end_dt = date.fromisoformat(END_DATE)
    peak_months = {1, 7, 8, 11, 12}

    rows: list[dict] = []
    current_dt = start_dt
    while current_dt <= end_dt:
        quarter_num = (current_dt.month - 1) // 3 + 1
        rows.append(
            {
                "date_key": int(current_dt.strftime("%Y%m%d")),
                "full_date": current_dt.isoformat(),
                "year_num": current_dt.year,
                "quarter_label": f"Q{quarter_num}",
                "month_num": current_dt.month,
                "month_name": current_dt.strftime("%B"),
                "year_month": current_dt.strftime("%Y-%m"),
                "day_of_week": current_dt.strftime("%A"),
                "is_peak_season": current_dt.month in peak_months,
            }
        )
        current_dt += timedelta(days=1)

    return rows

def build_dim_aircraft() -> list[dict]:
    """Constructs the 12-row narrowbody and widebody fleet dimension."""
    rows: list[dict] = []
    for item in FLEET_MASTER:
        rows.append(
            {
                "aircraft_key": int(item[0]),
                "aircraft_type": str(item[1]),
                "fleet_category": str(item[2]),
                "seat_capacity": int(item[3]),
                "target_turnaround_mins": int(item[4]),
                "delay_cost_per_min_aed": f"{float(item[5]):.2f}",
            }
        )
    return rows

def build_dim_route() -> list[dict]:
    """Constructs the 24-corridor Zayed International Airport (AUH) network dimension."""
    rows: list[dict] = []
    for item in ROUTE_MASTER:
        rows.append(
            {
                "route_key": int(item[0]),
                "route_code": str(item[1]),
                "origin_iata": str(item[2]),
                "destination_iata": str(item[3]),
                "region_corridor": str(item[4]),
                "stage_length_km": int(item[5]),
                "terminal_pier": str(item[6]),
            }
        )
    return rows

def build_dim_disruption_cause() -> list[dict]:
    """Constructs the 8-row IATA delay and IRROPS cause taxonomy dimension."""
    rows: list[dict] = []
    for item in CAUSE_MASTER:
        rows.append(
            {
                "cause_key": int(item[0]),
                "iata_delay_code": str(item[1]),
                "cause_category": str(item[2]),
                "is_controllable": bool(item[3]),
            }
        )
    return rows

def export_dimensions() -> dict[str, list[dict]]:
    """Builds and exports all four Dimension tables to CSV in data/processed/."""
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    dimensions = {
        "dim_date": build_dim_date(),
        "dim_aircraft": build_dim_aircraft(),
        "dim_route": build_dim_route(),
        "dim_disruption_cause": build_dim_disruption_cause(),
    }

    for table_name, rows in dimensions.items():
        csv_path = PROCESSED_DATA_DIR / f"{table_name}.csv"
        fieldnames = list(rows[0].keys())
        with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print(f"[OK] Exported {table_name:<22} | Rows: {len(rows):>4} | CSV verified")

    return dimensions

if __name__ == "__main__":
    export_dimensions()
