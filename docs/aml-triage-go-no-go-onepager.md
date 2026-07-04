# AML Triage Assistant — Go/No-Go Decision One-Pager

Purpose: a 2-week, timeboxed research spike to determine whether this project
is doable, before committing further build time. Each section below is a
question the spike must answer. Stalling on a section tells you exactly
where the real risk is.

## 1. The 90-Second Demo

Write the demo script *first*, before any code:

> "Here are 50 alerts from a synthetic bank. The system risk-ranks them,
> drafts an investigator narrative for the top one — citing the transaction
> pattern and the relevant regulatory ground. Here's the eval dashboard
> showing precision against ground truth."

If this paragraph can't be written crisply by day 3, the scope is wrong.

## 2. Synthetic Data Plan

- What entities exist: customers, accounts, transactions.
- What "normal" behavior looks like.
- Which 3–4 typologies to inject (e.g. structuring under thresholds, rapid
  movement/layering, dormant-account reactivation, mule patterns).

Spike question: generate this with a custom script, or use an existing
generator (e.g. AMLSim from IBM Research, or PaySim) to move faster?

Note: you control ground truth because *you* inject the crimes — that's what
makes evaluation possible at all.

## 3. Rules Layer

Which 4–6 deliberately imperfect rules produce alerts, including realistic
false positives (that's the whole premise of the project). This should be
the most familiar territory given prior AML/KYC experience — if it isn't
easy, that's a signal worth noting.

## 4. LLM Layer

Exactly what the model does — pick at most two jobs:
- Risk-rank alerts?
- Summarize evidence?
- Draft a SAR-style narrative?

Also: which model/API, and a rough cost estimate for ~500 eval runs.

## 5. RAG Layer

- Corpus: FATF recommendations, EU AMLD extracts, FI guidance (all public).
- Chunking approach.
- What a citation looks like in the output.

Spike question: is the regulation text actually retrievable in useful
chunks, or too cross-referential to work cleanly? Test with 10 manual
queries against the raw documents before building anything.

## 6. Evals — The Differentiator

Three numbers the write-up should report:
- **Ranking quality** — do injected crimes land in the top decile?
- **Narrative faithfulness** — % of claims traceable to actual transaction
  data (hallucination rate).
- **Citation accuracy** — does the cited regulation actually support the
  claim made?

If these three can be defined precisely, the project is fundamentally sound.
This section should never be the one that gets cut.

## 7. Cut Lines

Write down explicitly, now, what v1 does **not** do:
- No UI beyond minimal (a notebook or bare Streamlit page is fine).
- No real data.
- No BankID integration.
- No multi-jurisdiction coverage.
- No claims of production-readiness.

Scope creep is the most likely failure mode — protect this section
deliberately.

## 8. Effort Honesty

- Estimate hours per section (2–5 each).
- Multiply by 1.5.
- Divide by realistic weekly available hours (be brutal about this).
- If total exceeds ~3 months to a deployed v1, cut from Section 4 or 5 —
  never from Section 6.

## Decision Rule

**GO** if, by day 14, the following exist:
- (a) 200 synthetic transactions generated with 2 injected typologies,
- (b) one rule producing alerts,
- (c) one manual LLM prompt producing a narrative that reads as plausible.

That's not the project itself — it's proof the project has no hidden walls.

## Suggested First Step of the Spike

Before touching data generation: spend one evening reading two or three
public FATF typology reports and one FI enforcement decision (English
summaries exist for the Swedbank/SEB AML penalties). This grounds the whole
design in reality and doubles as interview material later — "I designed my
typologies off the Swedbank case" is a strong sentence to be able to say.
