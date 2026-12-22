import csv
from decimal import Decimal, ROUND_HALF_UP
import unittest
from src.config import LOCKED_BENCHMARKS, PROCESSED_DATA_DIR


def _round_std(value: float, decimals: int = 2) -> float:
    quant = Decimal("1." + ("0" * decimals))
    return float(Decimal(str(value)).quantize(quant, rounding=ROUND_HALF_UP))


def _load_csv(filename: str) -> list[dict]:
    path = PROCESSED_DATA_DIR / filename
    with open(path, mode="r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class TestAeroPulseUATSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.dim_date = _load_csv("dim_date.csv")
        cls.dim_aircraft = _load_csv("dim_aircraft.csv")
        cls.dim_route = _load_csv("dim_route.csv")
        cls.dim_cause = _load_csv("dim_disruption_cause.csv")
        cls.fact_ops = _load_csv("fact_hub_operations.csv")
        cls.date_year_map = {r["date_key"]: int(r["year_num"]) for r in cls.dim_date}

    def test_01_row_counts_and_primary_keys(self) -> None:
        self.assertEqual(len(self.dim_date), 730)
        self.assertEqual(len(self.dim_aircraft), 12)
        self.assertEqual(len(self.dim_route), 24)
        self.assertEqual(len(self.dim_cause), 8)
        self.assertEqual(len(self.fact_ops), LOCKED_BENCHMARKS["total_flights"])

        op_ids = {r["flight_op_id"] for r in self.fact_ops}
        self.assertEqual(len(op_ids), LOCKED_BENCHMARKS["total_flights"])

    def test_02_referential_integrity(self) -> None:
        valid_dates = set(self.date_year_map.keys())
        valid_aircraft = {r["aircraft_key"] for r in self.dim_aircraft}
        valid_routes = {r["route_key"] for r in self.dim_route}
        valid_causes = {r["cause_key"] for r in self.dim_cause}

        for row in self.fact_ops:
            self.assertIn(row["date_key"], valid_dates)
            self.assertIn(row["aircraft_key"], valid_aircraft)
            self.assertIn(row["route_key"], valid_routes)
            self.assertIn(row["cause_key"], valid_causes)

    def test_03_otp_and_turnaround_parity(self) -> None:
        for yr, expected_otp, expected_turn in (
            (2025, LOCKED_BENCHMARKS["otp_2025_pct"], LOCKED_BENCHMARKS["turnaround_var_2025_mins"]),
            (2026, LOCKED_BENCHMARKS["otp_2026_pct"], LOCKED_BENCHMARKS["turnaround_var_2026_mins"]),
        ):
            yr_rows = [r for r in self.fact_ops if self.date_year_map[r["date_key"]] == yr]
            otp_pct = _round_std((sum(int(r["is_otp_d15"]) for r in yr_rows) / len(yr_rows)) * 100)
            turn_var = _round_std(
                sum(int(r["actual_turnaround_mins"]) - int(r["target_turnaround_mins"]) for r in yr_rows)
                / len(yr_rows)
            )
            self.assertEqual(otp_pct, expected_otp)
            self.assertEqual(turn_var, expected_turn)

    def test_04_financial_and_guest_recovery_parity(self) -> None:
        sav_2025 = _round_std(
            sum(
                float(r["mitigated_savings_aed"])
                for r in self.fact_ops
                if self.date_year_map[r["date_key"]] == 2025
            )
        )
        sav_2026 = _round_std(
            sum(
                float(r["mitigated_savings_aed"])
                for r in self.fact_ops
                if self.date_year_map[r["date_key"]] == 2026
            )
        )
        self.assertEqual(sav_2025, LOCKED_BENCHMARKS["mitigated_savings_2025_aed"])
        self.assertEqual(sav_2026, LOCKED_BENCHMARKS["mitigated_savings_2026_aed"])
        self.assertEqual(_round_std(sav_2025 + sav_2026), LOCKED_BENCHMARKS["mitigated_savings_total_aed"])

        total_guests = sum(int(r["irrops_impacted_guests"]) for r in self.fact_ops)
        total_crew = sum(int(r["duty_crew_repositioned"]) for r in self.fact_ops)
        self.assertEqual(total_guests, LOCKED_BENCHMARKS["total_impacted_guests"])
        self.assertEqual(total_crew, LOCKED_BENCHMARKS["total_duty_crew_repositioned"])

        for yr, expected_sla in (
            (2025, LOCKED_BENCHMARKS["guest_recovery_sla_2025_pct"]),
            (2026, LOCKED_BENCHMARKS["guest_recovery_sla_2026_pct"]),
        ):
            disrupted = [
                r
                for r in self.fact_ops
                if self.date_year_map[r["date_key"]] == yr and int(r["irrops_impacted_guests"]) > 0
            ]
            sla_pct = _round_std(
                (sum(int(r["guest_recovery_sla_met"]) for r in disrupted) / len(disrupted)) * 100
            )
            self.assertEqual(sla_pct, expected_sla)


if __name__ == "__main__":
    unittest.main(verbosity=2)
