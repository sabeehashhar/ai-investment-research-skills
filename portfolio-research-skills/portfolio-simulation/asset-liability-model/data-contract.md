# Data Contract — asset-liability-model

## Inputs

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `tickers` | list[str] | Yes | — | Asset portfolio tickers (e.g. ["SPY", "TLT", "AGG"]). |
| `weights` | list[float] | Yes | — | Portfolio weights summing to 1.0. |
| `current_asset_value` | float | Yes | — | Current total market value of assets in dollars. |
| `liability_schedule` | list[dict] | Yes | — | Future liability cash flows. Each dict: `{"year": int, "amount": float}`. Year is relative to today (e.g. year=1 means one year from now). |
| `discount_rate` | float | Yes | — | Annual discount rate for computing PV of liabilities (e.g. 0.04 = 4%). |
| `start_date` | str (YYYY-MM-DD) | No | 5 years ago | Start of historical window for parameter estimation. |
| `end_date` | str (YYYY-MM-DD) | No | Today | End of historical window for parameter estimation. |
| `num_simulations` | int | No | 1000 | Number of Monte Carlo paths. |

## Liability Schedule Format
```json
{
  "liability_schedule": [
    {"year": 1, "amount": 50000},
    {"year": 2, "amount": 50000},
    {"year": 5, "amount": 200000},
    {"year": 10, "amount": 500000}
  ]
}
```
Years need not be consecutive. Amounts are nominal dollar obligations.

## Outputs (JSON printed to stdout)

| Field | Type | Description |
|---|---|---|
| `funding_ratio` | float | Current funding ratio: current_asset_value / pv_liabilities. |
| `pv_liabilities` | float | Present value of all future liabilities at discount_rate. |
| `asset_duration` | float | Weighted modified duration of the asset portfolio (years). Approximated from historical return sensitivity. |
| `liability_duration` | float | Modified duration of the liability schedule (years). |
| `duration_gap` | float | asset_duration − liability_duration. |
| `probability_of_shortfall` | float | Fraction of simulations where assets < PV remaining liabilities at any year. |
| `surplus_percentiles` | dict[str, float] | Terminal (final liability year) surplus/deficit at percentiles "5", "25", "50", "75", "95". Positive = surplus. |
| `funding_ratio_series` | dict[str, list[float]] | Percentile funding ratio paths by year. Keys: "5", "25", "50", "75", "95". |
| `liability_years` | list[int] | Sorted list of all years in the liability schedule. |
| `inputs_echo` | dict | Echo of key inputs for verification. |

## Validation Rules
- `weights` must sum to 1.0 (±0.001 tolerance).
- `discount_rate` must be > 0 and < 1.
- `liability_schedule` must contain at least 1 entry with `year` >= 1 and `amount` > 0.
- `current_asset_value` must be > 0.
- `num_simulations` must be >= 100 and <= 50000.

## Error Output
On error, the script prints:
```json
{"error": "<message>", "traceback": "<optional traceback string>"}
```
