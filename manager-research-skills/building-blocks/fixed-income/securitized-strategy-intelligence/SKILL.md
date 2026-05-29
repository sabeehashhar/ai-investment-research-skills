# Securitized Strategy Intelligence

## Purpose

Provides specialized analysis for fixed income strategies with significant exposure to securitized credit (agency MBS, non-agency MBS, CMOs, ABS, CMBS) or bank loans. Addresses the unique structural complexity, prepayment dynamics, and liquidity characteristics that standard credit analysis does not capture.

---

## Step 1 — Fund Identification and Strategy Confirmation

Identify the fund by name or ticker and resolve it to a unique security ID. Confirm that the fund is primarily securitized-focused (MBS/ABS/CMBS/CMO > 30% of portfolio) or a bank loan strategy. If the fund does not meet this threshold, redirect to `credit-risk-intelligence` — this skill is not appropriate for conventional IG or HY strategies.

---

## Step 2 — Data Retrieval

The retrieval approach differs by strategy type. Both branches may apply for multisector funds with significant securitized and loan exposure.

### Branch A: Securitized Credit (MBS, CMO, ABS, CMBS)

**Quantitative data:**
- Agency MBS allocation percentage
- Non-agency MBS allocation percentage
- ABS allocation percentage
- CMBS allocation percentage
- Trailing 1-, 3-, and 5-year returns

**Qualitative data (analyst research):**
- CMO structure breakdown: exposure to senior tranches, mezzanine tranches, Z-tranches, and interest-only (IO) strips — quantified where disclosed
- Agency vs. non-agency split rationale
- Prepayment sensitivity narrative: how the manager positions for or against prepayment risk; how the portfolio behaves when rates fall and refinancing accelerates
- Performance in falling rate environments (prepayment risk realization periods)

### Branch B: Bank Loan Strategies

**Quantitative data:**
- Bank loan allocation percentage as share of total portfolio
- Trailing 1-, 3-, and 5-year returns
- Performance in rising rate environments (floating rate benefit periods)

**Qualitative data (analyst research):**
- Diversification beyond bank loans: does the manager hold high yield bonds, CLO tranches, or other instruments alongside loans?
- Credit line availability and usage: does the fund maintain a revolving credit facility to manage redemptions without forced selling?
- Liquidity management approach: settlement timelines for loans vs. redemption terms; how the manager handles periods of elevated redemptions
- Floating rate exposure narrative and performance in rising rate cycles

---

## Step 3 — Analysis

**Securitized funds:**
- Assess structure complexity using the CMO tranche breakdown. Flag any concentration in Z-tranches or IO strips — these are among the most volatile structured instruments and indicate high structural leverage.
- Evaluate agency vs. non-agency split: non-agency MBS carries credit risk that agency MBS does not; compare to peer universe.
- Prepayment risk assessment: falling rates accelerate prepayments, forcing reinvestment at lower yields and shortening portfolio duration unexpectedly. Determine whether the manager's positioning mitigates or amplifies this effect.
- Compare the fund's structural complexity to simpler fixed income alternatives (e.g., core bond fund); note whether the additional complexity has been compensated by better risk-adjusted returns.

**Bank loan funds:**
- Liquidity mismatch risk: bank loans typically settle in T+7 to T+20 days, while fund redemptions may be daily. A credit facility reduces forced selling but adds leverage. Assess explicitly.
- Diversification quality: a fund with 95%+ bank loans has minimal buffer against loan-specific stress; flag concentration.
- Rising rate performance: bank loans have floating rates resetting to benchmarks (SOFR); verify the fund has captured the expected rate uplift during recent rising rate cycles.

---

## Step 4 — Output

Deliver the following:

1. **Structure breakdown narrative**: CMO tranche exposure or bank loan concentration, with specific percentages where available
2. **Rate and prepayment sensitivity assessment**: How the fund is expected to perform in rising vs. falling rate environments, with supporting performance data
3. **Liquidity risk assessment** (bank loans): Credit facility status, redemption terms, settlement timeline mismatch
4. **Comparison to simpler alternatives**: Performance and risk-adjusted return comparison to a conventional core bond or IG fund
5. **Structural complexity verdict**: Simple / Moderate / Complex, with a rationale sentence

---

## Step 5 — Guardrails

- CMO decomposition is primarily qualitative and depends on analyst research availability. If structural data is insufficient, state this explicitly and direct the user to issuer-level prospectus analysis before making allocation decisions.
- Never imply that structural complexity is inherently good or bad — complex structures can offer yield enhancement with appropriate risk management.
- For bank loan liquidity risk, frame the credit facility as a mitigant, not a guarantee of liquidity.
- Flag any analysis where reported securitized allocation percentages are estimates derived from approximations rather than direct disclosure.
