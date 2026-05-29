# Data Contract — moving-average-model

## Inputs

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `tickers` | list[str] | Yes | — | Portfolio asset tickers. |
| `weights` | list[float] | Yes | — | Portfolio weights summing to 1.0. |
| `short_ma` | int | No | 50 | Short moving average window in trading days. Must be >= 2. |
| `long_ma` | int | No | 200 | Long moving average window in trading days. Must be > short_ma. |
| `signal_type` | str | No | "crossover" | "crossover" = bullish when short_ma > long_ma; "price_above_ma" = bullish when portfolio price > long_ma value. |
| `safe_haven_ticker` | str | No | "SHY" | Ticker to hold when signal is bearish (e.g. "SHY", "BIL", "CASH"). Use "CASH" for 0% return. |
| `start_date` | str (YYYY-MM-DD) | Yes | — | Backtest start date. Requires at least `long_ma` trading days of prior history. |
| `end_date` | str (YYYY-MM-DD) | No | Today | Backtest end date. |
| `transaction_cost` | float | No | 0 | One-way transaction cost per signal change as fraction of portfolio (e.g. 0.001 = 0.1%). |
| `risk_free_rate` | float | No | 0 | Annual risk-free rate for Sharpe ratio calculation. |

## Signal Type Details

| Signal Type | Bullish Condition | Bearish Condition |
|---|---|---|
| crossover | short_ma_value > long_ma_value | short_ma_value <= long_ma_value |
| price_above_ma | portfolio_price > long_ma_value | portfolio_price <= long_ma_value |

## Outputs (JSON printed to stdout)

| Field | Type | Description |
|---|---|---|
| `signal_history` | dict[str, dict] | Date → {signal: "bull"/"bear", short_ma_value: float, long_ma_value: float, portfolio_price: float}. Daily, starting from first valid MA date. |
| `tactical_return_series` | dict[str, float] | Date → cumulative portfolio value (starting from initial_value=100). |
| `buyhold_return_series` | dict[str, float] | Date → cumulative buy-and-hold portfolio value (starting from 100). |
| `time_in_market_pct` | float | Fraction of days with bullish signal (in risky portfolio). |
| `num_signals` | int | Number of bull/bear signal transitions. |
| `tactical_cagr` | float | Tactical strategy CAGR. |
| `buyhold_cagr` | float | Buy-and-hold CAGR. |
| `tactical_sharpe` | float | Tactical strategy Sharpe ratio. |
| `buyhold_sharpe` | float | Buy-and-hold Sharpe ratio. |
| `tactical_max_drawdown` | float | Tactical max drawdown (negative float). |
| `buyhold_max_drawdown` | float | Buy-and-hold max drawdown (negative float). |
| `safe_haven_ticker_used` | str | Confirms the safe-haven ticker used. |
| `backtest_summary` | dict | Keys: start_date, end_date, short_ma, long_ma, signal_type, num_trading_days. |

## Validation Rules
- `weights` must sum to 1.0 (±0.001 tolerance).
- `short_ma` must be >= 2.
- `long_ma` must be > `short_ma`.
- `signal_type` must be "crossover" or "price_above_ma".
- `start_date` must be provided.

## Error Output
On error, the script prints:
```json
{"error": "<message>", "traceback": "<optional traceback string>"}
```
