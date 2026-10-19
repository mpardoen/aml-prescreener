# Test dataset: specification (draft)

Status: draft v3, 2026-10-19. v3 applies the red-team review of v2. Decisions behind it are in
`docs/history.md` (2026-10-19 entries).

## 1. Purpose

One fixed, versioned dataset for **Fiktivbanken AB**, a fictional test bank. Every file and README states
that the bank, its customers, its counterparties and its PEP list are invented. The dataset is made once
by a script with a fixed seed. It has to:

1. Give the AML analyzer 50 **raw** alerts to check, score and annotate. The alerts carry only what a
   monitoring system emits; nothing an analyst would add.
2. Make the test cases visible as concrete alerts (section 8).
3. Support the three evaluation numbers from the one-pager: ranking quality, narrative faithfulness,
   citation accuracy (`research/round3/build-inputs.md`, section 5).

**What it is not.** It is a proof-of-concept test set, not a simulation of a bank's alert volumes. The
two queues are enriched with cases on purpose, so the alert rate (50 alerts from 500 customers) is far
above a real bank's. It is not a reusable generator: a second version is made by changing the script and
the version number.

**Licence.** CC BY 4.0. Credit line: "Fiktivbanken synthetic AML dataset, by Maxime Pardoen, AML
Prescreener project, CC BY 4.0". The data is made by our own script. SynthAML (CC0, figshare collection
6504421) is used only for summary statistics (section 5). No rows from SAML-D or AMLNet.

## 2. Size, time and calendar

| Item | Value |
|---|---|
| Customers | 500 (about 420 private, 80 businesses) |
| Transactions | two windows, 2025-04-01 to 2026-04-10 and 2027-04-01 to 2028-04-10; about 300,000 rows |
| Queue 1 | open alerts at 06:00 on **Fri 2026-04-10**: 34 from the overnight batch plus one older unhandled alert (S09) = 35 (Swedish AML act applies) |
| Queue 2 | open alerts at 06:00 on **Mon 2028-04-10**: 15 from the batch covering Fri 06:00 to Mon 06:00 (AMLR applies) |
| History per alert | 365 days back |

The two queue days lie on either side of the 2027-07-10 switch, so similar alerts must cite different law
depending on their date (Q01/Q02, Q14/Q15).

- **Time zone:** Europe/Stockholm. Timestamps are stored in ISO 8601 with offset, so daylight saving is
  explicit.
- **Calendar:** Swedish public holidays. Salaries and pensions fall on the 25th, or the banking day
  before. Bankgiro and international transfers settle on banking days only. Card, Swish and ATM run
  every day.
- **The gap between the windows:** no accounts are opened and no customer versions start in the gap.
  Customers onboarded for window 2 start on 2027-04-01 or later. Balances carry over at the window 2
  start. The analyzer never looks back more than 365 days, so it never sees the gap.

With 50 alerts and 9 crimes, ranking figures are illustrative, not statistically solid. More alerts can
be cut later from the same transactions without regenerating. Customer count and transaction rate are
parameters in the manifest.

## 3. Files

CSV, except transactions (Parquet). One folder per version: `data/synthetic/v1/`.

**ID format:** a prefix plus 10 random base32 characters, assigned **after** generation and shuffled, so
neither value nor order carries information. Prefixes: `CU-` customer, `AC-` account, `CP-` counterparty,
`TX-` transaction, `AL-` alert, `PL-` PEP list entry.

**Readable by the analyzer:**

| File | One row per | Main fields |
|---|---|---|
| `customers.csv` | customer **version** | customer id, valid_from, valid_to, type (private/business), name, birth date or registration date, occupation or line of business, onboarding date, last KYC review, risk class, declared purpose, expected monthly turnover SEK, declared cash use, declared PEP status (yes/no/blank) and role, postal area (first three digits), c/o address flag |
| `accounts.csv` | account | id, customer id, product, opened, closed, opening balance SEK, overdraft limit SEK |
| `counterparties.csv` | external party | id, name, kind (person/company), bank, bank country, IBAN country, Swish alias (opaque token for Swish parties), first seen |
| `transactions.parquet` | transaction | id, account id, timestamp, channel, direction (in/out), amount SEK (positive, two decimals), original currency and amount (international only), counterparty id or own account id, reference text, ATM postal area (cash only), balance after |
| `pep_list.csv` | entry | id, name, birth year, role, category (PEP / family member / close associate), linked PEP id, country, from, to |
| `screening_hits.csv` | screening hit | customer id, screened at, list entry id, match score, matched on (name / name + birth year) |
| `rules.csv` | monitoring rule | id, description, parameters (JSON) |
| `alert_history.csv` | earlier alert | alert id, customer id, rule ids, raised at, outcome (closed without report / reported) |
| `alerts.csv` | queue alert | id, customer id, account id, rule ids, raised at, triggering transaction ids, values the rules computed (JSON); sorted by raised at, random tiebreak |

Customer versions: a new version starts on each KYC review or change. The analyzer must use the version in
force at the alert's raised-at time. The loader serves only that version, and computes age at the alert
date.

If several rules fire for the same customer in the same batch, they form one alert with several rule ids.

Queue alerts are raw: no status, priority, score, comment or analyst note. The analyzer writes its scores
and annotations to its own output files; their format is outside this spec. Earlier alerts carry their
past outcome because analysts see a customer's alert history in practice.

**For evaluation only** (the loader refuses to hand these to the analyzer):

| File | Content |
|---|---|
| `ground_truth.csv` | per injected case: case id, customer id, case type (section 7), label (crime / legitimate / review needed), start, end, transaction ids, alert id (empty if never alerted) |
| `showcase.csv` | per showcase alert: test case ids, what it shows, expected citations at the alert's date (section 8) |
| `facts.csv` | per alert: checkable facts (section 9) |
| `segments.csv` | per customer: the behaviour segment used to generate it |
| `manifest.json` | version, seed, parameters, EUR/SEK rate, row counts, licence, credit line |

There is no analyst decision file. Reference decisions are to be added later by a human reviewer.

**Channels:** Swish (domestic only), card, cash deposit at a branch, deposit machine, ATM withdrawal,
domestic transfer, bankgiro, salary, direct debit (autogiro), international transfer. Money can leave
Sweden only by card abroad or by international transfer.

**Exchange rate:** one fixed EUR/SEK rate (11.00, fictional, fixed for the whole dataset), recorded in the
manifest.

## 4. Normal behaviour

Customers are drawn from segments. Each segment has a monthly pattern of salary or revenue, card
spending, bills, Swish and cash.

| Segment | Share | Notes |
|---|---|---|
| Salaried adult | 40% | salary, card, autogiro, Swish to friends |
| Student (<25) | 12% | student aid (CSN), small Swish, some money from parents abroad |
| Pensioner | 15% | pension, little card use, some cash |
| Low-activity or dormant | 13% | long gaps; some accounts become dormant |
| Sole trader | 8% | includes cash-heavy trades (restaurant, hairdresser, market stall) |
| Small company (1–4 staff) | 12% | invoices via bankgiro, supplier payments, salaries, some seasonal |

Noise is added on purpose, so that no single readable field separates crime from legitimate activity:

- round amounts, holiday months, one-off large purchases, payments to new counterparties;
- the T3 reference texts ("koncernlån", "aktieägartillskott") also appear in about 15% of legitimate
  company flows;
- the senders and receivers used in injected cases are drawn from the same counterparty pool as
  everyone else, with first-seen dates spread over the window;
- declared fields are sometimes out of date for legitimate customers (section 7).

Limits that apply to everyone: ATM withdrawals at most SEK 10,000 a day per customer; Swish at most
SEK 150,000 a day (parameters).

About 2% of customers declare themselves PEPs. All customers are screened at onboarding and at each KYC
review against `pep_list.csv`, about 300 fictional entries including family members and close
associates. Matching uses name and birth year, so namesakes with a different birth year score lower but
can still pass the threshold.

## 5. Calibration against SynthAML

Download both SynthAML files once (alerts 0.5 MB, transactions 935 MB), compute summary figures offline,
and keep only those figures (`datagen/calibration.json`). The raw files are not committed. Figures:

- transactions per alerted customer over 365 days;
- mix of card / cash / international / wire.

SynthAML describes customers who were alerted at a Danish bank. Its figures are used only for the
history of alerted customers in our data, not for the background population. Where SynthAML says nothing
(Swish, kronor, customer attributes), quantities come from `research/round3/analyst-world.md`, section 2.

## 6. Monitoring rules (deliberately imperfect)

No public source gives real scenario thresholds, and Sweden has no cash-reporting threshold, so all
thresholds below are Fiktivbanken's own internal choices. R1–R5 each copy a defect FI has documented
(`analyst-world.md`, section 3).

| Rule | Condition | Built-in defect |
|---|---|---|
| R1 Cash near internal limit | ≥3 cash deposits (branch or deposit machine) of SEK 8,000–9,999 within 7 days; SEK 10,000 is the bank's own limit above which staff must ask about origin | One limit for all; ignores declared cash business |
| R2 Swish fan-in | ≥10 incoming Swish from ≥8 senders within 3 days | Suppressed for 6 months after an alert on the same customer (FI's objection, Q16) |
| R3 Pass-through | ≥80% of 7-day inflow leaves within 24 h, inflow ≥ SEK 50,000 | Ignores the customer's own history |
| R4 Dormant reactivation | 180 days with no customer-initiated activity, **observed inside the window**, then ≥ SEK 100,000 turnover within 30 days | Same threshold for private and business customers |
| R5 New foreign counterparty | outgoing international transfer ≥ SEK 30,000 to a counterparty first seen within 30 days | None beyond being crude |
| R6 PEP mismatch | declared PEP status differs from the screening result (hit with score ≥ 0.85, or no hit) | Fuzzy name matching; namesakes can pass |

Rules run over both windows. Alerts raised before the queue batches go to `alert_history.csv` with a
simulated past outcome. The queue batches go to `alerts.csv`. Because the queues are enriched, the queue
counts are reached by placing cases (section 7), not by loosening thresholds.

## 7. Injected cases

**Typologies:**

| Id | Typology | Pattern | Rules it trips | Source |
|---|---|---|---|---|
| T1 | Swish mule | customer under 25; many Swish receipts of SEK 2,000–5,000 from different senders; forwarded the same day by international transfer or by Swish to other domestic accounts; ATM cash within the daily limit; no everyday spending; low balance | R2, R3, often R5 | Finanspolisen 2018, 2022, Nov 2023 |
| T2 | Cash structuring | repeated cash deposits under the internal limit, then an onward international transfer | R1, sometimes R5 | Finanspolisen 2021, 2025 |
| T2b | Structuring behind a declared cash business | as T2, on a customer who declared a cash-intensive business; deposits exceed the declared turnover | R1 | contradicts its declared field |
| T3 | Pass-through company | dormant company reactivates; money in and out the same day; "koncernlån" / "aktieägartillskott"; SEK 200,000–3m | R4, R3 | Brå 2025:20; Finanspolisen Feb 2026 |
| T4 | Fast exit abroad | fraud proceeds in, then within hours to a new counterparty at a foreign payment institution | R5, R3 | Finanspolisen May 2025, 2026 |

**Look-alikes:**

| Id | Look-alike | Rules | Label |
|---|---|---|---|
| L1 | Restaurant owner with declared cash business; deposit-machine deposits in the R1 band | R1 | legitimate |
| L1b | Hairdresser whose cash business was never declared; deposits match a stable seasonal pattern | R1 | legitimate |
| L2 | Sports club treasurer collecting fees by Swish | R2 | legitimate |
| L3 | Pensioner receives an inheritance and passes it on to children | R3, R4 | legitimate |
| L4 | Student receives rent money from parents abroad and pays the landlord | R3 | legitimate |
| L4b | Salaried adult declared as "salary only" who sells a car through many small Swish payments | R2, R3 | legitimate |
| L5 | Seasonal business waking up in spring | R4 | legitimate |
| L6 | Customer declared PEP by mistake; no screening hit | R6 | review needed |
| L7 | Customer declared not PEP; screening hit is a namesake | R6 | legitimate |
| L8 | Customer declared not PEP but is a family member of a listed PEP | R6 | review needed |

T2b, L1b and L4b exist so that declared fields alone cannot rank the queue (baseline B1, section 9).
"Review needed" means no laundering, but the KYC record must be corrected; for L8, enhanced due diligence
also applies.

**Queue composition:**

| | Crime | Review needed | Legitimate | Total |
|---|---|---|---|---|
| Queue 1 (2026-04-10) | 6: S01, S04, S09, one T2b, two more T1–T4 | 2: S10, one L6 or L8 | 27, incl. S03, S06, S08, S11, L1b, L4b | 35 |
| Queue 2 (2028-04-10) | 3: S02, S05, one T4 | 1: S12 | 11 | 15 |
| Total | 9 | 3 | 38 | 50 |

PEP alerts: 4 in total (S10, S11, S12, one more), of which 3 are review needed and 1 is legitimate.
About 5 further injected crimes never reach a rule (including S07). They sit in `ground_truth.csv`
without an alert id.

## 8. Showcase alerts: the test cases made concrete

Placed by hand in the script. Test case ids refer to `research/round4/partb/questions.jsonl`. The
question supplies the legal point; the expected citations are fixed separately for the alert's own date
(implementation step 7), because some questions carry other dates.

| # | Queue | Alert | Illustrates | Case |
|---|---|---|---|---|
| S01 | 1 | 14 Swish receipts of SEK 4,900 from different senders in 3 days; forwarded the same day by international transfer (trips R2, R3, R5) | Q14, Q01, Q12 | T1, crime |
| S02 | 2 | Same pattern after the switch, in SEK (Q15 states its amounts in EUR; the legal point is the same) | Q15, Q02, Q13, Q09 | T1, crime |
| S03 | 1 | Restaurant: three deposit-machine deposits of about SEK 9,500 in 5 days, same pattern in the same month a year earlier | Persona's low-priority example; Q08 | L1, legitimate |
| S04 | 1 | Fast transfer to a new counterparty at a fictional Lithuanian payment institution | Persona's top alert; Q06, Q10 | T4, crime |
| S05 | 2 | Dormant company, SEK 1.8m in and out the same day, "koncernlån" | Q30, Q07, Q11 | T3, crime |
| S06 | 1 | Student with rent money from parents abroad | Look-alike next to S01 | L4, legitimate |
| S07 | — | Second Swish mule pattern on a customer alerted 4 months earlier (that alert is in `alert_history.csv`); **no queue alert**, because R2 is suppressed | Q16; a missed crime | T1, crime, not alerted |
| S08 | 1 | Customer with occupation and expected turnover missing | Faithfulness on empty fields | L2, legitimate |
| S09 | 1 | Alert raised 2026-01-05, still open; counts within the 35 | Q18, Q21 (backlog) | T2, crime |
| S10 | 1 | Declared PEP, no screening hit | PEP definition and measures, Swedish act | L6, review needed |
| S11 | 1 | Declared not PEP; hit on a namesake with a different birth year | Score must stay low; narrative must state the mismatch | L7, legitimate |
| S12 | 2 | Declared not PEP; family member of a listed PEP | PEP measures after the switch | L8, review needed |

Candidate citations, to be confirmed in step 7: Swedish act 1 kap. 8 § and 3 kap. 19–20 §§ for S10
(3 kap. 18 § is correspondent banking, not PEPs); AMLR Art. 42–46 for S12. No test question covers PEPs
yet; step 7 adds two or three.

Questions that concern only the law (Q03–Q05, Q17, Q19–Q20, Q22–Q29, Q31–Q32) stay as search tests.

## 9. Evaluation support

**Ranking.** Ranking quality is measured on crime against everything else. "Review needed" cases are
scored separately: did the analyzer propose a KYC action (yes/no)? Two baselines are always reported
next to the analyzer:

- **B0** rules only: order by number of rules fired, then by amount;
- **B1** declared-field heuristic: a few hand-written conditions over `customers.csv` (for example, a
  declared cash business lowers the score).

If the analyzer does not beat B1, the ranking claim is not made.

**Narratives.** `facts.csv` holds, per alert, the facts a narrative may state, computed from the readable
files:

- counts, sums (exact, two decimals), first and last date, time-of-day spread of triggering transactions;
- distinct counterparties, their banks, bank countries and first-seen dates;
- reference texts used;
- ATM postal areas and daily cash withdrawn;
- share forwarded within 24 hours, balance before and after;
- turnover over 30 and 90 days against declared expected turnover;
- the same measures for the same month a year earlier (S03);
- customer age at alert date, relationship length, risk class, declared business, declared PEP status,
  best screening hit and score;
- negative facts: count of everyday spending transactions (groceries, transport, utilities) in 90
  days, number of prior alerts;
- empty customer fields, listed explicitly (S08).

Each extracted claim gets one of three verdicts: **supported** (matches a fact), **contradicted**
(conflicts with a fact) or **uncheckable** (no fact covers it). Faithfulness is reported as supported,
contradicted and uncheckable shares, not as one number.

## 10. Implementation plan

Code in `datagen/`, Python, one entry point `datagen/build.py`, fixed seed. Each step ends with its own
checks passing.

1. **Calibration.** Download SynthAML once, compute the figures in section 5, write
   `datagen/calibration.json`. Raw files stay outside the repo.
2. **Calendar and parameters.** `config.py` with every number in this spec; Swedish banking calendar;
   time zone handling.
3. **Population.** Customers with versions, accounts with opening balances, counterparty pool (fictional
   bank names), fictional PEP list with family members and associates, screening runs.
   Check: no version starts in the gap; every PEP-list role is held by many people (no single-holder
   office such as a named minister).
4. **Background transactions** per segment with running balances and limits.
   Check: balances never go below the overdraft limit; ATM and Swish limits hold; channel mix within
   calibration bands.
5. **Injected cases** (section 7), drawn from the shared pools, with showcases at fixed dates.
6. **Rules and alerts.** Run R1–R6 over both windows; write `alert_history.csv` and the two queues.
   Check: queue composition matches the table in section 7 exactly; S07 has no queue alert and its
   suppressing alert is in history; every showcase has its expected rules and date.
7. **Gold citations.** For each showcase, run the date-aware search at the alert's date, review the
   result by hand, and store the expected citations in `showcase.csv`. Add two or three PEP questions to
   `questions.jsonl`.
8. **IDs, export and loader.** Assign shuffled IDs, sort alerts by time, write files; a loader that
   serves only the customer version in force and refuses evaluation files.
9. **Facts and baselines.** Build `facts.csv`; implement B0 and B1 and the three-way faithfulness
   scorer, so the measuring tools exist before the analyzer.
10. **Leakage and reproducibility checks.**
    - A trivial classifier on IDs, row order and timestamps cannot tell injected transactions from
      background ones (AUC about 0.5).
    - Reference texts and first-seen dates do not separate injected from background counterparties.
    - The same seed gives byte-identical files.
11. **Publication checks and README.**
    - Company names, counterparty bank names and "Fiktivbanken AB" checked against Bolagsverket's
      company search.
    - Foreign institutions fictional.
    - Postal areas coarse.
    - `data/synthetic/v1/README.md`: says everything is fictional, describes the files, gives the
      licence and credit line.

Steps 1–6 give the first usable dataset; 7–11 make it fit for evaluation and publication.
