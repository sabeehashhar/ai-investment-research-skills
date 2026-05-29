# asset-liability-model

## Purpose
Model the relationship between a portfolio of assets and a fixed liability schedule (e.g. pension obligations, future spending commitments). Computes funding ratio, duration mismatch, and the probability of a funding shortfall via Monte Carlo simulation.

## Trigger Phrases
- "Asset-liability model / ALM analysis"
- "Funding ratio for my [pension / endowment / liability schedule]"
- "Duration mismatch between assets and liabilities"
- "Will my portfolio cover my future liabilities?"
- "Probability of funding shortfall"
- "Surplus/deficit analysis over time"
- "Model my pension liabilities against my portfolio"
- "Interest rate sensitivity of liabilities"

## Workflow

### Step 1 — Gather Inputs
Collect from the user:
- `tickers` (list) — asset portfolio tickers
- `weights` (list) — portfolio weights summing to 1.0
- `current_asset_value` (float) — current total asset value in dollars
- `liability_schedule` (list of dicts) — each entry: `{"year": int, "amount": float}` — nominal liability cash flows
- `discount_rate` (float) — rate used to compute PV of liabilities (e.g. 0.04 = 4%)
- `start_date` / `end_date` (strings, optional) — historical window for asset return estimation
- `num_simulations` (int, optional, default 1000)

### Step 2 — Run Script
Execute `scripts/run_asset_liability_model.py` with inputs as JSON.

The script:
- Fetches historical prices via yfinance to estimate expected return, volatility, and correlations for assets
- Computes PV of liabilities using the discount rate
- Computes modified duration for both the asset portfolio (approximated as weighted-average duration of each holding's return stream) and the liability schedule
- Runs correlated GBM Monte Carlo on assets (using Cholesky decomposition)
- Tracks the funding ratio (asset value / PV remaining liabilities) at each year across all simulations
- Liability cash flows are paid out each year; remaining PV is recomputed

### Step 3 — Parse Script Output
Extract from the JSON output:
- `funding_ratio` — current (point-in-time) funding ratio
- `pv_liabilities` — present value of all future liabilities
- `asset_duration` — modified duration of asset portfolio (years)
- `liability_duration` — modified duration of liability schedule (years)
- `duration_gap` — asset_duration − liability_duration
- `probability_of_shortfall` — fraction of simulations where assets fall below remaining liabilities at any point
- `surplus_percentiles` — terminal surplus/deficit at 5th/25th/50th/75th/95th percentile
- `funding_ratio_series` — funding ratio percentile paths by year

### Step 4 — Generate Chart
Render a side-by-side chart:
1. **Left panel — Asset paths vs Liability schedule**: stacked area showing 5th/50th/95th percentile asset value paths with liability PV schedule as a dashed line
2. **Right panel — Funding ratio over time**: percentile bands (5th/25th/50th/75th/95th) of funding ratio, with a horizontal line at 1.0 (fully funded threshold)

### Step 5 — Narrative
Write an analysis covering:
- **Funding adequacy**: current funding ratio and what it means (>1 = overfunded, <1 = underfunded)
- **Duration mismatch**: size and direction of duration gap, and its implications (e.g. positive gap = assets more interest-rate sensitive than liabilities)
- **Probability of shortfall**: in stress scenarios (5th percentile), does the portfolio remain solvent?
- **Hedging recommendations**: if duration gap is large, suggest liability-driven investment (LDI) strategies — e.g. adding long-duration bonds or interest rate swaps to close the gap
- **Key risk scenario**: describe the 5th percentile outcome at the longest liability year

## Notes
- Liabilities are treated as fixed nominal cash flows (no interest-rate stochasticity in the base model).
- Duration of the asset portfolio is approximated from historical return data; for precision use modified duration of underlying bond holdings if available.
- All results are in nominal dollars at the discount_rate specified.
