# Data Contract: portfolio-performance-attribution

## Inputs

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `tickers` | `list[str]` | Yes | — | Portfolio holding tickers |
| `weights` | `list[float]` | Yes | — | Portfolio weights; must sum to 1.0 |
| `benchmark` | `str` or `dict[str, float]` | Yes | — | Benchmark: single ticker (e.g. `"SPY"`) or custom `{ticker: weight}` dict |
| `start_date` | `str` | Yes | — | Attribution period start `YYYY-MM-DD` |
| `end_date` | `str` | Yes | — | Attribution period end `YYYY-MM-DD` |

---

## Outputs

```json
{
  "attribution_table": [
    {
      "ticker": "AAPL",
      "portfolio_weight": 0.4,
      "benchmark_weight": 0.35,
      "active_weight": 0.05,
      "portfolio_return": 0.1523,
      "benchmark_return": 0.1187,
      "relative_return": 0.0336,
      "allocation_effect": 0.0021,
      "selection_effect": 0.0118,
      "interaction_effect": 0.0017,
      "total_effect": 0.0156
    }
  ],
  "aggregate_allocation_effect": 0.0034,
  "aggregate_selection_effect": 0.0213,
  "aggregate_interaction_effect": 0.0008,
  "total_active_return": 0.0255,
  "portfolio_total_return": 0.1423,
  "benchmark_total_return": 0.1168,
  "top_contributors": [
    {"ticker": "AAPL", "total_effect": 0.0156},
    {"ticker": "MSFT", "total_effect": 0.0089}
  ],
  "top_detractors": [
    {"ticker": "BND", "total_effect": -0.0034},
    {"ticker": "GLD", "total_effect": -0.0021}
  ],
  "start_date": "2022-01-01",
  "end_date": "2023-12-31",
  "benchmark_used": "custom",
  "tickers_dropped": []
}
```

### Output Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `attribution_table` | `list[dict]` | Per-holding BHB attribution breakdown |
| `attribution_table[].ticker` | `str` | Ticker symbol |
| `attribution_table[].portfolio_weight` | `float` | Weight in the portfolio |
| `attribution_table[].benchmark_weight` | `float` | Weight in the benchmark (0 if not in benchmark) |
| `attribution_table[].active_weight` | `float` | Portfolio weight minus benchmark weight |
| `attribution_table[].portfolio_return` | `float` | Holding's total return over the period |
| `attribution_table[].benchmark_return` | `float` | Holding's return in the benchmark context (or benchmark total return if single-ticker benchmark) |
| `attribution_table[].relative_return` | `float` | Portfolio return minus benchmark return for this holding |
| `attribution_table[].allocation_effect` | `float` | BHB allocation effect: `(portfolio_weight - benchmark_weight) × (benchmark_return - total_benchmark_return)` |
| `attribution_table[].selection_effect` | `float` | BHB selection effect: `benchmark_weight × (portfolio_return - benchmark_return)` |
| `attribution_table[].interaction_effect` | `float` | BHB interaction effect: `(portfolio_weight - benchmark_weight) × (portfolio_return - benchmark_return)` |
| `attribution_table[].total_effect` | `float` | Sum of allocation + selection + interaction effects |
| `aggregate_allocation_effect` | `float` | Sum of allocation effects across all holdings |
| `aggregate_selection_effect` | `float` | Sum of selection effects across all holdings |
| `aggregate_interaction_effect` | `float` | Sum of interaction effects across all holdings |
| `total_active_return` | `float` | Portfolio total return minus benchmark total return |
| `portfolio_total_return` | `float` | Period total return of the portfolio |
| `benchmark_total_return` | `float` | Period total return of the benchmark |
| `top_contributors` | `list[dict]` | Top 3 holdings by positive total effect |
| `top_detractors` | `list[dict]` | Top 3 holdings by most negative total effect |
| `benchmark_used` | `str` | `"single_ticker"`, `"custom"`, or `"equal_weight_fallback"` |

---

## BHB Formula Reference

Let:
- `wp` = portfolio weight of holding i
- `wb` = benchmark weight of holding i
- `rp` = return of holding i in the portfolio
- `rb` = return of holding i in the benchmark
- `Rb` = total benchmark return

Then:
- **Allocation Effect** = `(wp - wb) × (rb - Rb)`
- **Selection Effect** = `wb × (rp - rb)`
- **Interaction Effect** = `(wp - wb) × (rp - rb)`
- **Total Effect** = Allocation + Selection + Interaction

The sum of total effects across all holdings equals the total active return:
`Sum(total_effect_i) ≈ portfolio_total_return - benchmark_total_return`

---

## Notes
- Returns are computed as simple period total returns (not annualised).
- For single-ticker benchmarks (e.g. SPY), each portfolio holding's "benchmark return" is estimated as the return of that holding in isolation weighted by its benchmark share. The overall benchmark return is the return of the SPY ticker over the period.
- Attribution accuracy improves with more granular benchmark weight data.
