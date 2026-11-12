# Persona & Use Case: AML Alert Triage Assistant

## The Persona: Elin, AML Analyst at Fiktivbanken AB

Fiktivbanken AB is a fictional mid-size Swedish test bank (think Länsförsäkringar Bank or
Sparbanken scale) — big enough to run a real transaction monitoring system,
too small to have a 200-person financial crime unit.

## Her Situation

- Fiktivbanken's transaction monitoring system (rules engine, e.g. comparable to
  NICE Actimize or Trapets) generates roughly **80–120 alerts per day** for a
  team of **6 analysts**.
- Working assumption: **90–95% of these alerts are false positives.** This is
  a vendor and consultancy figure with no measured public source; FI collects
  alert counts from banks but does not publish them. The few studies on real
  bank data report 3% to 17% of alerted cases as suspicious
  (`research/round3/analyst-world.md`, section 1).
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
6. Write a disposition note, **also when the alert is closed as
   "no suspicion"**. From 10 July 2027 this is an express rule: AMLR
   Art. 77(1)(b) requires a record of every assessment, with the information
   considered and the result, whether or not a report is filed. Today it
   follows indirectly from 5 kap. 3 § p. 1 of lagen (2017:630), and FI has
   sanctioned alerts dismissed with a generic comment (Trustly, 2022). Or
   escalate to a senior investigator; the report to Finanspolisen is sent by
   the bank's compliance officer (AMLR Art. 69(6)).

**This takes 20–45 minutes per alert** (assumption; vendor sources say 20–60
minutes, and no measured figure is public). Most of that time goes to gathering
context and writing prose justifying obvious false positives.

## The Pain, in Numbers She'd Recognize

- Her team spends an estimated **70% of its hours documenting
  non-suspicion** (assumption, not a sourced figure).
- FI (Finansinspektionen) has sanctioned firms over how alerts are produced
  and handled: Trustly (SEK 130m, 2022: alerts dismissed with an identical
  generic comment), Länsförsäkringar Bank (SEK 90m, 2022: no detailed
  procedures for alert handling and prioritisation, scenarios that ignored
  customer knowledge), and an order against SEB (2020: scenarios that
  switched themselves off after an alert). The large Swedbank (SEK 4bn) and
  SEB (SEK 1bn) fines of 2020 concern governance of Baltic subsidiaries, not
  alert handling. So management can't simply raise thresholds or suppress
  alerts to cut volume; that invites the same kind of finding.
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

- **Must not auto-close alerts.** This is a design choice, not a legal ban.
  The AMLA draft guideline on ongoing monitoring (paras 78–79) allows
  automated closing only where no risk indicators remain, with documented
  logic and human oversight by sampling. The Danish FSA ordered Spar Nord
  (2023) to reopen every alarm its machine-learning tool had closed without
  manual review. Ranking and drafting while the analyst decides stays clear
  of both.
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

- **FI decisions against Trustly (2022), Länsförsäkringar Bank (2022) and the
  SEB order (2020)** — describe what *inadequate* alert handling looks like,
  i.e. requirements stated in the negative. Swedish only; summaries in
  `research/round3/alert-handling-requirements.md`.
- **Finanspolisen's reports and the national risk assessment** — Swedish
  typologies with quantities (`research/round3/analyst-world.md`, section 2).
  There is no dedicated FATF report on cash-intensive businesses; that
  typology is spread across several FATF and national documents.
- **Finanspolisen's annual report 2025 and FinCEN's narrative guidance** —
  what a good report contains. FinCEN names who, what, when, where and why,
  with "how" as also important.
