# EM Debt Intelligence

## Purpose

Evaluates emerging market fixed income strategies across country allocation, currency composition, and macro sensitivity. Covers both hard currency and local currency EM debt, assessing how positioning has performed during EM-specific stress periods and whether concentration or currency risk is appropriately disclosed.

---

## Step 1 — Fund Identification and EM Focus Confirmation

Identify the fund by name or ticker and resolve it to a unique security ID. Confirm the fund is an emerging market fixed income strategy using the category name. If the fund is primarily developed market fixed income with incidental EM exposure, note this but proceed — the EM allocation modules will still apply to the relevant portion of the portfolio.

---

## Step 2 — Data Retrieval

**Country allocation:**
- Current top-10 country allocations by percentage
- Historical country allocations at two points in time (current and 3 years prior) to identify country rotation
- Note any country with allocation greater than 20% of the portfolio for concentration analysis

**Currency composition:**
- Local currency EM allocation percentage
- Hard currency (USD/EUR-denominated) EM allocation percentage
- USD-denominated bond percentage

**Performance:**
- Trailing 1-, 3-, and 5-year returns with category percentile ranks
- Returns during EM-specific stress periods using custom date ranges:
  - **2013 taper tantrum** (May 2013 – Dec 2013): sharp EM outflows following Fed tapering signal
  - **2018 EM selloff** (Jan 2018 – Dec 2018): dollar strengthening and idiosyncratic EM crises (Turkey, Argentina)
  - **2022 DM rate shock** (Jan 2022 – Dec 2022): rising US rates drew capital from EM; hard currency and local EM both impacted

**Credit and yield fundamentals:**
- Portfolio yield
- Average credit quality

**Qualitative research:**
- Analyst commentary on the manager's top-3 country allocation rationale (fundamentals, technicals, valuation, benchmark weight)
- Geopolitical risk commentary: any analyst flags on concentration in politically unstable or sanctions-exposed countries

---

## Step 3 — Analysis

**Country concentration:**
Flag any single country with allocation greater than 20% of the portfolio. For flagged countries, cross-reference with available geopolitical risk commentary. Frame the analysis in risk/return terms: is the overweight justified by yield premium, improving fundamentals, or benchmark structure? Do not make political judgments.

**Currency risk assessment:**
Local currency EM debt introduces a second layer of volatility — the fund's return in base currency is a product of the EM bond return and the local currency return vs. USD/EUR. Compare the fund's local vs. hard currency split to the peer median. Quantify the additional volatility that local currency exposure implies vs. a pure hard currency strategy.

**Local vs. hard currency contribution to volatility:**
If the fund holds significant local currency EM debt, flag that this materially increases volatility relative to hard currency peers. Verify whether the fund's stated risk profile and category peer group account for this.

**Stress period performance:**
Assess the fund's performance relative to category peers across the three EM stress periods. Determine whether the fund's country and currency positioning provided meaningful protection (outperformance) or amplified the drawdown (underperformance).

**Data reliability:**
EM country data may have reporting lags of 1–3 months. Note the data as-of date explicitly and flag any portfolio snapshot older than 3 months as potentially stale.

---

## Step 4 — Output

Deliver the following:

1. **Country allocation summary**: Top-10 country weights, any concentration flags (>20%), year-over-year rotation highlights
2. **Currency breakdown**: Local currency % vs. hard currency %, with volatility implication note
3. **EM stress period performance table**: Fund and category returns for 2013, 2018, and 2022 stress periods
4. **Country rationale narrative**: Analyst commentary on top-3 country positions (qualitative)
5. **Data reliability flag**: Explicit note on data as-of date and any staleness concern
6. **EM debt verdict**: One-sentence summary of the fund's EM risk profile — e.g., "The fund takes concentrated country positions in frontier markets with heavy local currency exposure, resulting in above-peer volatility."

---

## Step 5 — Guardrails

- Always flag EM data reliability limitations, including reporting lags and potential for material portfolio changes since the last disclosed date.
- Never make political judgments about specific countries. Assess country exposure exclusively in terms of risk/return, yield premium, and sovereign credit quality.
- Currency risk framing must be directional (local currency is more volatile than hard currency) but never prescriptive about which is "better."
- For funds with Puerto Rico, Venezuela, or sanctions-exposed country exposure, flag explicitly and note the source of commentary, but do not express a political opinion.
