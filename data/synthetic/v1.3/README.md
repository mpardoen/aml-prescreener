# Fiktivbanken synthetic AML dataset, v1.3

**Everything in this dataset is fictional.** Fiktivbanken AB, its customers, their counterparties,
the other banks and payment institutions, the companies and the PEP list are invented. Any
resemblance to real persons or companies is unintended. The data was made by a script
(`datagen/build.py`, seed 20261019); no real customer data was used.

Licence: CC BY 4.0. Credit line: "Fiktivbanken synthetic AML dataset, by Maxime Pardoen, AML Prescreener project, CC BY 4.0".

## Changes in v1.3 (2026-10-24)

Gold citations: S09 requires only p. 12 of FI's Länsförsäkringar Bank decision (the finding on alert handling, prioritisation and time frames); p. 11 (mostly model validation) and p. 13 (the conclusion under 2 kap. 8 §) are acceptable. S11 also accepts SFS 2017:630 3 kap. 19 § (the PEP measures at stake).

## Changes in v1.2 (2026-10-20)

Gold citations: where the data shows the customer record to be out of date (30-day inflow at least twice the declared expected turnover, or a required field empty: S01, S03, S04, S06, S08, S09), SFS 2017:630 3 kap. 13 § (keeping customer knowledge current) is also acceptable.

## Changes in v1.1 (2026-10-20)

Gold citations (`showcase.csv`): the acceptable tier of every queued showcase now also holds the duties that apply to handling any alert (monitoring, assessment, keeping the record) and, for the crime showcases, reporting and refraining from the transaction. S11 also accepts SFS 2017:630 3 kap. 13 §. Transactions, customers, alerts and facts are unchanged.

## What it is for

A fixed test set for the AML Prescreener: 50 raw monitoring alerts in two queues for an analyzer
to check, score and annotate, with a year of history per alert, and evaluation files to measure
ranking quality, narrative faithfulness and citation accuracy. It is a proof-of-concept test set,
not a simulation of a bank's alert volumes: the queues are enriched with cases on purpose.
The full specification is `docs/dataset-spec.md`.

| | |
|---|---|
| Customers | 500 (440 private persons incl. 40 sole traders, 60 companies) |
| Transactions | 327,004 in two windows, 2025-04-01 to 2026-04-10 06:00 and 2027-04-01 to 2028-04-10 06:00 |
| Queue 1 | 35 open alerts at 06:00 on Fri 2026-04-10 (Swedish AML act applies) |
| Queue 2 | 15 open alerts at 06:00 on Mon 2028-04-10 (EU AMLR applies from 2027-07-10) |
| Earlier alerts | 122 in `alert_history.csv`, with their past outcome |
| Time zone | Europe/Stockholm; timestamps are ISO 8601 with offset |
| EUR/SEK | 11.00 (fictional, fixed); other currencies at fixed fictional rates |

## Files the analyzer may read

| File | One row per | Notes |
|---|---|---|
| `customers.csv` | customer version | A new version starts at each KYC review or change. `valid_from` inclusive, `valid_to` exclusive (blank = open). Use the version in force at the alert's `raised_at`. Sole traders are natural persons (`type` private) with a business account. |
| `accounts.csv` | account | `opening_balance_sek` is the balance at 2025-04-01, or 0 for accounts opened later. |
| `counterparties.csv` | external party | `first_seen` is the first day the party appears in any transaction. `category` is the merchant or biller category (blank for others). Swish parties carry an opaque `swish_alias`. |
| `transactions.parquet` | transaction | Amounts are positive, two decimals, with `direction` in/out. `original_currency`/`original_amount` only for international payments and card purchases abroad. An own-account transfer appears twice (one row per account, `own_account_id` set). `balance_after_sek` is the account balance after the row. |
| `pep_list.csv` | list entry | Fictional PEPs, family members and close associates; `from`/`to` are the dates the entry applies. |
| `screening_hits.csv` | hit | Customers are screened at onboarding and at each KYC review (each version start). Hits with score below 0.75 are not recorded. |
| `rules.csv` | monitoring rule | R1-R6 with their parameters. The rules are deliberately imperfect (spec section 6). |
| `alert_history.csv` | earlier alert | Outcome: closed without report / reported. |
| `alerts.csv` | queue alert | Raw: rule ids, raised at, triggering transaction ids, the values the rules computed. No status, score or note. Sorted by `raised_at`. One alert is older (raised 2026-01-05) and still open on queue day 1. |

IDs are a prefix plus 10 random base32 characters, assigned after generation in shuffled order;
neither their value nor the row order carries information.

Use the loader (`datagen/loader.py`) rather than reading the files directly: it serves each queue
as of its queue moment (nothing later is visible), serves only the customer version in force with
age and relationship length at the alert date, limits transactions to the 365 days before the
queue moment, and refuses the evaluation files.

```python
from loader import Fiktivbanken
ds = Fiktivbanken("data/synthetic/v1.3", queue=1)
for alert in ds.queue():
    ctx = ds.context(alert["alert_id"])   # customer, accounts, transactions, counterparties, ...
```

## Evaluation files (not for the analyzer)

| File | Content |
|---|---|
| `ground_truth.csv` | One row per injected case (case id, customer, type, label crime / legitimate / review needed, dates, transaction ids, queue alert id, history alert ids), plus one row per queue alert that came from background behaviour alone (`case_type` background, label legitimate). Cases with an empty alert id never reached a rule. |
| `showcase.csv` | The 12 hand-placed showcase alerts (S01-S12), the test questions they illustrate, and the expected legal citations at the alert's date, in two tiers (required / acceptable), reviewed by hand. |
| `facts.csv` | Per queue alert, the checkable facts a narrative may state (4,607 rows; kinds money, number, share, date, timestamp, text, set, empty). |
| `segments.csv` | Per customer, the behaviour segment and any case overrides used to generate it. |
| `manifest.json` | Version, seed, parameters, row counts, SHA-256 of every file, calibration, baseline and leakage results. |

## Queue composition

| | Crime | Review needed | Legitimate | Total |
|---|---|---|---|---|
| Queue 1 | 6 | 2 | 27 | 35 |
| Queue 2 | 3 | 1 | 11 | 15 |

"Review needed" means no laundering, but the KYC record must be corrected (PEP declaration
mismatches). Ranking is measured on crime against everything else; review-needed alerts are
scored on whether the analyzer proposes a KYC action.

## Baselines (on this version)

| Baseline | Queue 1 AUC | Queue 2 AUC | Crimes in top decile (pooled) |
|---|---|---|---|
| B0 rules only | 0.713 | 0.972 | 3 of 9 |
| B1 declared-field heuristic | 0.661 | 0.778 | 3 of 9 |

B0 orders by number of rules fired, then amount. B1 is a hand-written heuristic over declared
customer fields. An analyzer's ranking claim is only made if it beats both.

## Checks the build runs

Population (no customer version or account starts in the gap between the windows; every PEP
role is held by many people), background (balances never below the overdraft limit, ATM SEK
10,000 and Swish SEK 150,000 daily limits, channel mix of alerted customers within the SynthAML
calibration bands), alerts (exact queue composition, every case in its queue with its rules,
showcase rules and dates exact, S07 suppressed by its earlier alert), loader rules, leakage
(trivial classifier on IDs, row position and time of day within same-channel same-day groups:
AUC 0.534; counterparty first-seen AUC 0.493; counterparty reference-text AUC 0.52), and
byte-identical output for the same seed.

## Calibration

Transactions per alerted customer and the channel mix of alerted customers' history are checked
against summary figures from SynthAML (figshare collection 6504421, CC0); no SynthAML rows are
included. Quantities SynthAML does not cover (Swish, kronor, customer attributes) follow Swedish
typology reports summarised in the project's research notes.
