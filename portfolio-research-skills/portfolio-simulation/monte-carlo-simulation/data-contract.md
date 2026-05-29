# Data Contract — monte-carlo-simulation

## Inputs

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `tickers` | list[str] | No | null | Asset tickers (e.g. ["SPY","AGG"]). If provided, historical params estimated via yfinance. |
| `weights` | list[float] | Yes (if tickers) | — | Portfolio weights corresponding to tickers; must sum to 1.0. |
| `expected_returns` | dict[str, float] | No | Estimated from history | Per-asset annual expected return override (e.g. {"SPY": 0.08}). |
| `volatilities` | dict[str, float] | No | Estimated from history | Per-asset annual volatility override (e.g. {"SPY": 0.16}). |
| `correlation_matrix` | dict[str, dict[str, float]] | No | Estimated from history | Pairwise correlations, e.g. {"SPY": {"AGG": -0.1}, "AGG": {"SPY": -0.1}}. |
| `years` | int | Yes | — | Simulation horizon in years. |
| `num_simulations` | int | No | 1000 | Number of Monte Carlo paths. |
| `initial_value` | float | Yes | — | Starting portfolio value in dollars. |
| `annual_contribution` | float | No | 0 | Annual cash contribution added at end of each year. |
| `withdrawal_rate` | float | No | 0 | Annual withdrawal as fraction of current portfolio value (e.g. 0.04 = 4%). |
| `target_value` | float | No | null | Dollar threshold for computing probability of reaching target. |
| `start_date` | str (YYYY-MM-DD) | No | 5 years ago | Start of historical window for parameter estimation. |
| `end_date` | str (YYYY-MM-DD) | No | Today | End of historical window for parameter estimation. |

## Outputs (JSON printed to stdout)

| Field | Type | Description |
|---|---|---|
| `percentile_paths` | dict[str, list[float]] | Keys: "5", "25", "50", "75", "95". Each value is a list of annual portfolio values length `years+1` (index 0 = initial_value). |
| `probability_of_reaching_target` | float or null | Fraction of simulations where terminal value >= target_value. Null if target_value not specified. |
| `probability_of_ruin` | float or null | Fraction of simulations where portfolio reaches zero before end of horizon. Null if withdrawal_rate = 0. |
| `median_terminal_value` | float | Median terminal portfolio value across all simulations. |
| `mean_terminal_value` | float | Mean terminal portfolio value across all simulations. |
| `cagr_median` | float | Annualised growth rate implied by median_terminal_value relative to initial_value. |
| `paths_summary_stats` | dict | Keys: `std_terminal` (float), `min_terminal` (float), `max_terminal` (float). |

## Validation Rules
- `weights` must sum to 1.0 (±0.001 tolerance).
- `years` must be >= 1 and <= 50.
- `num_simulations` must be >= 100 and <= 50000.
- `withdrawal_rate` must be in [0, 1).
- If `tickers` is provided, `expected_returns`, `volatilities`, and `correlation_matrix` are optional overrides; any field not overridden is estimated from history.
- If `tickers` is not provided, `expected_returns` and `volatilities` are required; `correlation_matrix` defaults to identity (uncorrelated).

## Error Output
On error, the script prints:
```json
{"error": "<message>", "traceback": "<optional traceback string>"}
```
