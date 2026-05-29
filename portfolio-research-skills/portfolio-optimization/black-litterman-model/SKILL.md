# Skill: black-litterman-model

## Purpose
Combine market equilibrium returns (CAPM reverse-optimisation) with investor views — including
Morningstar analyst fair-value implied views — to produce a posterior expected return distribution
and optimal portfolio weights using the Black-Litterman model.

This skill's key differentiator is its native integration with Morningstar analyst research:
for any ticker with analyst coverage, the agent fetches the analyst fair value estimate and
derives an expected return view, injecting institutional-quality conviction into the BL framework.

## Trigger Phrases
- "black-litterman portfolio for [tickers]"
- "incorporate Morningstar views into my portfolio"
- "BL model with analyst fair values for [tickers]"
- "what does the Black-Litterman model say about my allocation?"
- "combine analyst views with market equilibrium for [tickers]"
- "posterior expected returns using analyst fair value"

## Workflow

### Step 1 — Gather Inputs
Collect from the user:
- **tickers** (list, required): e.g. `["AAPL", "MSFT", "JPM", "JNJ"]`
- **market_weights** (dict ticker→float, optional): market-cap weights. If not provided, use
  equal weights as a proxy.
- **views** (dict ticker→float, optional): user-supplied expected annual return views.
  Format: `{"AAPL": 0.15}` means "I expect AAPL to return 15% p.a."
- **view_confidence** (dict ticker→float 0-1, optional): confidence level per view.
  Default 0.5 for user views; Morningstar views are assigned confidence based on uncertainty rating.
- **tau** (float, default 0.05): scalar scaling the uncertainty of the prior
- **risk_free_rate** (float, default 0.045)
- **start_date** (required): start of historical data window for covariance estimation
- **end_date** (required): end of historical data window

### Step 2 — Morningstar View Integration (KEY DIFFERENTIATOR)
For each ticker in the list, attempt to fetch Morningstar analyst data:

2a. **ID lookup**: Use the configured equity data provider's ID resolution tool to retrieve the
    security's internal identifier for each ticker.

2b. **Fair value and price**: Fetch from the equity data provider:
    - Analyst fair value estimate per share
    - Current price (or most recent close)
    - Fair value uncertainty rating (Low/Medium/High/Very High/Extreme) — used to set view confidence
    (For field mappings by provider, see `_providers-internal/<provider>/black-litterman-model.md`)

2c. **Compute implied view**: If fair value (FV) and current price (P) are available:
    ```
    implied_return = FV / P - 1
    ```
    Use this as the view for the ticker, tagged as `source: "morningstar_fair_value"`.

2d. **Confidence mapping** from uncertainty rating:
    | Uncertainty | View confidence |
    |-------------|----------------|
    | Low | 0.80 |
    | Medium | 0.65 |
    | High | 0.50 |
    | Very High | 0.35 |
    | Extreme | 0.20 |
    | Not rated / no data | skip ticker (do not add a view) |

2e. **Merge views**: Combine Morningstar-derived views with any user-supplied views.
    User-supplied views take precedence over Morningstar views when both exist for the same ticker.

2f. **Track which tickers used Morningstar views** in `morningstar_views_used` output field.

### Step 3 — Run the Script
Execute `scripts/run_black_litterman.py` with the combined inputs:

```bash
python scripts/run_black_litterman.py \
  --tickers "AAPL,MSFT,JPM,JNJ" \
  --start_date "2020-01-01" \
  --end_date "2024-12-31" \
  --market_weights '{"AAPL": 0.30, "MSFT": 0.30, "JPM": 0.20, "JNJ": 0.20}' \
  --views '{"AAPL": 0.18, "MSFT": 0.14}' \
  --view_confidence '{"AAPL": 0.65, "MSFT": 0.80}' \
  --tau 0.05 \
  --risk_free_rate 0.045
```

The script prints a JSON object to stdout. Parse and store the result.

### Step 4 — Parse Output
From the JSON output, extract:
- `equilibrium_returns`: implied CAPM equilibrium returns per ticker
- `posterior_returns`: BL posterior expected returns per ticker
- `posterior_covariance`: posterior covariance matrix
- `bl_optimal_weights`: optimal weights under BL posterior returns
- `weight_changes_from_market`: how BL weights differ from market weights
- `morningstar_views_used`: list of tickers where Morningstar FV drove the view

### Step 5 — Build Chart
Create a grouped bar chart with three series per ticker:
- **Series 1** (blue): Implied equilibrium returns (CAPM π)
- **Series 2** (orange): BL posterior expected returns
- **Series 3** (green): View returns (where views exist, otherwise omit)
- Title: "Black-Litterman: Equilibrium vs Posterior Expected Returns"
- Annotate tickers that used Morningstar fair value views with a star (★)

Use the `mcp__visualize__show_widget` tool to render this as an interactive HTML chart.

### Step 6 — Generate Narrative
Write a 4–5 paragraph narrative:

1. **Model setup**: date range, market weights used, tau, risk-free rate.
2. **Morningstar views**: for each ticker with a Morningstar-derived view, state the fair value,
   current price, implied return, and confidence. Explain what the analyst rating implies about
   over/undervaluation.
3. **BL posterior vs equilibrium**: which tickers saw the largest upward/downward revision in
   expected return? What drove these revisions?
4. **Optimal weights**: how do BL weights differ from market weights? Which assets are
   overweighted by the model and why?
5. **Limitations**: note that fair values are point estimates; confidence parameters are heuristic;
   short estimation windows inflate estimation error; results should be treated as input to
   judgement, not mechanical output.

### Step 7 — Present Results
Present in order:
1. Views table: ticker, view source, view return, confidence
2. Returns comparison table: equilibrium return vs posterior return per ticker
3. Weights table: market weight vs BL optimal weight, with delta column
4. The bar chart
5. The narrative

## Error Handling
- If no views are available (Morningstar coverage gap + no user views), the BL model reduces
  to CAPM equilibrium. Inform the user and still run the model (posterior = prior in this case).
- If Morningstar API calls fail for a ticker, skip that ticker's view and log a warning.
- If the posterior covariance matrix is not positive-definite (numerical issues), apply a small
  regularisation: Σ_posterior += 1e-8 * I.
- If fewer than 2 tickers are provided, return an error.

## Black-Litterman Formula Reference

```
tau       : scalar uncertainty of prior (default 0.05)
Sigma     : n×n historical covariance matrix
pi        : n×1 implied equilibrium returns = lambda * Sigma * w_mkt
            where lambda = (mu_mkt - rf) / sigma_mkt^2
P         : k×n pick matrix (one row per view; for absolute views, single 1 in position)
Q         : k×1 views vector
Omega     : k×k diagonal uncertainty matrix = diag(confidence * tau * P * Sigma * P')
            where lower confidence → higher Omega → weaker view

Posterior mean:
  mu_BL = [(tau*Sigma)^-1 + P'*Omega^-1*P]^-1 * [(tau*Sigma)^-1 * pi + P'*Omega^-1*Q]

Posterior covariance:
  Sigma_BL = Sigma + [(tau*Sigma)^-1 + P'*Omega^-1*P]^-1
```

## Notes
- All views in this skill are absolute (not relative / spread views).
- Market weights should be market-cap weights; equal weights are a valid proxy.
- Annualisation uses 252 trading days.
