# Data Contract — Equity Rating Assembler

All concepts are provider-agnostic. Field IDs and tool names are defined in the relevant `providers/` adapter file. Most concepts in this skill are verdicts produced by upstream pillar skills rather than directly fetched data fields.

## Inputs

Verdict carry-forwards from upstream pillar skills, plus structured anchor fields fetched once in a single batch call.

| Concept Name | Type | Description |
|---|---|---|
| `valuation_verdict` | string | Valuation pillar verdict: Undervalued / Fairly Valued / Overvalued; sourced from equity-valuation-intelligence |
| `valuation_pfv` | numeric | Price-to-fair-value ratio; the primary valuation timing signal |
| `moat_rating` | string | Analyst economic moat rating: Wide / Narrow / None |
| `moat_sources_list` | list of strings | Moat source labels identified by the analyst (e.g., cost advantage, network effect, switching costs, intangible assets, efficient scale) |
| `financial_quality_rating` | string | Financial quality pillar verdict: Excellent / Good / Adequate / Concerns; sourced from equity-financial-quality-intelligence |
| `roic_ttm` | numeric (%) | Return on invested capital, trailing twelve months; key quality anchor metric |
| `growth_outlook_rating` | string | Growth pillar verdict: Strong / Moderate / Slowing / Negative; sourced from equity-growth-intelligence |
| `eps_growth_3yr` | numeric (%) | 3-year historical EPS growth rate; primary growth anchor metric |
| `quant_valuation_label` | string | Quantitative valuation signal: Undervalued / Fairly Valued / Overvalued; sourced from equity-quant-signal-intelligence |
| `quant_health_label` | string | Quantitative financial health signal: Good / Adequate / Weak; sourced from equity-quant-signal-intelligence |
| `news_recency_flag` | string | Coverage recency classification: Current / Recent / Stale / Very Stale; sourced from equity-news-intelligence |
| `esg_risk_category` | string | ESG risk category: Negligible / Low / Medium / High / Severe; sourced from equity-esg-intelligence (optional pillar) |
| `star_rating` | integer (1–5) | Analyst overall star rating for the stock |

## Outputs

| Concept Name | Type | Description |
|---|---|---|
| `investment_recommendation` | string | Assembled investment recommendation: Strong Buy / Buy / Hold / Reduce / Sell |
| `recommendation_confidence` | string | Confidence level assigned to the recommendation: High / Medium / Low |
| `investment_thesis_summary` | string | 2–3 sentence narrative articulating the core investment thesis supporting the recommendation |
| `principal_risks_summary` | string | 2–3 bullet points identifying the principal risks that could invalidate the investment thesis |
| `last_coverage_date` | date | Date of the most recent analyst research update; used to enforce recency-based confidence caps |

## Notes
- All verdict inputs are carry-forwards from upstream pillar skills — not re-fetched by this assembler.
- Structured anchor fields (P/FV, moat, ROIC, star rating) are fetched once in a single batch call; see _providers-internal/<provider>/ for field IDs.
- `investment_recommendation` values: Strong Buy | Buy | Hold | Reduce | Sell
- `recommendation_confidence` values: High | Medium | Low (based on pillar agreement and data recency)
- Types: string = text, float = decimal number, date = YYYY-MM-DD, integer = whole number
