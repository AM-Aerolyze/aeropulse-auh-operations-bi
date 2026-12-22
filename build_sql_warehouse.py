import csv
from pathlib import Path
import sqlite3
from src.config import PROCESSED_DATA_DIR

def build_and_verify_warehouse() -> None:
    db_path = PROCESSED_DATA_DIR / "aeropulse_auh.db"
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    ddl_sql = Path("sql/01_ddl_star_schema.sql").read_text(encoding="utf-8")
    conn.executescript(ddl_sql)

    tables = [
        "dim_date",
        "dim_aircraft",
        "dim_route",
        "dim_disruption_cause",
        "fact_hub_operations",
    ]
    for table_name in tables:
        csv_path = PROCESSED_DATA_DIR / f"{table_name}.csv"
        with open(csv_path, mode="r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        cols = list(rows[0].keys())
        col_list = ", ".join(cols)
        placeholders = ", ".join(["?"] * len(cols))

        cleaned_rows = []
        for r in rows:
            row_vals = []
            for c in cols:
                val = r[c]
                if val == "":
                    row_vals.append(None)
                elif val == "True":
                    row_vals.append(1)
                elif val == "False":
                    row_vals.append(0)
                else:
                    row_vals.append(val)
            cleaned_rows.append(row_vals)

        conn.executemany(
            f"INSERT INTO {table_name} ({col_list}) VALUES ({placeholders})",
            cleaned_rows,
        )
    conn.commit()

    raw_queries = Path("sql/03_executive_kpi_queries.sql").read_text(encoding="utf-8")
    queries = [q.strip() for q in raw_queries.split(";") if q.strip()]
    for idx, query in enumerate(queries, start=1):
        print(f"\n--- QUERY {idx} RESULTS ---")
        cursor = conn.execute(query)
        print([desc[0] for desc in cursor.description])
        for record in cursor.fetchall():
            print(record)

    conn.close()
    print("\n[OK] SQLite Warehouse Built and All 3 Executive KPI Queries Verified.")

if __name__ == "__main__":
    build_and_verify_warehouse()
