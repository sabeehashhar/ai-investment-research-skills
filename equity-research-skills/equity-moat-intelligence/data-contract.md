# Data Contract — Equity Moat Intelligence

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
| `economic_moat` | string | Analyst-assigned economic moat rating: Wide / Narrow / None |
| `economic_moat_date` | date | Date the analyst economic moat was last assessed |
| `moat_source_cost_advantage` | boolean | Indicates whether cost advantage is an active moat source for this company |
| `moat_source_efficient_scale` | boolean | Indicates whether efficient scale is an active moat source for this company |
| `moat_source_intangible_assets` | boolean | Indicates whether intangible assets (brands, patents, licences) are an active moat source |
| `moat_source_network_effect` | boolean | Indicates whether network effects are an active moat source for this company |
| `moat_source_switching_costs` | boolean | Indicates whether switching costs are an active moat source for this company |
| `quant_moat` | decimal | Quantitative model-derived moat score |
| `quant_moat_label` | string | Categorical label for quantitative moat: Wide / Narrow / None |
| `moat_trend_narrative` | qualitative | Analyst narrative on whether the moat is strengthening, stable, or eroding |
| `competitive_threats_narrative` | qualitative | Analyst description of competitive threats that could erode or challenge the moat |

---

## Output / Derived Concepts

| Concept Name | Type | Description |
|---|---|---|
| `active_moat_sources` | list | List of moat sources confirmed as active by the analyst |
| `moat_staleness_flag` | string | Flag raised when economic_moat_date is more than 6 months old |
| `quant_analyst_moat_alignment` | string | Cross-check result: Consistent / Minor Divergence / Major Divergence |
| `moat_trend` | string | Derived from moat_trend_narrative: Strengthening / Stable / Eroding |
| `moat_verdict` | qualitative | 1–2 sentence assessment of competitive position durability |
| `moat_narrative` | qualitative | 2–3 sentence narrative covering key sources, staleness flags, and competitive threats |
