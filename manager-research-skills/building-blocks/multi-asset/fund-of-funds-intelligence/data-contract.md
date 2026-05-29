# Data Contract — Fund of Funds Intelligence

## Overview

This contract defines every data concept required by the `fund-of-funds-intelligence` skill. Concept names are abstract and provider-agnostic. Provider-specific mappings are maintained in `providers/`.

---

## Data Concepts

### FoF-Level

| Concept | Type | Description |
|---|---|---|
| `fund_id` | string | Unique identifier for the fund-of-funds |
| `category_name` | string | FoF category used to define peers for cost comparison |
| `fof_expense_ratio` | float | FoF's own expense ratio (%) — the fee charged at the wrapper level |
| `category_median_expense_ratio` | float | Peer median expense ratio for the FoF's category |
| `total_cost_stack` | float | Calculated: fof_expense_ratio + weighted_avg_underlying_expense_ratio |
| `portfolio_quality_verdict` | enum | Excellent / Good / Mixed / Concerning (derived from Fund rating distribution) |

### Underlying Holdings

| Concept | Type | Description |
|---|---|---|
| `underlying_holdings_list` | list[{fund_name, fund_id, weight_pct}] | Current list of all underlying fund holdings with weights |
| `underlying_fund_weights` | list[{fund_id, weight_pct}] | Weights only, for aggregation calculations |
| `underlying_medalist_ratings` | list[{fund_id, medalist_rating}] | Fund rating for each underlying fund |
| `underlying_star_ratings` | list[{fund_id, star_rating}] | Star rating for each underlying fund |
| `underlying_fund_returns_3yr` | list[{fund_id, return_3yr}] | 3-year annualized return for each underlying fund |
| `underlying_expense_ratios` | list[{fund_id, expense_ratio}] | Expense ratio for each underlying fund |
| `weighted_avg_underlying_expense_ratio` | float | Calculated: sum(weight × expense_ratio) across underlying funds |

### Quality Distribution (Derived)

| Concept | Type | Description |
|---|---|---|
| `pct_assets_gold` | float | % of FoF assets in Gold-rated underlying funds |
| `pct_assets_silver` | float | % of FoF assets in Silver-rated underlying funds |
| `pct_assets_bronze` | float | % of FoF assets in Bronze-rated underlying funds |
| `pct_assets_neutral` | float | % of FoF assets in Neutral-rated underlying funds |
| `pct_assets_negative` | float | % of FoF assets in Negative-rated underlying funds |
| `negative_rating_flag` | boolean | True if any underlying fund holds a Negative Fund rating |
| `concentration_flag` | boolean | True if any single underlying fund exceeds 20% of portfolio |

### Portfolio Evolution

| Concept | Type | Description |
|---|---|---|
| `portfolio_snapshot_t1` | list[{fund_id, weight_pct, snapshot_date}] | Current holdings snapshot |
| `portfolio_snapshot_t2` | list[{fund_id, weight_pct, snapshot_date}] | Historical holdings snapshot (1–2 years prior) |
| `holdings_added` | list[{fund_id, fund_name, current_weight}] | Underlying funds present in t1 but not in t2 |
| `holdings_removed` | list[{fund_id, fund_name, last_weight}] | Underlying funds present in t2 but not in t1 |
| `holdings_reweighted` | list[{fund_id, t1_weight, t2_weight, change_pct}] | Funds with weight change > 5 percentage points |
