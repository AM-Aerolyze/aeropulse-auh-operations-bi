import json
import sqlite3
from pathlib import Path
from src.config import PROCESSED_DATA_DIR

def export_web_dashboard_data() -> None:
    db_path = PROCESSED_DATA_DIR / "aeropulse_auh.db"
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    query = """
    SELECT
        d.year_num AS year,
        d.year_month AS year_month,
        r.terminal_pier AS pier,
        r.region_corridor AS corridor,
        a.aircraft_type AS aircraft,
        a.fleet_category AS fleet,
        c.cause_category AS cause,
        c.is_controllable AS controllable,
        COUNT(f.flight_op_id) AS departures,
        SUM(f.is_otp_d15) AS otp_flights,
        SUM(f.actual_turnaround_mins - f.target_turnaround_mins) AS turn_var_sum,
        SUM(f.departure_delay_mins) AS delay_mins,
        SUM(f.mitigated_savings_aed) AS savings_aed,
        SUM(f.irrops_impacted_guests) AS impacted_guests,
        SUM(CASE WHEN f.irrops_impacted_guests > 0 THEN 1 ELSE 0 END) AS disrupted_flights,
        SUM(CASE WHEN f.irrops_impacted_guests > 0 THEN f.guest_recovery_sla_met ELSE 0 END) AS sla_met_flights
    FROM fact_hub_operations f
    INNER JOIN dim_date d ON f.date_key = d.date_key
    INNER JOIN dim_route r ON f.route_key = r.route_key
    INNER JOIN dim_aircraft a ON f.aircraft_key = a.aircraft_key
    INNER JOIN dim_disruption_cause c ON f.cause_key = c.cause_key
    GROUP BY
        d.year_num, d.year_month, r.terminal_pier, r.region_corridor,
        a.aircraft_type, a.fleet_category, c.cause_category, c.is_controllable
    ORDER BY d.year_month, r.terminal_pier
    """

    rows = [dict(row) for row in conn.execute(query).fetchall()]
    conn.close()

    out_path = Path("docs/dashboard_data.js")
    out_path.write_text(
        f"window.AEROPULSE_DATA = {json.dumps(rows, separators=(',', ':'))};\n",
        encoding="utf-8",
    )
    print(f"[OK] Exported {out_path} | Aggregated Slices: {len(rows)} | Ready for index.html")

if __name__ == "__main__":
    export_web_dashboard_data()
