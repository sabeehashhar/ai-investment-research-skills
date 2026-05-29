# Data Contract — Passive Fund rating Assembler

| Concept | Type | Description | Used In Steps |
|---|---|---|---|
| process_verdict | categorical | Consolidated Process pillar verdict drawn from passive-index-methodology / passive-strategy-classifier and passive-risk-analysis: Sound / Adequate / Concerns | Step 2, Step 3, Step 4 |
| price_verdict | categorical | Consolidated Price pillar verdict drawn from passive-implementation-quality (expense ratio, tracking difference, implementation quality): Excellent / Good / Adequate / Concerns | Step 2, Step 3, Step 4 |
| investment_team_verdict | categorical | Investment Team pillar verdict drawn from passive-investment-team-review: Strong Indexer / Adequate / Concerns (index funds) or Strong / Adequate / Weak (systematic funds) | Step 2, Step 3, Step 4 |
| performance_verdict | categorical | Performance pillar verdict drawn from passive-performance-review: As Expected / Mild Underperformance / Material Underperformance | Step 2, Step 3, Step 4 |
| official_fund_rating | categorical | Official Fund Rating from the connected data provider as of the most recent analyst review: Gold / Silver / Bronze / Neutral / Negative | Step 4, Step 5 |
| suggested_fund_rating | categorical | Analyst-derived suggested rating produced by this skill based on pillar verdict synthesis | Step 3, Step 4 |
| rating_confidence | categorical | Confidence level in the suggested rating based on data completeness and track record length: High / Medium / Low | Step 4 |
| pillar_evidence_summaries | text | Brief supporting evidence statements for each pillar verdict, drawn from upstream skill outputs | Step 4 |
| key_monitoring_flags | text | Conditions identified during the assessment that would prompt a rating review; includes fee changes, index methodology changes, firm ownership events, tracking error spikes, and key-person departures | Step 4 |
| data_as_of_dates | date | As-of dates for the key data inputs used in each pillar assessment; surfaced in the pillar summary table | Step 4 |
