# Data Contract — Stress Period Intelligence

This document defines every data concept required by the Stress Period Intelligence skill. Concept names are provider-agnostic. Mapping to specific provider IDs is in `providers/`.

---

## Concepts

| Concept | Type | Description |
|---|---|---|
| `manager_tenure_start_date` | date | Date the current lead manager assumed management of the fund; anchors all stress period filtering |
| `stress_period_definitions` | list of {name, start_date, end_date} | Named stress periods considered for analysis; filtered to manager tenure |
| `fund_return_per_stress_period` | list of {period_name, return%} | Fund total return for each applicable stress period |
| `benchmark_return_per_stress_period` | list of {period_name, return%} | Primary benchmark total return for each applicable stress period |
| `category_return_per_stress_period` | list of {period_name, return%} | Category peer average/median total return for each applicable stress period |
| `excess_return_per_stress_period` | list of {period_name, excess_return%} | Fund return minus benchmark return for each applicable stress period |
| `percentile_rank_per_stress_period` | list of {period_name, rank} | Category percentile rank for fund return in each applicable stress period |
| `recovery_return_per_stress_period` | list of {period_name, fund_return%, benchmark_return%, category_return%} | Fund, benchmark, and category returns during the recovery period following each drawdown |
| `custom_drawdown_periods` | list of {start_date, end_date, benchmark_drawdown%} | Any additional periods within manager tenure where benchmark peak-to-trough drawdown exceeded 15% |
| `style_regime_performance` | list of {regime_name, fund_return%, benchmark_return%} | Fund and benchmark returns segmented by style regime (e.g., growth-led, value-led, defensive) |
| `stress_verdict` | enum: Defensive / Market-Like / Amplifying | Final stress characterization with qualifying conditions |
