# Persona & Use Case: AML Alert Triage Assistant

## The Persona: Elin, AML Analyst at "Norrbank"

Norrbank is a fictional mid-size Swedish bank (think Länsförsäkringar Bank or
Sparbanken scale) — big enough to run a real transaction monitoring system,
too small to have a 200-person financial crime unit.

## Her Situation

- Norrbank's transaction monitoring system (rules engine, e.g. comparable to
  NICE Actimize or Trapets) generates roughly **80–120 alerts per day** for a
  team of **6 analysts**.
- Industry-documented reality: **90–95% of these alerts are false positives.**
  A pensioner receiving an inheritance. A small business with seasonal cash
  spikes. A student receiving rent money from parents abroad. Rules can't
  distinguish these from real structuring — they flag everything near a
  threshold.

## Her Workflow, Today

Per alert:
1. Open the alert.
2. Pull the customer's KYC profile (who they are, expected activity, risk
   rating).
3. Pull 3–12 months of transaction history.
4. Eyeball the pattern against the triggering rule.
5. Check for connected accounts / counterparties.
6. Write a disposition note — **mandatory even to close an alert as
   "no suspicion"**, because regulators audit closed alerts. Or escalate to a
   senior investigator, who may file a SAR to Finanspolisen.

**This takes 20–45 minutes per alert.** Most of that time goes to gathering
context and writing prose justifying obvious false positives.

## The Pain, in Numbers She'd Recognize

- Her team spends an estimated **70% of its hours documenting
  non-suspicion**.
- FI (Finansinspektionen) has fined Swedish banks for inadequate alert
  handling (Swedbank: 4 billion SEK; SEB: 1 billion SEK) — so management
  can't simply raise thresholds to cut alert volume; that invites the same
  kind of fine.
- The only real levers: hire more analysts (expensive), or make each analyst
  faster.

## Where the Tool Sits in Her Day

At 08:30, instead of 100 undifferentiated alerts, Elin sees them
**risk-ranked**, each with a pre-drafted context summary, for example:

> "Alert triggered: three cash deposits of 9,500 SEK within 5 days
> (threshold-proximity rule). Customer: sole trader, restaurant, 8-year
> relationship, declared cash-intensive business at onboarding. Pattern
> consistent with declared activity; no connected-party risk flags. Similar
> pattern in same months, previous two years. Suggested disposition: low
> priority. Regulatory context: [cites relevant AMLD article / FI guidance on
> cash-intensive businesses]."

She verifies, edits, dispositions — **8 minutes instead of 30**. For the
top-ranked alert (e.g. rapid in-out flows to a newly onboarded counterparty),
she starts her real investigation with the evidence already assembled.

## What the Tool Must NOT Do

This belongs prominently in the project write-up — it demonstrates
regulatory maturity, not just technical capability:

- **Must not auto-close alerts.** A human disposition is a regulatory
  requirement.
- **Narratives must be verifiable.** Every claim must be traceable to actual
  transaction data, because Elin signs her name to the disposition and FI
  audits *her*, not the model.

This is why the hallucination/faithfulness eval isn't an academic add-on —
it's the difference between a tool a compliance officer would pilot and one
they'd ban.

## Why This Persona Matters for Requirements

Every open design question in the project should be answered by referring
back to Elin:

| Question | Answered by |
|---|---|
| What should the LLM output? | Whatever shortens Elin's 30 minutes |
| Which typologies to inject? | The ones that generate her real queue: threshold-proximity cash, rapid movement, dormant reactivation, mule-pattern inflows |
| What does the eval measure? | Would trusting the ranking make Elin miss an injected crime (recall in top decile)? Can she trust the narrative's claims (faithfulness)? |
| What's the demo? | Elin's 08:30 queue, before and after |

## Useful Public Sources to Build Elin's World From

- **FI enforcement decisions against Swedbank and SEB** (English summaries
  exist) — describe what *inadequate* alert handling looks like, i.e.
  requirements stated in the negative.
- **FATF report on money laundering through cash-intensive businesses** —
  source of realistic false-positive archetypes.
- **FinCEN or EBA publications on SAR quality** — what a good investigator
  narrative contains.
