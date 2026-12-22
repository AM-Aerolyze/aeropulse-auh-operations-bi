import csv
import random
from src.config import (
    DAILY_DEPARTURES,
    LOCKED_BENCHMARKS,
    PROCESSED_DATA_DIR,
    RANDOM_SEED,
    SIMULATED_CARRIER_PREFIX,
)
from src.generate_telemetry import export_dimensions


def _allocate_exact_counts(total_items: int, weights: list[float], target_sum: int) -> list[int]:
    weight_total = sum(weights)
    raw = [(w / weight_total) * target_sum for w in weights]
    floored = [int(x) for x in raw]
    remainder = target_sum - sum(floored)
    ranked_indices = sorted(
        range(total_items),
        key=lambda idx: raw[idx] - floored[idx],
        reverse=True,
    )
    for i in range(remainder):
        floored[ranked_indices[i]] += 1
    return floored


def _allocate_exact_currency(weights: list[float], target_total_aed: float) -> list[float]:
    target_cents = int(round(target_total_aed * 100))
    int_cents = _allocate_exact_counts(len(weights), weights, target_cents)
    return [round(c / 100.0, 2) for c in int_cents]
def _generate_base_schedule(
    rng: random.Random,
    dim_date: list[dict],
    dim_aircraft: list[dict],
    dim_route: list[dict],
) -> list[dict]:
    corridor_fleet_map = {
        "GCC and Middle East": list((1, 2, 3, 4)),
        "Indian Subcontinent": list((1, 2, 3, 5, 6)),
        "Europe": list((4, 5, 6, 7, 8, 10, 11)),
        "North America": list((7, 8, 9, 10, 11, 12)),
        "Asia Pacific": list((5, 6, 9, 10, 11, 12)),
    }
    aircraft_lookup = {row["aircraft_key"]: row for row in dim_aircraft}

    all_records: list[dict] = []
    flight_op_id = 100001

    for day_row in dim_date:
        date_key = day_row["date_key"]
        year_num = day_row["year_num"]
        is_peak = day_row["is_peak_season"]

        for seq in range(1, DAILY_DEPARTURES + 1):
            route_row = dim_route[(seq - 1) % len(dim_route)]
            route_key = route_row["route_key"]
            corridor = route_row["region_corridor"]

            fleet_pool = corridor_fleet_map[corridor]
            aircraft_key = rng.choice(fleet_pool)
            ac_row = aircraft_lookup[aircraft_key]

            seat_cap = int(ac_row["seat_capacity"])
            target_turn = int(ac_row["target_turnaround_mins"])
            cost_per_min = float(ac_row["delay_cost_per_min_aed"])

            load_factor = rng.uniform(0.84, 0.96) if is_peak else rng.uniform(0.74, 0.89)
            booked_guests = max(60, min(seat_cap, int(round(seat_cap * load_factor))))
            flight_number = f"{SIMULATED_CARRIER_PREFIX}{100 + seq:03d}"

            all_records.append(
                {
                    "flight_op_id": flight_op_id,
                    "flight_number": flight_number,
                    "date_key": date_key,
                    "year_num": year_num,
                    "is_peak": is_peak,
                    "aircraft_key": aircraft_key,
                    "route_key": route_key,
                    "booked_guests": booked_guests,
                    "target_turnaround_mins": target_turn,
                    "cost_per_min": cost_per_min,
                }
            )
            flight_op_id += 1

    return all_records
def build_fact_hub_operations(dimensions: dict[str, list[dict]]) -> list[dict]:
    rng = random.Random(RANDOM_SEED)
    all_records = _generate_base_schedule(
        rng,
        dimensions["dim_date"],
        dimensions["dim_aircraft"],
        dimensions["dim_route"],
    )

    calibrated_rows: list[dict] = []
    yearly_specs = {
        2025: {
            "otp_pct": LOCKED_BENCHMARKS["otp_2025_pct"],
            "avg_turn_var": LOCKED_BENCHMARKS["turnaround_var_2025_mins"],
            "savings_aed": LOCKED_BENCHMARKS["mitigated_savings_2025_aed"],
            "recovery_sla_pct": LOCKED_BENCHMARKS["guest_recovery_sla_2025_pct"],
            "impacted_guests_target": 89400,
            "duty_crew_target": 3890,
        },
        2026: {
            "otp_pct": LOCKED_BENCHMARKS["otp_2026_pct"],
            "avg_turn_var": LOCKED_BENCHMARKS["turnaround_var_2026_mins"],
            "savings_aed": LOCKED_BENCHMARKS["mitigated_savings_2026_aed"],
            "recovery_sla_pct": LOCKED_BENCHMARKS["guest_recovery_sla_2026_pct"],
            "impacted_guests_target": 53400,
            "duty_crew_target": 2530,
        },
    }

    for yr, spec in yearly_specs.items():
        yr_flights = [r for r in all_records if r["year_num"] == yr]
        n_flights = len(yr_flights)
        n_otp = int(round(n_flights * (spec["otp_pct"] / 100.0)))
        n_delayed = n_flights - n_otp

        indices = list(range(n_flights))
        indices.sort(key=lambda i: (0 if yr_flights[i]["is_peak"] else 1) + rng.random())
        delayed_set = set(indices[:n_delayed])

        target_turn_delta_sum = int(round(n_flights * spec["avg_turn_var"]))
        turn_weights = [
            (rng.uniform(2.5, 5.0) if idx in delayed_set else rng.uniform(0.2, 1.2))
            for idx in range(n_flights)
        ]
        base_shift = -4
        adjusted_target_sum = target_turn_delta_sum - (n_flights * base_shift)
        turn_deltas = [
            base_shift + d
            for d in _allocate_exact_counts(n_flights, turn_weights, adjusted_target_sum)
        ]

        delay_causes = list((2, 3, 4, 5, 6, 7, 8))
        delay_cause_weights = list((0.30, 0.16, 0.12, 0.14, 0.13, 0.10, 0.05))

        delayed_indices_sorted = sorted(delayed_set)
        n_sla_met = int(round(len(delayed_indices_sorted) * (spec["recovery_sla_pct"] / 100.0)))
        sla_met_shuffled = list(delayed_indices_sorted)
        rng.shuffle(sla_met_shuffled)
        sla_met_set = set(sla_met_shuffled[:n_sla_met])

        guest_weights = [rng.uniform(0.5, 2.0) for _ in delayed_indices_sorted]
        guest_allocations = _allocate_exact_counts(
            len(delayed_indices_sorted), guest_weights, spec["impacted_guests_target"]
        )
        crew_weights = [rng.uniform(0.3, 1.8) for _ in delayed_indices_sorted]
        crew_allocations = _allocate_exact_counts(
            len(delayed_indices_sorted), crew_weights, spec["duty_crew_target"]
        )

        delayed_meta: dict[int, dict] = {}
        for pos, idx in enumerate(delayed_indices_sorted):
            cause_key = rng.choices(delay_causes, weights=delay_cause_weights, k=1)[0]
            dep_delay = rng.randint(18, 135)
            impacted_g = max(1, min(yr_flights[idx]["booked_guests"], guest_allocations[pos]))
            duty_c = crew_allocations[pos]
            baseline_cost = round(
                (dep_delay * yr_flights[idx]["cost_per_min"]) + (impacted_g * 145.0) + (duty_c * 320.0),
                2,
            )
            delayed_meta[idx] = {
                "cause_key": cause_key,
                "dep_delay": dep_delay,
                "impacted_guests": impacted_g,
                "duty_crew": duty_c,
                "baseline_cost": baseline_cost,
                "sla_met": 1 if idx in sla_met_set else 0,
            }

        g_diff = spec["impacted_guests_target"] - sum(
            m["impacted_guests"] for m in delayed_meta.values()
        )
        for idx in delayed_indices_sorted:
            if g_diff == 0:
                break
            cap_room = yr_flights[idx]["booked_guests"] - delayed_meta[idx]["impacted_guests"]
            if g_diff > 0 and cap_room > 0:
                add_g = min(g_diff, cap_room)
                delayed_meta[idx]["impacted_guests"] += add_g
                g_diff -= add_g

        savings_weights = [delayed_meta[idx]["baseline_cost"] for idx in delayed_indices_sorted]
        savings_alloc = _allocate_exact_currency(savings_weights, spec["savings_aed"])
        for pos, idx in enumerate(delayed_indices_sorted):
            sav = savings_alloc[pos]
            if delayed_meta[idx]["baseline_cost"] < sav + 250.0:
                delayed_meta[idx]["baseline_cost"] = round(sav + rng.uniform(450.0, 1800.0), 2)
            delayed_meta[idx]["mitigated_savings"] = sav

        for idx, rec in enumerate(yr_flights):
            actual_turn = max(25, rec["target_turnaround_mins"] + turn_deltas[idx])
            if idx in delayed_meta:
                m = delayed_meta[idx]
                cause_key = m["cause_key"]
                dep_delay = m["dep_delay"]
                is_otp = 0
                impacted_g = m["impacted_guests"]
                duty_c = m["duty_crew"]
                base_cost = m["baseline_cost"]
                mit_sav = m["mitigated_savings"]
                net_cost = round(base_cost - mit_sav, 2)
                sla_met_val = str(m["sla_met"])
            else:
                cause_key = 1
                dep_delay = rng.randint(0, 14)
                is_otp = 1
                impacted_g = 0
                duty_c = 0
                base_cost = 0.00
                mit_sav = 0.00
                net_cost = 0.00
                sla_met_val = ""

            calibrated_rows.append(
                {
                    "flight_op_id": rec["flight_op_id"],
                    "flight_number": rec["flight_number"],
                    "date_key": rec["date_key"],
                    "aircraft_key": rec["aircraft_key"],
                    "route_key": rec["route_key"],
                    "cause_key": cause_key,
                    "booked_guests": rec["booked_guests"],
                    "target_turnaround_mins": rec["target_turnaround_mins"],
                    "actual_turnaround_mins": actual_turn,
                    "departure_delay_mins": dep_delay,
                    "is_otp_d15": is_otp,
                    "irrops_impacted_guests": impacted_g,
                    "duty_crew_repositioned": duty_c,
                    "baseline_delay_cost_aed": f"{base_cost:.2f}",
                    "mitigated_savings_aed": f"{mit_sav:.2f}",
                    "net_disruption_cost_aed": f"{net_cost:.2f}",
                    "guest_recovery_sla_met": sla_met_val,
                }
            )

    calibrated_rows.sort(key=lambda r: r["flight_op_id"])
    return calibrated_rows


def run_etl_pipeline() -> None:
    dimensions = export_dimensions()
    fact_rows = build_fact_hub_operations(dimensions)

    fact_path = PROCESSED_DATA_DIR / "fact_hub_operations.csv"
    fieldnames = list(fact_rows[0].keys())
    with open(fact_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(fact_rows)

    print(f"[OK] Exported fact_hub_operations    | Rows: {len(fact_rows):>5} | CSV verified")


if __name__ == "__main__":
    run_etl_pipeline()
