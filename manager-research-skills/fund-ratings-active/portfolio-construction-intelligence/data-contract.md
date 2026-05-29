# Data Contract — Portfolio Construction Intelligence

This document defines every data concept required by the Portfolio Construction Intelligence skill. Concept names are provider-agnostic. Mapping to specific provider IDs is in `providers/`.

---

## Concepts

| Concept | Type | Description |
|---|---|---|
| `sector_allocation` | list of {sector, weight%} | Current portfolio sector weights |
| `sector_allocation_benchmark` | list of {sector, weight%} | Benchmark sector weights for active weight calculation |
| `sector_allocation_history` | timeseries of sector weights | Historical sector weights for trend analysis |
| `country_allocation` | list of {country, weight%} | Current portfolio country/region weights |
| `country_allocation_history` | timeseries | Historical country allocation trend |
| `style_box_current` | enum | Current style box position (e.g., Large Value, Small Growth) |
| `style_box_history` | timeseries | Historical style box positions showing style trail |
| `active_share` | float (0–100) | Active share vs. primary benchmark, current |
| `active_share_history` | timeseries | Active share trend over available periods |
| `pct_assets_top10` | float (%) | Percentage of portfolio assets in top 10 holdings |
| `num_holdings` | integer | Total number of positions in the portfolio |
| `num_holdings_benchmark` | integer | Number of constituents in the benchmark |
| `portfolio_pe` | float | Portfolio weighted average price-to-earnings ratio |
| `portfolio_pb` | float | Portfolio weighted average price-to-book ratio |
| `portfolio_roic` | float (%) | Portfolio weighted average return on invested capital (TTM) |
| `portfolio_net_margin` | float (%) | Portfolio weighted average net profit margin (TTM) |
| `turnover_ratio` | float (%) | Annual portfolio turnover ratio |
| `category_avg_turnover` | float (%) | Category average annual turnover ratio |
| `factor_exposures` | text (qualitative) | Factor tilts and process-level construction notes from analyst research |
| `expense_ratio` | float (%) | Fund net expense ratio |
| `category_avg_expense_ratio` | float (%) | Category average net expense ratio |
| `portfolio_construction_verdict` | enum: High-Conviction / Moderate / Closet-Index | Final construction verdict |
