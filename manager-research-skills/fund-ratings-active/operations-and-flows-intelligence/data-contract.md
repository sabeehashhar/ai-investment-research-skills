# Data Contract — Operations and Flows Intelligence

This document defines every data concept required by the Operations and Flows Intelligence skill. Concept names are provider-agnostic. Mapping to specific provider IDs is in `providers/`.

---

## Concepts

| Concept | Type | Description |
|---|---|---|
| `net_flows_1mo` | float (USD millions) | Net fund flows over the trailing 1 month |
| `net_flows_3mo` | float (USD millions) | Net fund flows over the trailing 3 months |
| `net_flows_1yr` | float (USD millions) | Net fund flows over the trailing 12 months |
| `net_flows_3yr` | float (USD millions) | Net fund flows over the trailing 3 years |
| `net_flows_5yr` | float (USD millions) | Net fund flows over the trailing 5 years |
| `net_assets_monthly` | timeseries of {date, aum_usd_millions} | Monthly AUM snapshots for trailing 36+ months |
| `category_flows_for_comparison` | list of {period, category_net_flow} | Category-level aggregate net flows for matching periods |
| `expense_ratio` | float (%) | Fund net expense ratio |
| `category_avg_expense_ratio` | float (%) | Category average net expense ratio |
| `average_spread` | float (%) | Average bid-ask spread as % of NAV (ETF only; omit for open-end funds) |
| `liquidity_bucket_analysis` | text (qualitative) | Analyst research commentary on holdings where fund ownership exceeds 5% of float |
| `capital_gains_exposure` | float (%) or text | Unrealized/realized capital gains as % of NAV; source varies by provider |
| `redemption_risk_flags` | text (qualitative) | Analyst research notes on capacity constraints or redemption risk signals |
| `operations_verdict` | enum: Healthy / Watch / At Risk | Final operational health verdict |
