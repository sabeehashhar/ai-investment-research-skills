# Data Contract — Fund Rating Assembler

## Required Data Concepts

| Concept | Description | Required |
|---|---|---|
| `investment_team_pillar_verdict` | Standardized verdict from investment-team-intelligence: Strong / Adequate / Weak | Yes |
| `process_pillar_verdict` | Standardized verdict from portfolio-construction-intelligence: High-Conviction / Moderate / Closet-Index | Yes |
| `performance_pillar_verdict` | Standardized verdict from performance-attribution-intelligence: Consistent Outperformer / Inconsistent / Underperformer | Yes |
| `price_pillar_verdict` | Standardized verdict from operations-and-flows-intelligence: Competitive / In-Line / Expensive | Yes |
| `firm_pillar_verdict` | Standardized verdict from firm-intelligence: Strong Steward / Adequate / Concerns Identified | Yes |
| `pillar_evidence_summaries` | List of 2–3 sentence evidence summaries, one per pillar, sourced from sub-skill outputs | Yes |
| `data_as_of_date` | As-of date for each pillar's data inputs; list format, one per pillar | Yes |
| `rating_confidence` | Confidence level for the overall suggested rating: High / Medium / Low | Yes |
| `key_monitoring_flags` | Bulleted list of conditions that would trigger reassessment (e.g., manager departure, fee increase) | Yes |
| `suggested_fund_rating` | Computed output: Gold / Silver / Bronze / Neutral / Negative | Output |
| `official_fund_rating` | Official Fund Rating from the connected data provider, retrieved for cross-validation purposes | Optional |
| `official_investment_team_pillar` | Official Investment Team pillar score from the connected data provider, for cross-validation | Optional |
| `official_process_pillar` | Official Process pillar score from the connected data provider, for cross-validation | Optional |
| `official_firm_pillar` | Official Firm pillar score from the connected data provider, for cross-validation | Optional |

## Notes

- All `*_pillar_verdict` fields are sourced from sub-skill outputs, not retrieved directly from data providers.
- `official_*` fields are optional and used for cross-validation only — if the suggested rating differs significantly from official ratings, the discrepancy must be explained in the brief.
- `suggested_fund_rating` is a computed output applying the logic defined in SKILL.md Step 3. It is never retrieved from a data source.
- If fewer than 3 of the 5 required pillar verdicts are available, the skill produces a partial brief only and does not compute `suggested_fund_rating`.
