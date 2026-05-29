# Data Contract — Firm Intelligence

This document defines every data concept required by the Firm Intelligence skill. Concept names are provider-agnostic. Mapping to specific provider IDs is in `providers/`.

---

## Concepts

| Concept | Type | Description |
|---|---|---|
| `firm_pillar_rating` | enum: High / Above Average / Average / Below Average / Low | Analyst-assigned Firm pillar rating for the firm |
| `firm_pillar_narrative` | text | Full analyst research narrative for the Firm pillar: governance, culture, ownership, stewardship |
| `firm_medalist_distribution` | list of {tier, pct_of_strategies} | Percentage of firm strategies in each Fund Rating tier (Gold, Silver, Bronze, Neutral, Negative) |
| `firm_star_distribution` | list of {stars, pct_of_strategies} | Percentage of firm strategies in each star rating bucket (1–5) |
| `firm_avg_expense_ratio` | float (%) | Average net expense ratio across all firm strategies |
| `industry_avg_expense_ratio` | float (%) | Industry-wide average net expense ratio for comparison |
| `firm_manager_turnover_rate` | float (%) or qualitative | Rate of portfolio manager departures at the firm level; may be qualitative from analyst commentary |
| `firm_aum` | float (USD billions) | Total AUM across all strategies managed by the firm |
| `firm_aum_trend` | timeseries of {date, aum_usd_billions} | Firm total AUM over trailing 3–5 years |
| `firm_stewardship_narrative` | text | Analyst commentary on governance, ownership structure, incentive alignment, and conflicts of interest |
| `firm_recent_events` | text | Notes on significant organizational events: ownership changes, leadership changes, regulatory actions |
| `firm_verdict` | enum: Strong Steward / Adequate / Concerns Identified | Final Firm pillar verdict |
