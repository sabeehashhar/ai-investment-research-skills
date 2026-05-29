# Skill: efficient-frontier-builder

## Purpose
Build and visualise the efficient frontier for a portfolio of assets, identifying the minimum-variance portfolio, maximum-Sharpe portfolio, and the full spectrum of risk/return trade-offs.

## Trigger Phrases
- "build/show/plot the efficient frontier for [tickers]"
- "what is the optimal portfolio for [tickers]?"
- "risk/return trade-off for my portfolio"
- "simulate portfolios for [tickers]"
- "where does my portfolio sit on the efficient frontier?"
- "find the max Sharpe / min variance portfolio"

## Workflow

### Step 1 — Gather Inputs
Collect from the user:
- **tickers** (list, required): e.g. `["AAPL", "MSFT", "GOOGL", "AMZN"]`
- **start_date** (required): e.g. `"2020-01-01"`
- **end_date** (required): e.g. `"2024-12-31"`
- **num_portfolios** (int, default 5000): number of Monte Carlo simulations
- **min_weight** (float, default 0.0): minimum allocation per asset (0 = no short, negative = allow shorts)
- **max_weight** (float, default 1.0): maximum allocation per asset
- **allow_short** (bool, default false): if true, set min_weight to -1.0 unless overridden
- **risk_free_rate** (float, default 0.045): annualised risk-free rate for Sharpe calculation

### Step 2 — Run the Script
Execute `scripts/run_efficient_frontier.py` with the collected inputs:

```bash
python scripts/run_efficient_frontier.py \
  --tickers "AAPL,MSFT,GOOGL,AMZN" \
  --start_date "2020-01-01" \
  --end_date "2024-12-31" \
  --num_portfolios 5000 \
  --min_weight 0.0 \
  --max_weight 1.0 \
  --risk_free_rate 0.045
```

The script prints a JSON object to stdout. Parse and store the result.

### Step 3 — Parse Output
From the JSON output, extract:
- `simulated_portfolios`: full list of Monte Carlo portfolios
- `efficient_frontier_portfolios`: subset of portfolios on the frontier
- `min_variance_portfolio`: portfolio with lowest volatility
- `max_sharpe_portfolio`: portfolio with highest Sharpe ratio
- `equal_weight_portfolio`: benchmark equal-weight allocation
- `asset_names`: list of tickers used
- `annual_returns`: per-asset annualised return
- `annual_volatilities`: per-asset annualised volatility

### Step 4 — Build Chart
Create a scatter plot visualisation:
- **X-axis**: Volatility (annualised standard deviation, %)
- **Y-axis**: Expected Return (annualised, %)
- **Points**: All `simulated_portfolios`, coloured by Sharpe ratio (colour scale from blue/low to red/high)
- **Efficient frontier curve**: connect `efficient_frontier_portfolios` as a highlighted line
- **Min-variance point**: star marker in green, labelled "Min Variance"
- **Max-Sharpe point**: star marker in gold, labelled "Max Sharpe"
- **Equal-weight point**: diamond marker in white/outline, labelled "Equal Weight"
- **Individual assets**: small markers for each single-asset portfolio
- Colour bar legend for Sharpe ratio
- Title: "Efficient Frontier — [tickers joined]"

Use the `mcp__visualize__show_widget` tool to render this as an interactive HTML chart.

### Step 5 — Generate Narrative
Write a concise 3–5 paragraph narrative covering:

1. **Data summary**: date range used, number of assets, annualised return and volatility per asset.
2. **Min-variance portfolio**: weights, expected return, volatility, Sharpe. What does this portfolio prioritise?
3. **Max-Sharpe portfolio**: weights, expected return, volatility, Sharpe. How does it differ from min-variance?
4. **Equal-weight comparison**: how does naive diversification compare on the frontier?
5. **Recommended frontier region**: advise the user on which region of the frontier suits different risk profiles (conservative, moderate, aggressive). Note any concentration risk in the max-Sharpe portfolio.

### Step 6 — Present Results
Present in order:
1. Key metrics table: min-variance and max-Sharpe portfolio stats side by side
2. Weights breakdown table for both key portfolios and equal weight
3. The efficient frontier chart
4. The narrative

## Error Handling
- If fewer than 2 tickers are provided, return an error asking for at least 2 assets.
- If price data cannot be downloaded for a ticker, warn the user and exclude it (proceed if at least 2 remain).
- If optimisation fails to converge, report the scipy status and fall back to Monte Carlo best portfolio.
- If date range yields fewer than 30 trading days, warn that results may be unreliable.

## Notes
- All weights sum to 1.0 (fully invested, no leverage by default).
- Annualisation assumes 252 trading days per year.
- The efficient frontier is approximated by filtering Monte Carlo portfolios with the highest return for each volatility bucket. The exact frontier is confirmed using scipy.optimize for min-variance and max-Sharpe points.
