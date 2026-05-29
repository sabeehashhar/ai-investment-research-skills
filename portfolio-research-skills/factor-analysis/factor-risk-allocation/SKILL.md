# Skill: factor-risk-allocation

## Purpose
Decompose portfolio variance into systematic factor components and idiosyncratic (residual) risk using the Fama-French 5-factor model. Quantifies how much of portfolio risk is explained by each factor.

## Workflow

### Step 1 — Gather inputs
Collect from the user:
- `tickers`: list of equity tickers
- `weights`: list of portfolio weights summing to 1.0
- `start_date`: analysis start date (`YYYY-MM-DD`)
- `end_date`: analysis end date (`YYYY-MM-DD`). Defaults to today.

### Step 2 — Run the analysis script
Execute `scripts/run_factor_risk_allocation.py` with the collected inputs. The script:
1. Downloads price history via yfinance and computes monthly portfolio returns.
2. Downloads FF 5-factor daily data from the Kenneth French Data Library and resamples to monthly.
3. Runs OLS regression to estimate betas for Mkt-RF, SMB, HML, RMW, CMA.
4. Computes the factor covariance matrix from the historical factor return series.
5. Decomposes portfolio variance:
   - **Systematic variance** = `β' Σ_F β` where `Σ_F` is the factor covariance matrix and `β` is the factor loading vector.
   - **Idiosyncratic variance** = total portfolio variance − systematic variance.
   - **Per-factor contribution** = `β_i² · Var(F_i) + 2·Σ_{j≠i} β_i·β_j·Cov(F_i, F_j)` (Shapley-style marginal attribution).
6. Prints JSON to stdout.

### Step 3 — Parse the JSON output
Key output fields:
- `factor_variance_contributions`: dict mapping each factor → `{variance_contribution, pct_of_total}`
- `systematic_variance_pct`: % of total variance from all 5 factors combined
- `idiosyncratic_variance_pct`: % of variance not explained by factors
- `total_portfolio_variance`: annualised portfolio variance
- `r_squared_5factor`: R² from the 5-factor regression

### Step 4 — Visualise
Produce a donut or pie chart:
- Segments: Mkt-RF, SMB, HML, RMW, CMA, Residual
- Label each segment with factor name and % contribution
- Use distinct colours for systematic factors vs. the residual segment

### Step 5 — Narrative
Write a plain-language interpretation covering:
1. **Dominant risk driver**: Which factor(s) account for the largest share of portfolio variance?
2. **Systematic vs idiosyncratic**: Is portfolio risk mostly factor-driven or security-specific?
3. **Diversification implication**: High residual variance suggests idiosyncratic stock risk; high market-factor variance suggests market-beta dominates.
4. **Factor concentration**: If 2–3 factors explain > 80% of systematic variance, flag concentration.
5. **R²**: Contextualise how well the 5-factor model explains portfolio variance overall.

## Output Format
Return:
- A variance attribution table (factor, variance contribution, % of total)
- The donut/pie chart
- The narrative

## Error Handling
- If fewer than 24 monthly observations are available, warn the user.
- If a ticker cannot be downloaded, exclude it and redistribute weights.
- Surface any French library download errors clearly.
