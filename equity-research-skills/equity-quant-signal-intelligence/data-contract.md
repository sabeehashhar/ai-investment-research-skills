# Data Contract — Equity Quant Signal Intelligence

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
| `quant_fair_value` | decimal | Quantitative model-derived fair value estimate per share, in local currency |
| `quant_fair_value_date` | date | Date the quantitative fair value estimate was last computed |
| `quant_fair_value_uncertainty` | decimal | Numeric uncertainty score for the quantitative fair value estimate |
| `quant_fair_value_uncertainty_label` | string | Categorical uncertainty label for the quant fair value: Low / Medium / High / Very High / Extreme |
| `quant_moat` | decimal | Quantitative model-derived moat score (numeric) |
| `quant_moat_label` | string | Categorical label for the quantitative moat: Wide / Narrow / None |
| `quant_valuation_score` | decimal | Quantitative valuation score, incorporating multiple model factors (numeric) |
| `quant_valuation_label` | string | Categorical valuation label derived from the quant valuation score: Significantly Undervalued / Undervalued / Fairly Valued / Overvalued / Significantly Overvalued |
| `quant_financial_health_score` | decimal | Quantitative model-derived financial health score (numeric) |
| `quant_financial_health_label` | string | Categorical label for the quantitative financial health assessment (e.g., Strong / Moderate / Weak) |
| `solvency_score` | decimal | Quantitative balance sheet solvency score; higher values indicate greater financial distress risk |
| `star_rating_daily` | integer | Daily-updated quantitative star rating on a 1–5 scale; reflects recent price movements against quant fair value |
| `star_rating_overall` | integer | Overall star rating on a 1–5 scale; may incorporate analyst fair value for covered stocks or be quant-only for uncovered stocks |
| `price_to_quant_fair_value` | decimal | Ratio of current market price to quantitative fair value estimate (current_price / quant_fair_value) |

---

## Output / Derived Concepts

| Concept Name | Type | Description |
|---|---|---|
| `coverage_status` | string | Whether analyst coverage exists for this stock: Analyst-covered / Not analyst-covered |
| `quant_valuation_classification` | string | Derived from price_to_quant_fair_value: Significantly Undervalued / Undervalued / Fairly Valued / Overvalued / Significantly Overvalued |
| `analyst_quant_fv_alignment` | string | Cross-check of quant fair value vs. analyst fair value: Aligned (within 15%) / Diverges — only applicable if analyst-covered |
| `analyst_quant_moat_alignment` | string | Cross-check of quant moat label vs. analyst moat: Consistent / Diverges — only applicable if analyst-covered |
| `star_rating_divergence_flag` | string | Flag raised if star_rating_daily differs from star_rating_overall; describes the nature of the difference |
| `deep_value_trap_flag` | string | Flag raised when price_to_quant_fair_value < 0.60, noting ambiguity between genuine undervaluation and structural deterioration |
| `solvency_distress_flag` | string | Flag raised when solvency_score indicates elevated financial distress risk |
| `signal_summary` | qualitative | Structured summary of the three primary quant signals (valuation, moat, health) with key flags |
