# Data Contract — Due Diligence Cost & Value

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `fund_ticker` | string | Exchange ticker or investment ID for the fund under analysis |
| `primary_benchmark` | string | The fund's stated benchmark index name or ID |

---

## Retrieved Concepts

| Concept Name | Type | Description |
|---|---|---|
| `expense_ratio_prospectus` | decimal | Net expense ratio as filed in the most recent prospectus (annualized, %) |
| `expense_ratio_annual_report` | decimal | Net expense ratio as reported in the most recent annual report (%) |
| `expense_ratio_timeseries` | list | Historical annual expense ratio values; used to detect fee trend |
| `average_spread` | decimal | Time-weighted average bid-ask spread as a percentage of mid-price |
| `daily_trading_volume` | decimal | Average daily trading volume in USD (secondary market, ETF shares) |
| `alpha_1yr` | decimal | Jensen's alpha vs. primary benchmark over the trailing 12 months (%) |
| `alpha_5yr` | decimal | Jensen's alpha vs. primary benchmark over the trailing 5 years, annualized (%) |
| `category_avg_expense_ratio` | decimal | Average net expense ratio for the fund's peer group category (%) |

---

## Output Concepts

| Concept Name | Type | Description |
|---|---|---|
| `tco_estimate` | decimal | Total cost of ownership estimate: expense_ratio_prospectus + (average_spread × 0.5) |
| `expense_ratio_vs_peers` | string | Relative cost classification: Below Average / In-Line / Above Average |
| `tracking_difference_signal` | string | Whether alpha gap is consistent with fee, wider than fee, or offset by lending |
| `cost_verdict` | string | Category verdict: Competitive / In-Line / Expensive |
| `cost_narrative` | qualitative | 2–3 sentence explanation of the verdict with specific flags |
