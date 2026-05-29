# Data Contract — Equity News Intelligence

All concepts are provider-agnostic. Field IDs and tool names are defined in the relevant `providers/` adapter file.

| Concept Name | Type | Description |
|---|---|---|
| `recent_articles_list` | list of objects (qualitative) | List of recent analyst articles and research updates retrieved from the data provider, including article titles, dates, and summaries |
| `most_recent_article_date` | date | Date of the most recently published analyst research article or update for the stock |
| `fair_value_current` | numeric (USD) | Current analyst fair value estimate per share |
| `fair_value_prior` | numeric (USD) | Prior analyst fair value estimate per share, used to compute revision direction and magnitude |
| `fair_value_change_direction` | string | Direction of the most recent fair value revision: Increased / Decreased / Unchanged |
| `moat_current` | string | Current analyst economic moat rating: Wide / Narrow / None |
| `moat_prior` | string | Prior analyst economic moat rating; used to detect moat upgrades or downgrades |
| `moat_change_flag` | string | Summary of moat change: Upgraded / Downgraded / Unchanged |
| `corporate_events_narrative` | string (qualitative) | Analyst narrative summarising material corporate events: earnings releases, M&A, management changes, guidance updates, regulatory actions |
| `coverage_recency_flag` | string | Derived classification of coverage recency: Current / Recent / Stale / Very Stale, based on most_recent_article_date |
| `analyst_tone_narrative` | string (qualitative) | Assessment of the prevailing analyst tone across recent articles: Constructive / Neutral / Cautious, including any noted change in tone or conviction |
| `esg_controversy_news_narrative` | string (qualitative) | Narrative summary of any recent ESG-related controversies, lawsuits, governance events, or environmental incidents surfaced in recent news |
| `earnings_update_narrative` | string (qualitative) | Analyst narrative on the most recent earnings release — key takeaways, comparison to expectations, and implications for the investment thesis |
