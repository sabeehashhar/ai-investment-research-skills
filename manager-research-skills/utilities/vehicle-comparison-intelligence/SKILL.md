# Vehicle Comparison Intelligence

## Purpose

Compares all available vehicles and share classes for the same underlying strategy, helping analysts and advisors identify the most cost-efficient and tax-efficient option for a given investor type. Many strategies are available across multiple wrappers (ETF, institutional mutual fund, retail mutual fund, advisor class) with materially different cost structures. This skill makes those differences explicit and quantifies the total cost of ownership by investor profile.

---

## Step 1 — Strategy Identification

Identify the strategy by name, ticker, or ISIN — do not anchor to a single share class. Use the id-lookup tool to retrieve the **StrategyID** associated with the fund, then enumerate all share classes and vehicles linked to that strategy.

For each share class or vehicle, record:
- Share class name and identifier
- Share class type: Institutional / Retail / ETF / Advisor / Clean / R-class / other
- Whether it is a mutual fund (open-end) or ETF wrapper

---

## Step 2 — Per-Vehicle Data Retrieval

For each share class and vehicle, retrieve:
- **Net expense ratio** (annual, as percentage of AUM)
- **Minimum investment** (stated minimum in prospectus)
- **Load structure**: front-end load (%), back-end/deferred load (%), or no-load
- **12b-1 fee** (distribution fee, if any; embedded in expense ratio or stated separately)
- **Broker availability**: whether the share class is available on major platforms (sourced from analyst research or provider data)
- For ETF vehicles only:
  - **Average bid-ask spread** (as a percentage of NAV)
  - **Daily trading volume** (average shares or dollar volume)
- **Capital gains distribution history**: has the vehicle distributed taxable capital gains in the past 3 years? (flag: Yes / No / Unknown)
- **Tax efficiency flag**: ETF vehicles are generally more tax-efficient due to in-kind creation/redemption; note this as a structural advantage

---

## Step 3 — Comparison Matrix and Cost Analysis

**Build the vehicle comparison matrix:**
Create a table with all share classes as rows and the following columns: Vehicle Name | Type | Expense Ratio | Front Load | 12b-1 Fee | Min Investment | Avg Spread | Cap Gains Flag | Platform Availability.

**Total cost of ownership (TCO) calculation by investor type:**

For a standardized $100,000 investment over 1 year:

- **Retail investor (mutual fund, front-end load):**
  TCO = Front Load % + Expense Ratio %
  Example: 3.00% load + 0.85% ER = 3.85% first-year cost

- **Institutional investor (no-load mutual fund):**
  TCO = Expense Ratio % only
  Example: 0.40% ER = 0.40% first-year cost

- **ETF investor:**
  TCO = Expense Ratio % + (0.5 × Avg Spread %) × Assumed Annual Turnover Rate
  Use 10% assumed annual portfolio turnover as the standard assumption for long-term holders
  Example: 0.15% ER + (0.5 × 0.05%) × 10% = 0.15% + ~0.003% ≈ 0.153%

**Breakeven analysis:**
Calculate the AUM level at which an institutional share class (lower ER, high minimum) becomes cheaper than the ETF vehicle (very low ER + spread cost). Formula: set institutional TCO = ETF TCO and solve for AUM. Present as a dollar threshold.

**Tax efficiency ranking:**
Rank vehicles by estimated tax efficiency:
1. ETF (in-kind creation/redemption; rarely distributes capital gains)
2. Institutional mutual fund (lower turnover, no load distributions)
3. Retail mutual fund (may distribute capital gains; load redemptions can trigger gain events)

Note: tax efficiency is structural, not guaranteed. Actual outcomes depend on fund turnover, manager decisions, and investor account type (taxable vs. tax-deferred).

---

## Step 4 — Output

Produce the following:

1. **Vehicle comparison table** — all share classes with cost and structure fields.
2. **Total cost of ownership by investor type** — three scenarios (retail / institutional / ETF investor) with dollar amounts at $100K and $1M investment levels.
3. **Breakeven analysis** — AUM threshold where institutional class beats ETF.
4. **Recommendation by investor profile:**
   - Small retail investor (< $100K): [vehicle recommendation]
   - Large retail investor ($100K–$1M): [vehicle recommendation]
   - Institutional investor (> $1M): [vehicle recommendation]
   - Tax-sensitive investor: [vehicle recommendation]

---

## Step 5 — Guardrails

- **Recommendations are cost-based only.** Suitability depends on the investor's specific tax situation, account type (IRA vs. taxable), jurisdiction, and investment horizon — all of which are outside this skill's scope. Always include this disclaimer in the output.
- Do not recommend a specific share class without noting its minimum investment requirement — a recommendation that is inaccessible to the investor is not actionable.
- If spread data is unavailable for an ETF vehicle, note this as a data gap and omit the spread component from TCO rather than estimating it.
- If fewer than 2 share classes are found for the strategy, note that a full vehicle comparison is not applicable and present single-vehicle cost analysis only.
