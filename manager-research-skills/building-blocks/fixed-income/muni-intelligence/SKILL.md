# Muni Intelligence

## Purpose

Evaluates municipal bond strategies across sector allocation, state concentration, credit quality, and relative value dimensions. Covers general obligation, revenue bond, high yield muni, and state-specific strategies. Assesses after-tax competitiveness and provides context on the muni ratio as a relative value indicator.

---

## Step 1 — Fund Identification and Muni Sub-Type Confirmation

Identify the fund by name or ticker and resolve it to a unique security ID. Confirm the fund is a municipal bond strategy using the category name. Classify into one of the following sub-types:

- **National Muni (IG):** Broad national diversification across states and sectors; general obligation and revenue mix
- **High Yield Muni:** Significant allocation to below-investment-grade or unrated muni bonds; higher yield, higher default risk
- **State-Specific Muni:** Concentrated in a single state for in-state tax benefits (e.g., California, New York)
- **Short/Intermediate Muni:** Duration-constrained strategies

Sub-type classification shapes the sector concentration thresholds and the relative value framing.

---

## Step 2 — Data Retrieval

**Sector allocation:**
- Current muni sector breakdown (hospital/healthcare, transportation, education, utilities, special tax, housing, general obligation, industrial development, etc.)
- Historical sector allocation at two points in time (current and 3 years prior) to identify sector rotation

**State and territory allocation:**
- Current top-10 state/territory allocations by percentage
- Explicit check for Puerto Rico, U.S. Virgin Islands, and any other U.S. territory exposure — these are common sources of credit stress in muni portfolios

**Credit quality and yield:**
- Credit quality distribution (AAA%, AA%, A%, BBB%, below-BBB%, unrated%)
- Portfolio yield

**Performance:**
- Trailing 1-, 3-, and 5-year returns with category percentile ranks
- Performance during periods with muni-specific dynamics (include 2022 rate shock, 2013 taper tantrum, and any analyst-referenced stress periods for specific sectors)

**Qualitative research:**
- Analyst commentary on sector shifts: has the manager been increasing/decreasing exposure to stressed sectors such as healthcare (Medicaid reimbursement risk), higher education (enrollment declines), or tobacco bonds?
- Deal selection commentary: does the manager participate in primary market deals vs. secondary market buying?

---

## Step 3 — Analysis

**Sector concentration:**
Flag any single sector with allocation greater than 25% of the portfolio. Pay particular attention to:
- **Healthcare/Hospital:** Under elevated pressure from Medicaid reimbursement reforms and declining hospital margins in many regions
- **Higher Education:** Enrollment declines and financial stress at small private colleges

**State concentration:**
Flag any single state with allocation greater than 20% of the portfolio. For state-specific funds, this threshold should be contextualized — by design, a California muni fund has near-100% California exposure. For national muni funds, concentration indicates active state selection.

**Puerto Rico and distressed territory exposure:**
Flag any exposure to Puerto Rico or the U.S. Virgin Islands explicitly. Note the current recovery status (Puerto Rico has been in restructuring since 2017) and the percentage of portfolio at risk.

**Muni ratio and relative value:**
The muni ratio compares AAA general obligation yields to equivalent-maturity Treasury yields. A ratio above 90% indicates munis are cheap relative to Treasuries; a ratio below 70% indicates munis are expensive. Note the approximate current muni ratio (from analyst research or market commentary) and assess whether the fund's duration/quality positioning reflects a view on relative value. Calculate approximate after-tax yield equivalent for a 37% marginal tax rate investor: after-tax equivalent = portfolio yield / (1 - 0.37).

**After-tax yield competitiveness:**
Frame the after-tax yield equivalent as indicative for high-tax investors. Never personalize or recommend based on individual tax circumstances.

---

## Step 4 — Output

Deliver the following:

1. **Sector allocation narrative**: Current top-5 sectors by weight, changes from 3 years ago, any stressed sector flags
2. **State exposure summary**: Top-10 states by weight, concentration flags, Puerto Rico/territory exposure
3. **Credit quality profile**: Distribution across rating buckets, comparison to category peers
4. **Muni ratio and after-tax yield**: Approximate muni ratio context, after-tax yield equivalent at 37% bracket (indicative only)
5. **Performance summary**: Trailing returns with category ranks, key stress period returns
6. **Muni verdict**: One-sentence summary — e.g., "The fund runs a quality-defensive approach with below-peer healthcare exposure and minimal territory risk, at the cost of slightly lower yield."

---

## Step 5 — Guardrails

- Tax implications vary by investor type, state of residence, and AMT status. Always frame after-tax yield as indicative for a hypothetical investor and not as personalized tax advice.
- Never recommend the fund based on tax efficiency alone.
- Puerto Rico and territory exposure should be flagged factually with current recovery context — do not express a view on the legal or political outcome of any restructuring process.
- Sector stress commentary (healthcare, higher education) should reference broad structural trends, not specific issuers, unless sourced directly from analyst research.
- For state-specific funds, apply appropriate thresholds — a 25% state concentration flag should not trigger on a state-specific fund's home state.
