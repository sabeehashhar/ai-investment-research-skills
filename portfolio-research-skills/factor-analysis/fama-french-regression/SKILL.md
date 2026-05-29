# Skill: fama-french-regression

## Purpose
Run a Fama-French factor regression on a portfolio (or single ticker) to decompose returns into systematic factor exposures and alpha.

## Supported Models
- `3factor`: Market (Mkt-RF), Size (SMB), Value (HML)
- `5factor`: Above + Profitability (RMW), Investment (CMA)
- `6factor`: Above + Momentum (Mom)

## Workflow

### Step 1 — Gather inputs
Collect from the user:
- `tickers`: list of equity tickers (e.g. `["AAPL", "MSFT"]`)
- `weights`: list of portfolio weights that sum to 1.0 (e.g. `[0.6, 0.4]`). If a single ticker is provided, weights default to `[1.0]`.
- `start_date`: analysis start date (`YYYY-MM-DD`)
- `end_date`: analysis end date (`YYYY-MM-DD`). Defaults to today.
- `model`: one of `3factor`, `5factor`, `6factor`. Default `3factor`.
- `frequency`: `daily` or `monthly`. Default `monthly`.

### Step 2 — Run the analysis script
Execute `scripts/run_fama_french_regression.py` with the collected inputs. The script:
1. Downloads price history via yfinance.
2. Computes weighted portfolio returns at the requested frequency.
3. Downloads the appropriate Fama-French factor file from the Kenneth French Data Library.
4. Aligns dates and runs OLS regression (statsmodels) with Newey-West HAC standard errors.
5. Computes rolling 12-month betas using a rolling OLS window.
6. Prints a JSON result to stdout.

### Step 3 — Parse the JSON output
Read the JSON from stdout. Key fields:
- `alpha_annualised`: annualised Jensen's alpha (decimal, e.g. 0.032 = 3.2%)
- `alpha_tstat`, `alpha_pvalue`
- `factor_loadings`: dict mapping factor name → `{beta, tstat, pvalue}`
- `r_squared`, `adj_r_squared`
- `information_ratio`
- `rolling_betas`: dict mapping date string → `{factor → beta}`
- `residual_volatility`

### Step 4 — Visualise
Produce a rolling 12-month beta line chart:
- X-axis: date
- Y-axis: rolling beta value
- Separate lines for Mkt-RF, SMB, HML (and RMW, CMA, Mom if relevant model)
- Shade the zero-beta line for reference

### Step 5 — Narrative
Write a plain-language interpretation covering:
1. **Alpha**: Is the portfolio generating statistically significant excess return? Cite alpha and p-value.
2. **Market sensitivity**: Is the portfolio defensive (beta < 1) or aggressive (beta > 1)?
3. **Size tilt**: Positive SMB → small-cap tilt; negative → large-cap tilt.
4. **Value/Growth tilt**: Positive HML → value tilt; negative → growth tilt.
5. **Profitability** (5F/6F): Positive RMW → high-profitability tilt.
6. **Investment** (5F/6F): Negative CMA → aggressive investment tilt.
7. **Momentum** (6F): Positive Mom → momentum tilt.
8. **Fit**: R² / adjusted R² — how well do the factors explain returns?

## Output Format
Return a structured response containing:
- A summary table of factor loadings (beta, t-stat, p-value)
- The rolling beta chart
- The narrative

## Error Handling
- If yfinance returns no data for a ticker, report the issue and exclude that ticker.
- If the French library URL is unreachable, surface a clear error.
- If the date range produces fewer than 24 monthly observations, warn the user that results may be unreliable.
