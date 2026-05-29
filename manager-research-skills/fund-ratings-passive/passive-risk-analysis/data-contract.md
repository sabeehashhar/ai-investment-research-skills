# Data Contract — Passive Risk Analysis

This document defines every data concept required by the Passive Risk Analysis skill. Concept names are provider-agnostic. Mapping to specific provider IDs is in `providers/`.

---

## Concepts

### Shared

| Concept | Type | Description | Used In Steps |
|---|---|---|---|
| `asset_class` | enum: Equity / Fixed Income / Multi-Asset | Determines which risk framework to apply | Step 1 |
| `risk_verdict` | enum: In-Line with Mandate / Mild Drift / Material Drift | Final verdict on portfolio risk consistency with stated mandate | Step 5 |

### Equity Risk Concepts

| Concept | Type | Description | Used In Steps |
|---|---|---|---|
| `sector_allocation` | map: sector → float (%) | Portfolio weight in each GICS or equivalent sector classification | Steps 2E, 3E |
| `sector_allocation_benchmark` | map: sector → float (%) | Benchmark weight in each sector, for over/underweight calculation | Step 3E |
| `country_allocation` | map: country → float (%) | Portfolio weight by country of risk or domicile | Steps 2E, 3E |
| `style_box` | string | 3×3 style box position encoding size and value/growth orientation | Steps 2E, 4E |
| `num_holdings` | integer | Total number of distinct holdings in the portfolio | Step 2E |
| `pct_assets_top10` | float (%) | Percentage of total fund assets held in the ten largest positions | Steps 2E, 3E |
| `turnover_ratio` | float (%) | Annualised portfolio turnover as a percentage of average net assets | Step 2E |
| `beta_3yr` | float | 3-year rolling market beta of the fund vs. its benchmark | Steps 2E, 3E |
| `std_dev_3yr` | float (%) | 3-year annualised standard deviation of the fund's returns | Steps 2E, 3E |
| `r_squared_3yr` | float | 3-year R-squared of the fund vs. its benchmark (0–100 scale) | Steps 3E, 4E |
| `portfolio_pb` | float | Weighted average price-to-book ratio of portfolio holdings | Steps 3E, 4E |
| `portfolio_pe` | float | Weighted average price-to-earnings ratio of portfolio holdings | Steps 3E, 4E |
| `portfolio_roic` | float (%) | Weighted average return on invested capital of portfolio holdings | Steps 3E, 4E |
| `portfolio_net_margin` | float (%) | Weighted average net profit margin of portfolio holdings | Step 3E |
| `avg_market_cap` | float (USD millions) | Weighted average market capitalisation of portfolio holdings | Steps 3E, 4E |
| `mandate_consistency_flag` | boolean | Whether actual portfolio exposures are consistent with the stated investment mandate | Step 4E |

### Fixed Income Risk Concepts

| Concept | Type | Description | Used In Steps |
|---|---|---|---|
| `duration` | float (years) | Weighted average portfolio duration | Steps 2F, 3F |
| `category_median_duration` | float (years) | Median duration of funds in the same peer category | Steps 2F, 3F |
| `credit_quality_distribution` | map: rating → float (%) | Percentage of portfolio at each credit rating tier (AAA through D and NR) | Steps 2F, 3F |
| `ig_pct` | float (%) | Percentage of portfolio in investment-grade securities (BBB- and above) | Steps 2F, 3F |
| `hy_pct` | float (%) | Percentage of portfolio in high-yield securities (BB+ and below) | Steps 2F, 3F |
| `yield` | float (%) | Portfolio yield (yield to maturity or yield to worst as applicable) | Steps 2F, 3F |
| `sector_allocation_fi` | map: sector → float (%) | Portfolio weight by fixed income sector (government, corporate, securitised, muni) | Step 2F |
| `currency_exposure` | map: currency → float (%) | Portfolio exposure by currency denomination (pre-hedge for hedged funds) | Steps 2F, 3F |
| `concentration_flag` | boolean | Whether any single issuer exceeds 5% of portfolio assets | Step 3F |
