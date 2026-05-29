# Data Contract — Passive People Review

| Concept | Type | Description | Used In Steps |
|---|---|---|---|
| fund_type | categorical | Classification of the fund as index fund or systematic/factor fund; determines which analytical track is applied | Step 1 |
| manager_name | text | Name(s) of the portfolio manager(s) listed on the fund | Step 2A, Step 2B, Step 5 |
| manager_start_date | date | Date the current or longest-tenured portfolio manager began managing the fund | Step 2A, Step 2B, Step 5 |
| manager_tenure_longest | numeric (years) | Tenure in years of the longest-serving current portfolio manager | Step 3A, Step 3B, Step 5 |
| avg_manager_tenure | numeric (years) | Average tenure across all currently listed portfolio managers | Step 3A, Step 3B, Step 5 |
| firm_manager_tenure_dist | qualitative | Distribution of portfolio manager tenures across the firm; signals stability of the broader investment organisation | Step 3A, Step 4A |
| firm_indexing_commitment | qualitative | Assessment of whether passive management is a core strategic business or peripheral at the firm level | Step 3A, Step 4A, Step 5 |
| team_operational_depth | qualitative | Size, specialisation, and infrastructure of the indexing team; includes trading desk and operations staff dedicated to passive management | Step 3A, Step 4A, Step 5 |
| technology_systems_commentary | qualitative | Analyst commentary on proprietary systems, execution algorithms, or portfolio management tools supporting index replication | Step 3A, Step 4A |
| model_governance | qualitative | Description of the governance structure for the factor model; committee vs. single decision-maker; change control process; systematic funds only | Step 3B, Step 4B, Step 5 |
| research_depth | qualitative | Assessment of the team's factor research quality, academic grounding, and factor definition rigour; systematic funds only | Step 3B, Step 4B |
| investment_team_verdict | categorical | Summary verdict: Strong Indexer / Adequate / Concerns (Track A) or Strong / Adequate / Weak (Track B) | Step 4A, Step 4B, Step 5 |
