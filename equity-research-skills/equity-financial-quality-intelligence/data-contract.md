# Data Contract — Equity Financial Quality Intelligence

**Version:** v1.0
**Last updated:** 2026-05-28

---

## Input Concepts

| Concept Name | Type | Description |
|---|---|---|
| `stock_ticker` | string | Exchange ticker or security ID for the stock under analysis |

---

## Retrieved Concepts

| Concept Name | Type | Description |
|---|---|---|
| `gross_margin_fy1` | decimal | Gross profit margin for the forward year estimate, as a percentage of revenue |
| `operating_margin_fy1` | decimal | Operating income margin for the forward year estimate, as a percentage of revenue |
| `net_margin_ttm` | decimal | Net income margin for the trailing twelve months, as a percentage of revenue |
| `net_margin_fy1` | decimal | Net income margin for the forward year estimate, as a percentage of revenue |
| `roe_fy1` | decimal | Return on equity for the forward year estimate (net income / average shareholders' equity, %) |
| `roic_ttm` | decimal | Return on invested capital for the trailing twelve months (%) |
| `roa_fy1` | decimal | Return on assets for the forward year estimate (net income / average total assets, %) |
| `fcf_ttm` | decimal | Free cash flow for the trailing twelve months, in reporting currency (absolute) |
| `fcf_to_sales_ttm` | decimal | Free cash flow as a percentage of total sales/revenue, trailing twelve months (%) |
| `fcf_to_net_income_pct` | decimal | Free cash flow as a percentage of net income, trailing twelve months (%) |
| `fcf_per_share_ttm` | decimal | Free cash flow per share, trailing twelve months, in local currency |
| `debt_to_equity_fy1` | decimal | Total debt divided by total shareholders' equity, forward year estimate |
| `cash_to_total_assets_pct` | decimal | Cash and short-term equivalents as a percentage of total assets (%) |
| `quant_financial_health_score` | decimal | Quantitative model-derived financial health score (numeric) |
| `quant_financial_health_label` | string | Categorical label for quantitative financial health (e.g., Strong / Moderate / Weak) |
| `solvency_score` | decimal | Quantitative balance sheet solvency score; a stress indicator for financial distress risk |
| `book_value_per_share_ttm` | decimal | Book value per share (total equity / shares outstanding), trailing twelve months |

---

## Output / Derived Concepts

| Concept Name | Type | Description |
|---|---|---|
| `margin_trend_signal` | string | Margin trajectory: Expanding / Stable / Compressing, based on net_margin_ttm vs. net_margin_fy1 |
| `roic_value_creation_signal` | string | ROIC vs. estimated WACC: Creating Value / Maintaining Value / Destroying Value |
| `roe_quality_signal` | string | ROE quality: Leverage-driven / Operationally driven, based on ROE vs. ROIC relationship |
| `fcf_conversion_quality` | string | FCF conversion quality classification: High (>80%) / Adequate (50–80%) / Low (<50%) / Warning (negative) |
| `leverage_classification` | string | Balance sheet leverage classification: Conservative / Moderate / Elevated |
| `quant_health_alignment` | string | Whether quant health cross-check is consistent with analytical conclusion: Consistent / Diverges |
| `financial_quality_rating` | string | Overall financial quality verdict: Excellent / Good / Adequate / Concerns Identified |
| `financial_quality_narrative` | qualitative | 2–3 sentence explanation of the overall rating with specific flags |
