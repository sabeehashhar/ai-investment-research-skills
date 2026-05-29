# volatility-targeting-model

## Purpose
Backtest a volatility-targeting (vol-scaling) tactical overlay that dynamically adjusts portfolio exposure based on realised volatility, keeping risk approximately constant through time. When realised volatility exceeds target, the model de-levers into a safe haven; when below target (and max_leverage > 1), it can add leverage.

## Trigger Phrases
- "Volatility targeting strategy"
- "Vol-scaling / volatility scaling backtest"
- "Constant volatility portfolio"
- "Risk-parity volatility overlay"
- "Target 10% volatility portfolio"
- "De-lever when volatility spikes"
- "Volatility-adjusted position sizing"
- "How does vol targeting affect drawdowns?"

## Workflow

### Step 1 — Gather Inputs
Collect from the user:
- `tickers` (list) — base portfolio holdings
- `weights` (list) — base portfolio weights summing to 1.0
- `target_volatility` (float, default 0.10) — target annualised volatility (e.g. 0.10 = 10%)
- `lookback_vol_window` (int, default 21) — trading days for realised vol estimation
- `max_leverage` (float, default 1.0) — maximum portfolio weight (>1.0 allows leverage)
- `rebalance_frequency` (str, default "daily") — "daily", "weekly", or "monthly"
- `safe_haven_ticker` (str, default "SHY")
- `start_date` / `end_date` (strings)
- `valuation_star_rating` (float, optional) — weighted-average star rating (1–5) to apply valuation-aware vol scalar

### Step 2 — Morningstar Valuation-Aware Scalar (Optional)
If `valuation_star_rating` is provided, apply the following adjustment to `target_volatility`:
- **Star rating < 2** (overvalued market): reduce effective target_volatility by 20%
  - effective_target_vol = target_volatility * 0.80
- **Star rating > 4** (undervalued market): allow up to 10% higher effective target_volatility
  - effective_target_vol = target_volatility * 1.10 (still capped at max_leverage constraint)
- **Star rating 2–4** (fairly valued): no adjustment

This allows the strategy to be more conservative when equity valuations are stretched and more aggressive when valuations are attractive.

For field mappings required to retrieve Morningstar star ratings programmatically, see `_providers-internal/morningstar/` (gitignored).

### Step 3 — Run Script
Execute `scripts/run_volatility_targeting.py` with inputs as JSON.

The script:
- Fetches price data via yfinance
- At each rebalance point: computes realised vol = std(last lookback_window daily returns) * sqrt(252)
- Computes position scale = min(effective_target_vol / realised_vol, max_leverage)
- Portfolio allocation: scale * portfolio + (1 − scale) * safe_haven
- Computes daily returns for: (a) vol-targeted strategy, (b) constant-weight portfolio
- Tracks leverage history and realised vol series

### Step 4 — Parse Script Output
Extract from the JSON output:
- `leverage_history` — dict date→float (portfolio weight 0 to max_leverage)
- `realised_vol_series` — dict date→annualised realised vol
- `targeted_return_series` — dict date→cumulative value
- `constant_weight_return_series` — dict date→cumulative value
- `avg_leverage` — average position scale over the backtest
- `pct_time_at_max_leverage` — % of days where scale = max_leverage
- `targeted_cagr`, `targeted_max_drawdown`
- `constant_weight_cagr`, `constant_weight_max_drawdown`

### Step 5 — Generate Chart
Render a dual-axis chart:
1. **Top panel — Portfolio weight over time**: line chart of daily leverage/position scale (0 to max_leverage), with target_volatility as a reference annotation and horizontal max_leverage cap line. Shaded regions where realised vol exceeded target.
2. **Bottom panel — Cumulative return comparison**: vol-targeted strategy vs constant-weight, indexed to 100, with drawdown shading for each

### Step 6 — Narrative
Write an analysis covering:
- **De-leveraging summary**: how often the model de-levered (realised vol > target), average position during stress periods
- **Drawdown improvement**: did vol targeting reduce max drawdown vs constant-weight? By how much?
- **Return drag**: performance cost of vol targeting in trending/low-vol bull markets
- **Risk-adjusted comparison**: Sharpe and Calmar ratio comparison
- **Valuation scalar impact** (if applied): how the valuation overlay changed effective target vol and strategy behaviour
- **Regime analysis**: identify the volatility spike events that triggered the largest de-leveraging

## Notes
- Realised volatility is estimated using exponentially weighted moving average (EWMA) or simple rolling std — the default is simple rolling std.
- When `rebalance_frequency` is "daily", position scales are updated every trading day.
- The constant-weight benchmark always holds tickers at their specified weights with no tactical overlay.
