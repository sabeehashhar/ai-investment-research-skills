# Data Contract — Benchmark Fit Intelligence

## Required Data Concepts

| Concept | Description | Required |
|---|---|---|
| `primary_benchmark` | The fund's officially stated benchmark index, as disclosed in regulatory filings | Yes |
| `r_squared_3yr` | Coefficient of determination between fund and stated benchmark over the trailing 3-year period | Yes |
| `r_squared_5yr` | Coefficient of determination between fund and stated benchmark over the trailing 5-year period | Yes |
| `tracking_error_3yr` | Annualized standard deviation of the fund's return minus the benchmark return over 3 years | Yes |
| `beta_3yr` | Fund's beta relative to the stated benchmark over the trailing 3-year period | Yes |
| `alternative_benchmark_1` | Name/identifier of the first alternative benchmark to test (sourced from analyst research or mandate language) | Conditional |
| `alternative_benchmark_2` | Name/identifier of the second alternative benchmark to test | Conditional |
| `r_squared_alt1_3yr` | R-squared of fund vs. alternative_benchmark_1 over trailing 3 years | Conditional |
| `tracking_error_alt1_3yr` | Tracking error of fund vs. alternative_benchmark_1 over trailing 3 years | Conditional |
| `beta_alt1_3yr` | Beta of fund vs. alternative_benchmark_1 over trailing 3 years | Conditional |
| `r_squared_alt2_3yr` | R-squared of fund vs. alternative_benchmark_2 over trailing 3 years | Conditional |
| `tracking_error_alt2_3yr` | Tracking error of fund vs. alternative_benchmark_2 over trailing 3 years | Conditional |
| `beta_alt2_3yr` | Beta of fund vs. alternative_benchmark_2 over trailing 3 years | Conditional |
| `analyst_benchmark_commentary` | Qualitative analyst research text referencing benchmark selection, mandate, or universe | Optional |
| `benchmark_fit_verdict` | Computed output: Good Fit / Adequate Fit / Poor Fit | Output |

## Notes

- `alternative_benchmark_*` fields are only required if analyst research or the fund mandate suggests a different benchmark may be more appropriate.
- All statistical fields assume a rolling monthly return series; daily data acceptable if provider supports it.
- The `benchmark_fit_verdict` is computed by this skill — it is not retrieved from any data source.
