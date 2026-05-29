# Data Contract — Target-Date Intelligence

## Overview

This contract defines every data concept required by the `target-date-intelligence` skill. Concept names are abstract and provider-agnostic. Provider-specific mappings are maintained in `providers/`.

---

## Data Concepts

### Series-Level

| Concept | Type | Description |
|---|---|---|
| `series_name` | string | Name of the target-date series (e.g., "Fidelity Freedom Funds") |
| `vintage_list` | list[string] | All fund IDs in the series from longest-horizon through Income |
| `glide_path_type` | enum | to_retirement / through_retirement (qualitative, from analyst research) |
| `glide_path_classification` | enum | Conservative / In-Line / Aggressive vs. peer median equity-at-retirement |

### Per-Vintage (repeated for each vintage fund ID)

| Concept | Type | Description |
|---|---|---|
| `vintage_fund_id` | string | Unique identifier for the individual vintage |
| `vintage_year` | int | Target retirement year (e.g., 2030, 2045, or 0 for Income) |
| `category_name` | string | Vintage-specific category (e.g., "Target-Date 2030") |
| `equity_pct_current` | float | Current equity allocation % |
| `fixed_income_pct_current` | float | Current fixed income allocation % |
| `cash_pct_current` | float | Current cash allocation % |
| `equity_pct_historical` | list[{date, pct}] | Historical equity allocation for glide path reconstruction |
| `years_to_retirement` | int | Approximate years from current date to target retirement year |
| `underlying_holdings` | list[{fund_name, fund_id, weight_pct}] | Underlying fund holdings for this vintage |
| `medalist_ratings_underlying` | list[{fund_id, medalist_rating}] | Fund rating for each underlying fund |
| `star_ratings_underlying` | list[{fund_id, star_rating}] | Star rating for each underlying fund |
| `trailing_return_1yr` | float | Vintage trailing 1-year total return (%) |
| `trailing_return_3yr` | float | Vintage trailing 3-year annualized total return (%) |
| `trailing_return_5yr` | float | Vintage trailing 5-year annualized total return (%) |
| `category_peer_return_1yr` | float | Category peer median 1-year return |
| `category_peer_return_3yr` | float | Category peer median 3-year return |
| `category_peer_return_5yr` | float | Category peer median 5-year return |
| `stress_period_2022_return` | float | Vintage calendar-year 2022 return |
| `stress_period_2022_category_return` | float | Category peer median 2022 return |
| `stress_period_2020_return` | float | Vintage calendar-year 2020 return |

### Glide Path Reference Points (Derived)

| Concept | Type | Description |
|---|---|---|
| `equity_at_30yr_to_retirement` | float | Equity % for the vintage approximately 30 years from retirement |
| `equity_at_20yr_to_retirement` | float | Equity % for the vintage approximately 20 years from retirement |
| `equity_at_10yr_to_retirement` | float | Equity % for the vintage approximately 10 years from retirement |
| `equity_at_retirement` | float | Equity % for the vintage at the retirement date |
| `equity_at_income` | float | Equity % for the Income/post-retirement vintage |
| `peer_median_equity_at_retirement` | float | Category peer median equity-at-retirement (from screener) |
