# Data Contract — Passive Implementation Quality

| Concept | Type | Description | Used In Steps |
|---|---|---|---|
| tracking_error_3yr | numeric (%) | Annualised standard deviation of excess returns vs. primary benchmark over 3 years | Step 2, Step 4, Step 6 |
| tracking_error_5yr | numeric (%) | Annualised standard deviation of excess returns vs. primary benchmark over 5 years | Step 2, Step 4, Step 6 |
| alpha_1yr | numeric (%) | Return of fund minus return of benchmark over 1 year; proxy for tracking difference | Step 2, Step 4, Step 6 |
| alpha_3yr | numeric (%) | Return of fund minus return of benchmark over 3 years; proxy for tracking difference | Step 2, Step 4, Step 6 |
| alpha_5yr | numeric (%) | Return of fund minus return of benchmark over 5 years; used as primary tracking difference estimate | Step 2, Step 4, Step 6 |
| beta_3yr | numeric | Sensitivity of fund returns to benchmark returns over 3 years; target ≈ 1.00 | Step 2, Step 4, Step 6 |
| r_squared_3yr | numeric (%) | Percentage of fund return variance explained by the benchmark over 3 years | Step 2, Step 4, Step 6 |
| expense_ratio | numeric (%) | Annual total expense ratio as reported | Step 3, Step 4, Step 6 |
| average_spread | numeric (%) | Average bid-ask spread for the fund's ETF shares; measures implicit trading cost | Step 3, Step 6 |
| replication_method | qualitative | Whether the fund uses full replication, stratified sampling, or synthetic (swap-based) replication | Step 3, Step 5, Step 6 |
| securities_lending_flag | qualitative | Whether the fund operates a securities lending programme | Step 3, Step 6 |
| securities_lending_revenue_pct | qualitative | Percentage of securities lending revenue returned to the fund (vs. retained by manager) | Step 3, Step 4, Step 6 |
| capital_gains_distribution_history | qualitative | History of capital gains distributions; indicator of tax efficiency | Step 3 |
| implementation_verdict | categorical | Summary verdict: Excellent / Good / Adequate / Concerns | Step 6 |
