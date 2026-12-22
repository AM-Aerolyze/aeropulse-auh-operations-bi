-- ============================================================================
-- AeroPulse AUH: Hub Operations and Guest Recovery BI Suite
-- Script: sql/03_executive_kpi_queries.sql
-- Purpose: Boardroom KPI reconciliation queries (CTEs, window functions, YoY
--          variance, corridor SLA performance, and controllable delay pareto).
-- ============================================================================

-- QUERY 1: Executive YoY Headline Scorecard (2025 vs 2026)
WITH yearly_kpis AS (
    SELECT
        d.year_num,
        COUNT(f.flight_op_id) AS total_departures,
        ROUND(AVG(f.is_otp_d15) * 100.0, 2) AS otp_d15_pct,
        ROUND(AVG(f.actual_turnaround_mins - f.target_turnaround_mins), 2) AS avg_turnaround_var_mins,
        SUM(f.irrops_impacted_guests) AS impacted_guests,
        SUM(f.duty_crew_repositioned) AS duty_crew_protected,
        ROUND(SUM(f.baseline_delay_cost_aed), 2) AS baseline_exposure_aed,
        ROUND(SUM(f.mitigated_savings_aed), 2) AS mitigated_savings_aed,
        ROUND(SUM(f.net_disruption_cost_aed), 2) AS net_disruption_cost_aed,
        ROUND((SUM(f.mitigated_savings_aed) / SUM(f.baseline_delay_cost_aed)) * 100.0, 2) AS cost_avoidance_rate_pct,
        ROUND(
            (SUM(CASE WHEN f.irrops_impacted_guests > 0 THEN f.guest_recovery_sla_met ELSE 0 END) * 100.0) /
            SUM(CASE WHEN f.irrops_impacted_guests > 0 THEN 1 ELSE 0 END),
            2
        ) AS guest_recovery_sla_pct
    FROM fact_hub_operations f
    INNER JOIN dim_date d ON f.date_key = d.date_key
    GROUP BY d.year_num
)
SELECT
    year_num,
    total_departures,
    otp_d15_pct,
    ROUND(otp_d15_pct - LAG(otp_d15_pct) OVER (ORDER BY year_num), 2) AS otp_yoy_pp_change,
    avg_turnaround_var_mins,
    impacted_guests,
    duty_crew_protected,
    mitigated_savings_aed,
    ROUND(
        ((mitigated_savings_aed - LAG(mitigated_savings_aed) OVER (ORDER BY year_num)) /
        LAG(mitigated_savings_aed) OVER (ORDER BY year_num)) * 100.0,
        2
    ) AS savings_yoy_growth_pct,
    cost_avoidance_rate_pct,
    guest_recovery_sla_pct
FROM yearly_kpis
ORDER BY year_num;

-- QUERY 2: Controllable vs External Delay Exposure and Pareto Breakdown
SELECT
    c.iata_delay_code,
    c.cause_category,
    CASE WHEN c.is_controllable = 1 THEN 'Controllable' ELSE 'External' END AS governance_scope,
    COUNT(f.flight_op_id) AS delayed_flights,
    SUM(f.departure_delay_mins) AS total_delay_mins,
    ROUND(
        (SUM(f.departure_delay_mins) * 100.0) /
        SUM(SUM(f.departure_delay_mins)) OVER (),
        2
    ) AS share_of_delay_mins_pct,
    ROUND(SUM(f.mitigated_savings_aed), 2) AS mitigated_savings_aed,
    ROUND(SUM(f.net_disruption_cost_aed), 2) AS net_disruption_cost_aed
FROM fact_hub_operations f
INNER JOIN dim_disruption_cause c ON f.cause_key = c.cause_key
WHERE f.is_otp_d15 = 0
GROUP BY c.cause_key, c.iata_delay_code, c.cause_category, c.is_controllable
ORDER BY total_delay_mins DESC;

-- QUERY 3: AUH Terminal Pier and Regional Corridor Performance Matrix
SELECT
    r.terminal_pier,
    r.region_corridor,
    COUNT(f.flight_op_id) AS departures,
    ROUND(AVG(f.is_otp_d15) * 100.0, 2) AS otp_d15_pct,
    ROUND(AVG(f.actual_turnaround_mins - f.target_turnaround_mins), 2) AS avg_turnaround_var_mins,
    ROUND(SUM(f.mitigated_savings_aed), 2) AS mitigated_savings_aed
FROM fact_hub_operations f
INNER JOIN dim_route r ON f.route_key = r.route_key
GROUP BY r.terminal_pier, r.region_corridor
ORDER BY mitigated_savings_aed DESC;
