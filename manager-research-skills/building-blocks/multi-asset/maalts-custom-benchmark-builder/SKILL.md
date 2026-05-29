# MAALTS Custom Benchmark Builder

## Purpose

Constructs a custom blended benchmark for multi-asset and alternatives strategies where no single index is an adequate performance yardstick. Produces a weighted composite benchmark based on the fund's own historical asset class exposures, enabling more meaningful performance attribution and peer comparison.

---

## Step 1 — Fund Identification and Strategy Confirmation

Identify the fund by name or ticker and resolve it to a unique security ID. Confirm the fund is a multi-asset, allocation, alternatives, or target-date strategy. If the fund is a single-asset-class strategy (pure equity or pure fixed income), redirect to the appropriate focused skill — a custom blended benchmark is not necessary.

Retrieve the fund's stated benchmark from its prospectus or official disclosures. This becomes the comparison anchor throughout the analysis.

---

## Step 2 — Data Retrieval

**Asset class exposures:**
Retrieve historical asset class weights at 3-, 5-, and 10-year horizons (or to inception if shorter):
- Equity percentage
- Fixed income percentage
- Alternatives percentage (real assets, commodities, hedge-like strategies)
- Cash percentage

Calculate the average weight for each asset class at each horizon. These averages become the blend weights for the custom benchmark.

**ETF proxy selection:**
Assign a standard liquid ETF proxy for each asset class. Proxies must be widely recognized and have sufficient history to cover the analysis period:

| Asset Class | Standard Proxy | Rationale |
|---|---|---|
| US Equity | SPY equivalent | Broad US large-cap equity market |
| International Equity | EFA equivalent | Developed markets ex-US |
| US Investment Grade Bonds | AGG equivalent | Broad US bond market |
| High Yield Bonds | HYG equivalent | US high yield credit |
| Commodities / Real Assets | BCOM equivalent | Broad commodity index |
| Cash | 3-month T-Bill or money market | Capital preservation bucket |

If a provider has a direct blended benchmark construction tool, use it instead of manual proxy calculation. If proxies must be sourced externally, note the data source and any return methodology differences.

**Performance:**
- Retrieve trailing 1-, 3-, and 5-year returns for the fund
- Retrieve the same trailing returns for the fund's stated benchmark
- Compute the custom benchmark return for each period by applying the average asset class weights to the corresponding proxy returns

---

## Step 3 — Build Custom Benchmark

**Weight calculation:**
For each horizon (3yr, 5yr, 10yr), compute the average asset class weight from the historical exposure data. Weights must sum to 100%; if they do not, normalize proportionally and note the adjustment.

**Custom benchmark return:**
Blended return = sum of (asset class average weight × proxy return for the same period).

Compute for trailing 1-year, 3-year, and 5-year periods. Use the 3-year average weights for the 1- and 3-year benchmark, the 5-year average weights for the 5-year benchmark, and the 10-year average weights for any longer-horizon analysis.

**Three-way comparison:**
Compare fund performance to both the stated benchmark and the custom blended benchmark:
- Alpha vs. stated benchmark: does the fund beat its own declared index?
- Alpha vs. custom benchmark: does the fund beat a more representative benchmark given its actual exposures?
- Note if one benchmark is significantly more favorable than the other — this may indicate benchmark mismatch.

---

## Step 4 — Output

Deliver the following:

1. **Asset class exposure table**: Fund's average equity, fixed income, alternatives, and cash weights at 3-, 5-, and 10-year horizons
2. **ETF proxy selection rationale**: Table of proxies used for each asset class with brief justification
3. **Custom benchmark weights and construction method**: Explicit weights at each horizon, with normalization notes if applicable
4. **Three-way performance comparison table**: Fund return, stated benchmark return, and custom benchmark return for trailing 1-, 3-, and 5-year periods
5. **Benchmark fit commentary**: Is the stated benchmark a reasonable fit? Is the fund significantly overperforming or underperforming the custom benchmark relative to the stated benchmark?

---

## Step 5 — Guardrails

- The custom benchmark is an analytical tool for performance context, not a formal or regulatory benchmark replacement. Always display the stated benchmark alongside the custom benchmark — never substitute one for the other.
- ETF proxy returns include expense ratios. If comparing to a gross-of-fee index, note this difference — it introduces a small negative bias in proxy returns vs. the underlying index.
- If asset class exposure data is unavailable at 10 years, use the longest available horizon and note the data limitation.
- If the fund's allocations have changed dramatically over time (e.g., shifted from 60/40 to 80/20), note that a time-averaged custom benchmark may not represent any single period well. Consider computing separate custom benchmarks for early and late sub-periods.
- Do not imply the fund's custom benchmark performance is more "correct" than the stated benchmark — they serve different purposes.
