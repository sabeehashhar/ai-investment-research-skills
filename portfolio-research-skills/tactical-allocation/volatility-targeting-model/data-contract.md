# Data Contract — volatility-targeting-model

## Inputs

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `tickers` | list[str] | Yes | — | Base portfolio holdings. |
| `weights` | list[float] | Yes | — | Portfolio weights summing to 1.0. |
| `target_volatility` | float | No | 0.10 | Target annualised volatility (e.g. 0.10 = 10%). Must be > 0 and < 2. |
| `lookback_vol_window` | int | No | 21 | Rolling window (trading days) for realised volatility estimation. Must be >= 5. |
| `max_leverage` | float | No | 1.0 | Maximum portfolio weight. Set > 1.0 to allow leverage (e.g. 1.5 = 150% portfolio). |
| `rebalance_frequency` | str | No | "daily" | "daily", "weekly", or "monthly". |
| `safe_haven_ticker` | str | No | "SHY" | Ticker held for the non-portfolio allocation. Use "CASH" for 0% return. |
| `start_date` | str (YYYY-MM-DD) | Yes | — | Backtest start date. |
| `end_date` | str (YYYY-MM-DD) | No | Today | Backtest end date. |
| `valuation_star_rating` | float | No | null | Weighted-average Morningstar star rating (1.0–5.0) for valuation-aware vol scalar. See SKILL.md for adjustment rules. |

## Valuation Star Rating Scalar

| Avg Star Rating | Effective Target Vol Adjustment |
|---|---|
| < 2.0 (overvalued) | target_vol * 0.80 (reduce by 20%) |
| 2.0 – 4.0 (fairly valued) | No adjustment |
| > 4.0 (undervalued) | target_vol * 1.10 (increase by 10%) |

For field mappings required to retrieve star ratings from a specific provider, see `_providers-internal/morningstar/` (gitignored).

## Outputs (JSON printed to stdout)

| Field | Type | Description |
|---|---|---|
| `leverage_history` | dict[str, float] | Date → portfolio position scale (0.0 to max_leverage). One entry per rebalance date. |
| `realised_vol_series` | dict[str, float] | Date → annualised realised volatility at each rebalance date. |
| `targeted_return_series` | dict[str, float] | Date → cumulative portfolio value (starting from 100). Daily values. |
| `constant_weight_return_series` | dict[str, float] | Date → cumulative constant-weight portfolio value (starting from 100). |
| `avg_leverage` | float | Average position scale across all rebalance dates. |
| `pct_time_at_max_leverage` | float | Fraction of rebalance dates where scale = max_leverage. |
| `targeted_cagr` | float | Vol-targeted strategy CAGR. |
| `targeted_max_drawdown` | float | Vol-targeted strategy max drawdown (negative float). |
| `targeted_sharpe` | float | Vol-targeted strategy Sharpe ratio. |
| `constant_weight_cagr` | float | Constant-weight strategy CAGR. |
| `constant_weight_max_drawdown` | float | Constant-weight strategy max drawdown (negative float). |
| `constant_weight_sharpe` | float | Constant-weight strategy Sharpe ratio. |
| `effective_target_vol` | float | Actual target_vol used after Morningstar scalar adjustment (or same as input if no override). |
| `valuation_scalar_applied` | float or null | The multiplier applied due to star rating (e.g. 0.80, 1.10, or 1.0). Null if no override. |
| `backtest_summary` | dict | Keys: start_date, end_date, target_volatility, effective_target_vol, lookback_vol_window, max_leverage, rebalance_frequency, num_trading_days. |

## Validation Rules
- `weights` must sum to 1.0 (±0.001 tolerance).
- `target_volatility` must be > 0 and < 2.
- `lookback_vol_window` must be >= 5.
- `max_leverage` must be > 0.
- `rebalance_frequency` must be "daily", "weekly", or "monthly".
- `valuation_star_rating` must be in [1.0, 5.0] if provided.

## Error Output
On error, the script prints:
```json
{"error": "<message>", "traceback": "<optional traceback string>"}
```
