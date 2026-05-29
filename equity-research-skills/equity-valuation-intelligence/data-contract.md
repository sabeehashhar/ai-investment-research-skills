# Data Contract — Equity Valuation Intelligence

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
| `fair_value` | decimal | Analyst fair value estimate per share, in local currency |
| `analyst_fair_value_per_share` | decimal | Analyst-set fair value per share; primary anchor for valuation assessment (same source as fair_value) |
| `fair_value_date` | date | Date the analyst fair value estimate was last updated |
| `current_price` | decimal | Latest market price per share, in local currency |
| `price_to_fair_value` | decimal | Ratio of current price to analyst fair value estimate |
| `fair_value_uncertainty` | string | Categorical uncertainty rating for the fair value estimate: Low / Medium / High / Very High / Extreme |
| `fair_value_status` | string | Analyst-assigned valuation status label (e.g., Undervalued, Fairly Valued, Overvalued) |
| `consider_buying_price` | decimal | Price at or below which the analyst considers the stock a buy, in local currency |
| `consider_selling_price` | decimal | Price at or above which the analyst considers the stock a sell, in local currency |
| `star_rating` | integer | Overall analyst star rating on a 1–5 scale reflecting valuation vs. fair value |
| `pe_current` | decimal | Current trailing twelve-month price-to-earnings ratio |
| `pe_5yr_avg` | decimal | Five-year historical average price-to-earnings ratio |
| `pe_forward` | decimal | Forward price-to-earnings ratio based on next-twelve-months consensus earnings estimate |
| `pb_current` | decimal | Current price-to-book ratio |
| `pb_5yr_avg` | decimal | Five-year historical average price-to-book ratio |
| `pfcf_current` | decimal | Current price-to-free-cash-flow ratio |
| `pfcf_5yr_avg` | decimal | Five-year historical average price-to-free-cash-flow ratio |

---

## Output / Derived Concepts

| Concept Name | Type | Description |
|---|---|---|
| `margin_of_safety` | decimal | Computed as (fair_value − current_price) / fair_value × 100; positive = trading below fair value |
| `valuation_classification` | string | Derived classification: Significantly Undervalued / Moderately Undervalued / Fairly Valued / Moderately Overvalued / Significantly Overvalued |
| `uncertainty_discount_flag` | string | Flag raised when price_to_fair_value < 0.75 AND uncertainty is High/Very High/Extreme — discount may be justified by uncertainty rather than opportunity |
| `pe_multiple_signal` | string | Whether current P/E is stretched, in line, or compressed relative to 5yr average |
| `pb_multiple_signal` | string | Whether current P/B is stretched, in line, or compressed relative to 5yr average |
| `pfcf_multiple_signal` | string | Whether current P/FCF is stretched, in line, or compressed relative to 5yr average |
| `valuation_verdict` | string | Overall verdict: Undervalued / Fairly Valued / Overvalued |
| `valuation_narrative` | qualitative | 2–3 sentence explanation of the verdict with specific flags for the analyst |
