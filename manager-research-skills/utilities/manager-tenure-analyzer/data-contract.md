# Data Contract — Manager Tenure Analyzer

## Required Data Concepts

| Concept | Description | Required |
|---|---|---|
| `manager_history_list` | Structured list of all managers: each entry contains manager name, start date, and end date (null if current) | Yes |
| `current_manager_start_date` | Start date of the current portfolio manager's tenure | Yes |
| `per_period_fund_return` | Annualized fund return for each manager's tenure period | Yes |
| `per_period_benchmark_return` | Annualized benchmark return for each manager's tenure period | Yes |
| `per_period_excess_return` | Per-period fund return minus benchmark return (computed) | Yes |
| `per_period_sharpe` | Sharpe ratio calculated over each manager's tenure period | Yes |
| `per_period_tracking_error` | Annualized tracking error for each manager's tenure period | Yes |
| `per_period_up_capture` | Up-capture ratio for each manager's tenure period | Yes |
| `per_period_down_capture` | Down-capture ratio for each manager's tenure period | Yes |
| `per_period_percentile_rank` | Percentile rank vs. category peers over each manager's tenure period | Yes |
| `market_cycle_flag` | Boolean + description: whether the current manager's tenure spans a full market cycle (20%+ drawdown + recovery) | Yes |
| `process_change_flag` | Boolean: whether a manager transition coincided with a documented change in investment process | Conditional |
| `analyst_people_commentary` | Analyst research text (People section) describing manager transitions, team composition, and continuity | Optional |

## Notes

- `manager_history_list` should include all managers for whom data is available, not just the current one. Historical managers may require supplementation from analyst research if structured data is unavailable.
- `per_period_*` fields are computed per distinct manager era — there will be one row per manager in the output table.
- `per_period_excess_return` is a computed field (fund return minus benchmark return) — not retrieved directly from a data source.
- `market_cycle_flag` is evaluated by the skill using market index data to identify drawdown/recovery events within the current manager's tenure.
- Any period under 3 years must be tagged with a `short_period_flag = true`.
