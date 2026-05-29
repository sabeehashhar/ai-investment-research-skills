# Data Contract — Trading Skill Analyzer

## Required Data Concepts

| Concept | Description | Required |
|---|---|---|
| `actual_fund_return` | Annualized fund return over the manager's tenure period (and standard trailing windows) | Yes |
| `benchmark_return` | Annualized benchmark return over the same period | Yes |
| `manager_tenure_start_date` | Start date of the current manager's tenure; defines the evaluation window | Yes |
| `turnover_ratio` | Annual portfolio turnover as a percentage of AUM; most recent and 5-year average | Yes |
| `attribution_selection_effect` | Brinson-Hood-Beebower selection effect: contribution to active return from individual security picks, holding sector weights constant | Yes |
| `attribution_allocation_effect` | BHB allocation effect: contribution to active return from sector over/underweights | Yes |
| `attribution_interaction_effect` | BHB interaction effect: joint contribution of allocation and selection timing decisions | Yes |
| `attribution_period` | The time period over which attribution was calculated (e.g., "3-year trailing ending YYYY-MM-DD") | Yes |
| `trading_philosophy_narrative` | Qualitative analyst research text describing the manager's trading approach and philosophy | Optional |
| `trading_skill_verdict` | Computed output: Skilled Trader / Neutral / Trading Detracted Value | Output |

## Notes

- `attribution_*` fields follow the Brinson-Hood-Beebower decomposition. If a different attribution methodology is used by the data provider, document the methodology name explicitly.
- Retrieve `attribution_*` fields for multiple periods where available: trailing 1yr, 3yr, and 5yr. Each period produces one row in the output table.
- `trading_skill_verdict` is computed by the skill based on the pattern of interaction effects across periods — it is not retrieved from any data source.
- If attribution data is unavailable, the skill falls back to a proxy analysis using `turnover_ratio` and `actual_fund_return` vs. `benchmark_return` only; document this fallback in the output.
