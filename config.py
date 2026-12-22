"""
AeroPulse AUH: Hub Operations and Guest Recovery BI Suite
Module: src/config.py
Purpose: Centralized Single Source of Truth for deterministic parameters,
         schema file paths, fleet configurations, route corridors, and
         locked headline operational benchmarks.
"""

from pathlib import Path

# Deterministic Random Seed for 100% Reproducibility
RANDOM_SEED: int = 42

# Repository Directory Paths
BASE_DIR: Path = Path(__file__).resolve().parent.parent
RAW_DATA_DIR: Path = BASE_DIR / "data" / "raw"
PROCESSED_DATA_DIR: Path = BASE_DIR / "data" / "processed"

# Simulation Time Horizon and Daily Departure Cadence
START_DATE: str = "2025-01-01"
END_DATE: str = "2026-12-31"
DAILY_DEPARTURES: int = 50  # 50 daily departures x 730 days = 36,500 flight legs
SIMULATED_CARRIER_PREFIX: str = "AP"

# Locked Headline Benchmark Targets (Single Source of Truth)
LOCKED_BENCHMARKS = {
    "total_flights": 36500,
    "otp_2025_pct": 81.40,
    "otp_2026_pct": 86.90,
    "turnaround_var_2025_mins": 8.40,
    "turnaround_var_2026_mins": 2.10,
    "mitigated_savings_2025_aed": 6200000.00,
    "mitigated_savings_2026_aed": 12250000.00,
    "mitigated_savings_total_aed": 18450000.00,
    "guest_recovery_sla_2025_pct": 78.49,
    "guest_recovery_sla_2026_pct": 94.19,
    "total_impacted_guests": 142800,
    "total_duty_crew_repositioned": 6420,
}

# Dimension 2: Fleet Configuration Master (12 Tail Configurations)
FLEET_MASTER = [
    (1, "A320neo", "Narrowbody", 150, 45, 195.00),
    (2, "A320neo", "Narrowbody", 158, 45, 205.00),
    (3, "A321neo", "Narrowbody", 196, 50, 235.00),
    (4, "A321LR", "Narrowbody", 160, 55, 260.00),
    (5, "B787-9", "Widebody", 290, 90, 410.00),
    (6, "B787-9", "Widebody", 299, 90, 420.00),
    (7, "B787-10", "Widebody", 336, 95, 455.00),
    (8, "B787-10", "Widebody", 336, 95, 455.00),
    (9, "B777-300ER", "Widebody", 370, 95, 490.00),
    (10, "A350-1000", "Widebody", 371, 90, 475.00),
    (11, "A350-1000", "Widebody", 371, 90, 475.00),
    (12, "A380-800", "Widebody", 486, 110, 640.00),
]

# Dimension 3: AUH Hub Network Corridors (24 Global Routes)
ROUTE_MASTER = [
    (1, "AUH-RUH", "AUH", "RUH", "GCC and Middle East", 805, "Pier A"),
    (2, "AUH-JED", "AUH", "JED", "GCC and Middle East", 1610, "Pier A"),
    (3, "AUH-KWI", "AUH", "KWI", "GCC and Middle East", 850, "Pier A"),
    (4, "AUH-DOH", "AUH", "DOH", "GCC and Middle East", 320, "Pier A"),
    (5, "AUH-BAH", "AUH", "BAH", "GCC and Middle East", 445, "Pier A"),
    (6, "AUH-MCT", "AUH", "MCT", "GCC and Middle East", 380, "Pier A"),
    (7, "AUH-AMM", "AUH", "AMM", "GCC and Middle East", 2005, "Pier A"),
    (8, "AUH-CAI", "AUH", "CAI", "GCC and Middle East", 2380, "Pier B"),
    (9, "AUH-BOM", "AUH", "BOM", "Indian Subcontinent", 1970, "Pier B"),
    (10, "AUH-DEL", "AUH", "DEL", "Indian Subcontinent", 2315, "Pier B"),
    (11, "AUH-BLR", "AUH", "BLR", "Indian Subcontinent", 2710, "Pier B"),
    (12, "AUH-COK", "AUH", "COK", "Indian Subcontinent", 2790, "Pier B"),
    (13, "AUH-ISB", "AUH", "ISB", "Indian Subcontinent", 2050, "Pier B"),
    (14, "AUH-KHI", "AUH", "KHI", "Indian Subcontinent", 1255, "Pier B"),
    (15, "AUH-LHR", "AUH", "LHR", "Europe", 5515, "Pier C"),
    (16, "AUH-CDG", "AUH", "CDG", "Europe", 5250, "Pier C"),
    (17, "AUH-FRA", "AUH", "FRA", "Europe", 4850, "Pier C"),
    (18, "AUH-AMS", "AUH", "AMS", "Europe", 5165, "Pier C"),
    (19, "AUH-FCO", "AUH", "FCO", "Europe", 4340, "Pier C"),
    (20, "AUH-JFK", "AUH", "JFK", "North America", 11020, "Pier D"),
    (21, "AUH-ORD", "AUH", "ORD", "North America", 11695, "Pier D"),
    (22, "AUH-YYZ", "AUH", "YYZ", "North America", 11120, "Pier D"),
    (23, "AUH-SIN", "AUH", "SIN", "Asia Pacific", 5880, "Pier D"),
    (24, "AUH-SYD", "AUH", "SYD", "Asia Pacific", 12075, "Pier D"),
]

# Dimension 4: IATA Delay and IRROPS Taxonomy (8 Causes)
CAUSE_MASTER = [
    (1, "00", "No Delay", False),
    (2, "31", "Ground Turnaround", True),
    (3, "11", "Guest and Baggage", True),
    (4, "61", "Crew and Duty Positioning", True),
    (5, "41", "Technical and MRO", True),
    (6, "93", "Reactionary Inbound", True),
    (7, "71", "External ATC and Weather", False),
    (8, "85", "Immigration and Customs", False),
]
