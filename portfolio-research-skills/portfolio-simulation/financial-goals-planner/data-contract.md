# Data Contract — financial-goals-planner

## Inputs

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `current_value` | float | Yes | — | Current portfolio or savings balance in dollars. |
| `monthly_contribution` | float | Yes | — | Monthly cash contribution in dollars. |
| `goal_amount` | float | Yes | — | Target amount to accumulate in nominal dollars. |
| `target_years` | int | Yes | — | Years until the goal. Must be >= 1 and <= 50. |
| `risk_profile` | str | Yes | — | One of: "conservative", "moderate", "aggressive". |
| `inflation_rate` | float | No | 0.03 | Annual inflation rate for real-terms goal adjustment. If FRED_API_KEY is set, current CPI data is fetched automatically. |
| `num_simulations` | int | No | 2000 | Number of Monte Carlo paths. Must be >= 100 and <= 50000. |

## Risk Profile Assumptions

| Profile | Annual Return (mu) | Annual Volatility (sigma) |
|---|---|---|
| conservative | 5.0% (0.05) | 8.0% (0.08) |
| moderate | 7.0% (0.07) | 12.0% (0.12) |
| aggressive | 9.0% (0.09) | 16.0% (0.16) |

These are parametric assumptions; no market data is required.

## Outputs (JSON printed to stdout)

| Field | Type | Description |
|---|---|---|
| `probability_of_success` | float | Fraction of simulations where terminal value >= inflation_adjusted_goal. |
| `median_terminal_value` | float | Median portfolio value at target_years across all simulations. |
| `required_monthly_for_90pct` | float | Monthly contribution needed to achieve >= 90% success probability. |
| `shortfall_at_median` | float | median_terminal_value − inflation_adjusted_goal. Negative = shortfall; positive = surplus. |
| `inflation_adjusted_goal` | float | goal_amount discounted to today's dollars: goal_amount / (1 + inflation_rate)^target_years. |
| `projection_series` | dict[str, list[float]] | Keys: "5", "25", "50", "75", "95". Each is a list of annual portfolio values, length target_years+1. |
| `contribution_sweep` | dict | Keys: "monthly_contributions" (list[float]), "success_probabilities" (list[float]). Used to draw the probability-vs-contribution curve. |
| `inflation_rate_used` | float | Actual inflation rate used (from FRED or default). |
| `risk_profile_used` | dict | Keys: "mu" (float), "sigma" (float). Confirms which return/vol assumptions were applied. |

## Validation Rules
- `target_years` must be >= 1 and <= 50.
- `risk_profile` must be exactly one of "conservative", "moderate", "aggressive".
- `current_value` must be >= 0.
- `monthly_contribution` must be >= 0.
- `goal_amount` must be > 0.

## Error Output
On error, the script prints:
```json
{"error": "<message>", "traceback": "<optional traceback string>"}
```
