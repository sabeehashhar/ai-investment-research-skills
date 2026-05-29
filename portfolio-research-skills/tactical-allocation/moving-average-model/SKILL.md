# moving-average-model

## Purpose
Backtest a moving-average tactical overlay strategy that switches between a risky portfolio and a safe haven based on moving-average signals (golden cross / death cross or price-above-MA). Quantifies how the overlay affects risk-adjusted returns versus a buy-and-hold benchmark.

## Trigger Phrases
- "Moving average tactical strategy"
- "Golden cross / death cross backtest"
- "50-day / 200-day moving average signal"
- "Price above MA strategy"
- "When to be in / out of the market using moving averages"
- "Tactical overlay using moving averages"
- "Compare MA strategy vs buy and hold"
- "Trend-following with moving averages"

## Workflow

### Step 1 — Gather Inputs
Collect from the user:
- `tickers` (list) — portfolio holdings
- `weights` (list) — portfolio weights summing to 1.0
- `short_ma` (int, default 50) — short moving average window in trading days
- `long_ma` (int, default 200) — long moving average window in trading days
- `signal_type` (str) — "crossover" (bullish when short_ma > long_ma) or "price_above_ma" (bullish when portfolio price > long_ma)
- `safe_haven_ticker` (str, default "SHY") — asset held when signal is bearish
- `start_date` / `end_date` (strings)

### Step 2 — Run Script
Execute `scripts/run_moving_average_model.py` with inputs as JSON.

The script:
- Fetches price data for portfolio tickers and safe-haven via yfinance
- Constructs a blended portfolio price series: weighted sum of normalised individual prices
- Computes rolling short_ma and long_ma on the blended price series
- Generates daily signals: "bull" when conditions met, "bear" otherwise
- Computes daily returns for: (a) tactical strategy (bull → portfolio; bear → safe haven), (b) buy-and-hold portfolio
- Outputs full daily return series, signal history, and performance statistics

### Step 3 — Parse Script Output
Extract from the JSON output:
- `signal_history` — dict date→{signal, short_ma_value, long_ma_value}
- `tactical_return_series` — dict date→cumulative value
- `buyhold_return_series` — dict date→cumulative value
- `time_in_market_pct` — fraction of days with bullish signal
- `num_signals` — number of signal changes (bull→bear or bear→bull transitions)
- `tactical_cagr` / `buyhold_cagr`
- `tactical_max_drawdown` / `buyhold_max_drawdown`
- `tactical_sharpe` / `buyhold_sharpe`

### Step 4 — Generate Chart
Render a dual-axis chart:
1. **Top panel — Price chart with MA lines**: portfolio blended price (black line), short_ma (blue line), long_ma (red line), with shaded green/red background indicating bull/bear regimes
2. **Bottom panel — Cumulative return comparison**: tactical strategy vs buy-and-hold, both indexed to 100 at start, with signal transition markers

### Step 5 — Narrative
Write an analysis covering:
- **Signal summary**: how many signal changes occurred, average bull/bear period length
- **Time in market**: % of days holding the risky portfolio vs safe haven
- **Performance comparison**: tactical vs buy-and-hold CAGR, Sharpe, max drawdown
- **Value-add assessment**: did the MA overlay improve risk-adjusted returns? Was the drawdown reduction worth the performance drag in bull markets?
- **Regime analysis**: which periods drove the largest divergence between tactical and buy-and-hold

## Notes
- The portfolio blended price is constructed by normalising each asset's price to 1.0 at start_date and taking the weighted sum. This creates a tradeable composite price for MA calculation.
- Signal transitions incur implicit transaction costs only if specified (default: no transaction costs).
- A minimum of `long_ma` trading days of history is required before the first signal can be generated.
