# Benchmark Fit Intelligence

## Purpose

Evaluates whether the fund's stated benchmark is the most appropriate one for performance measurement. A benchmark that poorly reflects the fund's actual exposures will produce misleading alpha, tracking error, and risk statistics — this skill surfaces that problem and recommends corrective action where warranted.

---

## Step 1 — Fund and Benchmark Identification

Identify the fund by name or ticker. Retrieve:
- The fund's **primary stated benchmark** (as disclosed in fund documents)
- Any **alternative benchmarks** referenced in analyst research commentary or commonly associated with the fund's investment universe (e.g., a global equity fund may be measured against MSCI World but MSCI ACWI may be a better fit)

Use the id-lookup tool to resolve the fund identifier, then retrieve the `primary_benchmark` field.

---

## Step 2 — Data Retrieval

Retrieve the following statistics for the **stated benchmark**:
- R-squared (3yr and 5yr)
- Tracking error (3yr)
- Beta (3yr)

If analyst research or the fund's mandate suggests one or two **alternative benchmarks** may be a better fit, retrieve the same three metrics for each alternative. Label them `alternative_benchmark_1` and `alternative_benchmark_2`.

---

## Step 3 — Analysis

Apply the following interpretation framework:

**R-squared (coefficient of determination):**
- R² > 0.95 — tight fit; benchmark explains nearly all fund return variation
- R² 0.85–0.95 — reasonable fit; benchmark is acceptable but not perfect
- R² < 0.85 — poor fit; a meaningful portion of fund returns is unexplained by the benchmark; consider alternative

**Tracking error in context:**
- Lower tracking error vs. a benchmark indicates better explanatory power
- Compare TE against the stated benchmark vs. any alternatives — whichever is lower provides a stronger explanatory fit
- A fund with high TE vs. its stated benchmark but low TE vs. an alternative benchmark is likely being measured against the wrong index

**Beta context:**
- Beta consistently far from 1.0 (e.g., < 0.80 or > 1.20 over multiple periods) suggests systematic exposure mismatch
- For equity funds: beta < 0.80 may indicate the fund holds significant cash, bonds, or non-index sectors
- Document beta vs. both stated and alternative benchmarks where available

**Alternative benchmark test:**
- If analyst research references a different benchmark, retrieve the same R², TE, and beta for that benchmark
- Present a side-by-side table for the analyst to compare
- Note: lower R² relative to an alternative does not automatically invalidate the stated benchmark — fund mandate governs

**Benchmark fit verdict:**
Assign one of three verdicts:
- **Good Fit** — R² > 0.95, TE consistent with stated active share, beta near 1.0
- **Adequate Fit** — R² 0.85–0.95 or minor beta drift; no strong case for changing benchmark
- **Poor Fit** — R² < 0.85 or beta consistently far from 1.0; alternative benchmark produces materially better statistics

---

## Step 4 — Output

Produce the following:

1. **Benchmark statistics table** — columns: Benchmark Name | R² (3yr) | R² (5yr) | Tracking Error (3yr) | Beta (3yr). Rows: stated benchmark + any alternatives tested.
2. **Fit narrative** — 2–3 sentences per benchmark tested, explaining what the statistics mean in the context of this fund's mandate.
3. **Verdict and recommendation** — one of the three verdicts above, with a plain-language explanation. If Poor Fit, name the alternative and explain why it better represents the fund's exposures.

---

## Step 5 — Guardrails

- **Never change the official benchmark.** This skill produces analytical context only — the stated benchmark is a contractual and regulatory disclosure. Any recommendation to use an alternative is for analytical purposes (e.g., attribution analysis) only.
- If R² is low, present it as an **analytical flag**, not a criticism of the fund or manager.
- If fewer than 3 years of data are available, note this as a **data limitation** and do not issue a fit verdict.
- Do not infer benchmark mismatch from active share alone — a high-active-share fund can still have a well-fitting benchmark.
