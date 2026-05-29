# Credit Risk Intelligence

## Purpose

Evaluates a fixed income fund's credit quality positioning, spread cycle behavior, and default risk exposure. Covers investment grade, high yield, multisector, and bank loan strategies. Assesses whether credit risk is manager-driven or index-driven and how positioning has played out across credit stress periods.

---

## Step 1 — Fund Identification and Sub-Category Classification

Identify the fund by name or ticker and resolve it to a unique security ID. Classify the fund into one of the following sub-categories based on its category name and portfolio composition:

- **Investment Grade (IG):** Primarily BBB and above; low HY exposure
- **High Yield (HY):** Primarily BB and below; significant default risk
- **Multisector:** Blends IG, HY, and sometimes government bonds; manager has wide latitude
- **Bank Loan:** Floating-rate, below-investment-grade loans; illiquid but rate-resilient

Sub-category classification drives which analytical modules are activated in Step 3.

---

## Step 2 — Data Retrieval

**Credit positioning (current and historical):**
- Investment grade allocation percentage
- High yield allocation percentage
- Government bond allocation percentage
- Average credit quality (letter-grade or numeric scale)
- Portfolio yield (as a proxy for embedded credit risk)

**Sector allocation:**
Retrieve current sector breakdown (financials, energy, consumer discretionary, healthcare, industrials, utilities, etc.) to identify sector-level credit concentrations.

**Stress period performance:**
Retrieve fund and category returns for key credit stress events using custom date ranges:
- **2008–09 Global Financial Crisis** (Oct 2008 – Mar 2009): severe credit spread widening, HY and structured credit repriced dramatically
- **2020 COVID spread widening** (Feb 2020 – Mar 2020): sudden liquidity shock, IG and HY sold off sharply
- **2022 HY selloff** (Jan 2022 – Dec 2022): rising rates compounded HY spread widening

**Qualitative research:**
Retrieve analyst research for: spread cycle positioning narrative; default analysis (HY funds only); manager commentary on sector rotation and credit selection discipline.

---

## Step 3 — Analysis

**Credit positioning vs. peers:**
Compare the fund's HY/IG split to the category median. Classify the fund as Conservative (lower HY than median), Market-Like (within 5 percentage points of median), or Aggressive (higher HY than median).

**Manager-driven vs. index-driven credit risk:**
Identify whether large shifts in HY/IG allocation coincide with spread cycle turning points (tightening or widening). If shifts are systematic and timely, this is evidence of active credit risk management. If allocations move in line with index rebalancing, flag as benchmark-driven.

**Default loss analysis (HY funds only):**
Using analyst research, identify any significant holdings in defaulted or distressed names. Assess whether the manager exited positions before or after default events. Quantify impact where disclosed.

**Spread cycle performance:**
Determine whether the fund outperformed during spread widening (defensive positioning) or spread tightening (aggressive positioning). Label the manager's revealed preference and assess consistency with stated investment philosophy.

**Sector concentration:**
Flag any single sector with allocation greater than 30% of the portfolio. Note any concentration in sectors with elevated current credit stress (e.g., healthcare under reimbursement pressure, commercial real estate).

---

## Step 4 — Output

Deliver the following:

1. **Credit positioning table**: Fund HY%, IG%, Govt%, average credit quality vs. category medians
2. **Spread cycle performance table**: Fund and category returns across 2008–09, 2020, and 2022 stress periods
3. **Default analysis narrative** (HY funds only): Key defaulted holdings, exit timing, impact assessment
4. **Sector concentration summary**: Top 3 sectors by weight, any concentration flags
5. **Credit risk verdict**: Conservative / Market-Like / Aggressive vs. peers, with a one-sentence rationale

---

## Step 5 — Guardrails

- Credit quality can change rapidly in stressed markets. Always confirm data recency; flag if portfolio data is more than 3 months old.
- Flag if analyst research is more than 6 months old — credit dynamics may have shifted materially.
- For HY funds, the default analysis is qualitative and depends on analyst research availability. Note if this is incomplete.
- Never characterize a credit rating (e.g., BB) as inherently risky or safe without referencing the fund's stated risk tolerance and peer context.
- Sector credit stress commentary must be framed as analytical context, not investment advice.
