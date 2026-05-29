# Data Contract — Investment Team Intelligence

This document defines every data concept required by the Investment Team Intelligence skill. Concept names are provider-agnostic. Mapping to specific provider IDs is in `providers/`.

---

## Concepts

| Concept | Type | Description |
|---|---|---|
| `manager_name` | string (list) | Full name(s) of current portfolio manager(s) on the fund |
| `manager_start_date` | date (list) | Date each current manager assumed responsibility for this fund |
| `manager_tenure_years` | float | Years the lead manager has managed this specific fund |
| `category_avg_manager_tenure` | float | Average manager tenure across funds in the same category peer group |
| `all_managed_strategies` | list of objects | All strategies currently overseen by the lead portfolio manager |
| `strategy_name_each` | string | Name of each strategy in the mandate map |
| `strategy_aum_each` | float (USD millions) | AUM for each strategy in the mandate map |
| `strategy_category_each` | string | Peer category for each strategy managed by the PM |
| `strategy_start_date_each` | date | Date the PM assumed management of each strategy |
| `aggregated_manager_aum` | float (USD millions) | Total AUM across all mandates managed by the lead PM |
| `insider_ownership_flag` | boolean / qualitative | Whether the PM holds a meaningful ownership stake in the fund; source is analyst commentary |
| `team_analyst_commentary` | text | Qualitative analyst research on team structure, bench depth, seniority, succession planning |
| `recent_team_changes` | text | Notes on any personnel departures, additions, or promotions flagged in recent research |
| `investment_team_pillar_verdict` | enum: Strong / Adequate / Weak | Final analyst verdict on the Investment Team pillar |
