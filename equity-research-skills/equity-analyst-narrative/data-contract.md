# Data Contract — Equity Analyst Narrative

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
| `investment_thesis_narrative` | qualitative | Primary analyst thesis: the core reason to own or avoid this stock |
| `bull_case_narrative` | qualitative | Analyst description of the scenario in which the stock outperforms expectations |
| `bear_case_narrative` | qualitative | Analyst description of the scenario in which the stock underperforms or the thesis is wrong |
| `key_risks_narrative` | qualitative | Analyst identification of the most material risks to the investment case |
| `competitive_advantages_narrative` | qualitative | Analyst description of the company's competitive strengths and differentiation |
| `management_assessment_narrative` | qualitative | Analyst view of management quality, capital allocation discipline, and shareholder alignment |
| `analyst_name` | string | Name of the covering analyst |
| `analyst_coverage_date` | date | Date analyst coverage was initiated or most recently confirmed |
| `thesis_last_updated` | date | Date the investment thesis was most recently materially updated |

---

## Output / Derived Concepts

| Concept Name | Type | Description |
|---|---|---|
| `coverage_status` | string | Coverage confirmation: Covered / Not Covered |
| `staleness_flag` | string | Staleness classification based on thesis_last_updated: Current (< 6 months) / Mild Staleness (6–12 months) / Stale (> 12 months) |
| `conviction_signal` | string | Analyst conviction level derived from language scan: High / Neutral / Hedged / Concern |
| `conviction_quote` | qualitative | Verbatim quote supporting the conviction signal, if found |
| `thesis_summary` | qualitative | Structured synthesis of all narrative sections for presentation output |
