# Data Contract — momentum-rotation-model

## Inputs

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `universe_tickers` | list[str] | Yes | — | List of tickers forming the rotation universe. Must have >= 2 tickers. |
| `lookback_months` | int | No | 12 | Number of months in the momentum lookback window. |
| `skip_months` | int | No | 1 | Number of most-recent months to exclude (avoids short-term reversal). Set to 0 to use full lookback. |
| `top_n` | int | Yes | — | Number of assets to hold at each rebalance. Must be >= 1 and <= len(universe_tickers). |
| `rebalance_frequency` | str | No | "monthly" | "monthly" or "quarterly". |
| `start_date` | str (YYYY-MM-DD) | Yes | — | Backtest start date. |
| `end_date` | str (YYYY-MM-DD) | No | Today | Backtest end date. |
| `initial_value` | float | No | 10000 | Starting portfolio value in dollars. |
| `transaction_cost` | float | No | 0 | One-way transaction cost as a fraction (e.g. 0.001 = 0.1% per trade). |
| `risk_free_rate` | float | No | 0 | Annual risk-free rate for Sharpe ratio calculation. |

## Momentum Score Definition
For each asset at rebalance date T:
- Score = cumulative return from price(T − lookback_months − skip_months) to price(T − skip_months)
- Formula: (price_end / price_start) − 1

## Outputs (JSON printed to stdout)

| Field | Type | Description |
|---|---|---|
| `portfolio_return_series` | dict[str, float] | Date (YYYY-MM-DD) → portfolio value. Daily values throughout backtest. |
| `equal_weight_return_series` | dict[str, float] | Date → equal-weight benchmark portfolio value for comparison. |
| `holdings_history` | dict[str, list[str]] | Rebalance date → list of selected tickers at that date. |
| `momentum_scores_history` | dict[str, dict[str, float]] | Rebalance date → {ticker: momentum_score} for all universe members. |
| `cagr` | float | Strategy compound annual growth rate. |
| `sharpe` | float | Annualised Sharpe ratio. |
| `max_drawdown` | float | Maximum peak-to-trough drawdown (negative float, e.g. -0.25 = -25%). |
| `avg_monthly_turnover` | float | Average fraction of portfolio turned over per rebalance period. |
| `equal_weight_cagr` | float | Equal-weight benchmark CAGR for comparison. |
| `equal_weight_sharpe` | float | Equal-weight benchmark Sharpe ratio. |
| `equal_weight_max_drawdown` | float | Equal-weight benchmark max drawdown. |
| `ticker_hold_counts` | dict[str, int] | Number of rebalance periods each ticker was in the top_n. |
| `backtest_summary` | dict | Keys: start_date, end_date, num_rebalances, num_tickers, top_n, lookback_months, skip_months. |

## Validation Rules
- `universe_tickers` must have >= 2 unique tickers.
- `top_n` must be >= 1 and < len(universe_tickers).
- `lookback_months` must be >= 1 and <= 60.
- `skip_months` must be >= 0 and < lookback_months.
- `rebalance_frequency` must be "monthly" or "quarterly".
- `start_date` must leave enough history for at least lookback_months + skip_months of data before the first rebalance.

## Error Output
On error, the script prints:
```json
{"error": "<message>", "traceback": "<optional traceback string>"}
```
