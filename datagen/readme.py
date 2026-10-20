"""Step 11: publication checks that can run automatically, the list of names left for the manual
register check, and data/synthetic/v1/README.md."""
import csv
import os
import re

import config as C
import names as N


def publication_checks(out_dir):
    errors = []
    with open(os.path.join(out_dir, "customers.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if not re.fullmatch(r"\d{3}", r["postal_area"]):
                errors.append(f"customer {r['customer_id']}: postal area '{r['postal_area']}' is not coarse")
    import pandas as pd
    atm = pd.read_parquet(os.path.join(out_dir, "transactions.parquet"), columns=["atm_postal_area"])["atm_postal_area"].dropna()
    if not atm.str.fullmatch(r"\d{3}").all():
        errors.append("transactions: ATM postal areas are not coarse")
    known_foreign = {n for v in N.BANKS_FOREIGN.values() for n, _ in v}
    with open(os.path.join(out_dir, "counterparties.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            b = r["bank"]
            if r["bank_country"] != "SE" and b not in known_foreign and not b.startswith("Card network acquirer"):
                errors.append(f"counterparty {r['counterparty_id']}: foreign institution '{b}' not in the fictional list")
            if r["bank_country"] == "SE" and b not in N.BANKS_SE and b != "Statens betalningssystem":
                errors.append(f"counterparty {r['counterparty_id']}: Swedish bank '{b}' not in the fictional list")
    return errors


def root_of(name):
    return next((r for r in N.COMPANY_ROOTS if any(w.startswith(r) for w in name.split())), "")


def names_to_check(W):
    """Every institution and company name in the published data, with what it is, for a lookup in
    Bolagsverket's company search. Company names share a root, so the check can also be done per root."""
    P = W.P
    rows = [["Fiktivbanken AB", "the bank", ""]]
    rows += [[b, "Swedish counterparty bank", ""] for b in N.BANKS_SE]
    rows += [[n, f"foreign bank or payment institution ({c})", ""] for v in N.BANKS_FOREIGN.values() for n, c in v]
    kinds = {
        "merchant": lambda cp: f"merchant: {cp.category}",
        "merchant_abroad": lambda cp: f"merchant abroad ({cp.bank_country}): {cp.category}",
        "biller": lambda cp: f"biller: {cp.category}",
        "employer": lambda cp: "employer",
        "business": lambda cp: "business partner (client or supplier)",
        "foreign_company": lambda cp: f"foreign company ({cp.bank_country})",
        "acquirer": lambda cp: "card acquirer",
    }
    company = []
    for idx in W.first_seen:
        cp = P.cps[idx]
        if cp.role in kinds:
            company.append([cp.name, kinds[cp.role](cp), root_of(cp.name)])
    for c in P.customers:
        if c.type == "business":
            company.append([c.name, f"Fiktivbanken business customer: {c.versions[0]['occupation']}", root_of(c.name)])
    return rows + sorted(company, key=lambda r: (r[2], r[0]))


TEMPLATE = """# Fiktivbanken synthetic AML dataset, {version}

**Everything in this dataset is fictional.** Fiktivbanken AB, its customers, their counterparties,
the other banks and payment institutions, the companies and the PEP list are invented. Any
resemblance to real persons or companies is unintended. The data was made by a script
(`datagen/build.py`, seed {seed}); no real customer data was used.

Licence: {licence}. Credit line: "{credit}".
{changes}
## What it is for

A fixed test set for the AML Prescreener: 50 raw monitoring alerts in two queues for an analyzer
to check, score and annotate, with a year of history per alert, and evaluation files to measure
ranking quality, narrative faithfulness and citation accuracy. It is a proof-of-concept test set,
not a simulation of a bank's alert volumes: the queues are enriched with cases on purpose.
The full specification is `docs/dataset-spec.md`.

| | |
|---|---|
| Customers | {customers} ({private} private persons incl. {sole} sole traders, {business} companies) |
| Transactions | {tx:,} in two windows, 2025-04-01 to 2026-04-10 06:00 and 2027-04-01 to 2028-04-10 06:00 |
| Queue 1 | {q1} open alerts at 06:00 on Fri 2026-04-10 (Swedish AML act applies) |
| Queue 2 | {q2} open alerts at 06:00 on Mon 2028-04-10 (EU AMLR applies from 2027-07-10) |
| Earlier alerts | {hist} in `alert_history.csv`, with their past outcome |
| Time zone | Europe/Stockholm; timestamps are ISO 8601 with offset |
| EUR/SEK | {eur} (fictional, fixed); other currencies at fixed fictional rates |

## Files the analyzer may read

| File | One row per | Notes |
|---|---|---|
| `customers.csv` | customer version | A new version starts at each KYC review or change. `valid_from` inclusive, `valid_to` exclusive (blank = open). Use the version in force at the alert's `raised_at`. Sole traders are natural persons (`type` private) with a business account. |
| `accounts.csv` | account | `opening_balance_sek` is the balance at 2025-04-01, or 0 for accounts opened later. |
| `counterparties.csv` | external party | `first_seen` is the first day the party appears in any transaction. `category` is the merchant or biller category (blank for others). Swish parties carry an opaque `swish_alias`. |
| `transactions.parquet` | transaction | Amounts are positive, two decimals, with `direction` in/out. `original_currency`/`original_amount` only for international payments and card purchases abroad. An own-account transfer appears twice (one row per account, `own_account_id` set). `balance_after_sek` is the account balance after the row. |
| `pep_list.csv` | list entry | Fictional PEPs, family members and close associates; `from`/`to` are the dates the entry applies. |
| `screening_hits.csv` | hit | Customers are screened at onboarding and at each KYC review (each version start). Hits with score below {floor} are not recorded. |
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
ds = Fiktivbanken("data/synthetic/{version}", queue=1)
for alert in ds.queue():
    ctx = ds.context(alert["alert_id"])   # customer, accounts, transactions, counterparties, ...
```

## Evaluation files (not for the analyzer)

| File | Content |
|---|---|
| `ground_truth.csv` | One row per injected case (case id, customer, type, label crime / legitimate / review needed, dates, transaction ids, queue alert id, history alert ids), plus one row per queue alert that came from background behaviour alone (`case_type` background, label legitimate). Cases with an empty alert id never reached a rule. |
| `showcase.csv` | The 12 hand-placed showcase alerts (S01-S12), the test questions they illustrate, and the expected legal citations at the alert's date, in two tiers (required / acceptable), reviewed by hand. |
| `facts.csv` | Per queue alert, the checkable facts a narrative may state ({facts:,} rows; kinds money, number, share, date, timestamp, text, set, empty). |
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
{baseline_rows}

B0 orders by number of rules fired, then amount. B1 is a hand-written heuristic over declared
customer fields. An analyzer's ranking claim is only made if it beats both.

## Checks the build runs

Population (no customer version or account starts in the gap between the windows; every PEP
role is held by many people), background (balances never below the overdraft limit, ATM SEK
{atm:,} and Swish SEK {swish:,} daily limits, channel mix of alerted customers within the SynthAML
calibration bands), alerts (exact queue composition, every case in its queue with its rules,
showcase rules and dates exact, S07 suppressed by its earlier alert), loader rules, leakage
(trivial classifier on IDs, row position and time of day within same-channel same-day groups:
AUC {clf}; counterparty first-seen AUC {fs}; counterparty reference-text AUC {txt}), and
byte-identical output for the same seed.

## Calibration

Transactions per alerted customer and the channel mix of alerted customers' history are checked
against summary figures from SynthAML (figshare collection 6504421, CC0); no SynthAML rows are
included. Quantities SynthAML does not cover (Swish, kronor, customer attributes) follow Swedish
typology reports summarised in the project's research notes.
"""


def write(out_dir, W, baselines, leakage):
    P = W.P
    q1 = sum(1 for a in W.alerts if a["queue"] == 1)
    q2 = sum(1 for a in W.alerts if a["queue"] == 2)
    rows = []
    for name, r in baselines.items():
        rows.append(f"| {name} | {r['queue 1']['auc']} | {r['queue 2']['auc']} | "
                    f"{r['pooled (within-queue rank)']['crimes_in_top_decile']} of 9 |")
    with open(os.path.join(out_dir, "facts.csv"), encoding="utf-8") as f:
        n_facts = sum(1 for _ in f) - 1
    text = TEMPLATE.format(
        changes="".join(f"\n## Changes in {v} ({d})\n\n{t}\n" for v, d, t in C.CHANGES),
        version=C.VERSION, seed=C.SEED, licence=C.LICENCE, credit=C.CREDIT_LINE,
        customers=len(P.customers), private=sum(1 for c in P.customers if c.type == "private"),
        sole=sum(1 for c in P.customers if c.segment == "sole_trader"),
        business=sum(1 for c in P.customers if c.type == "business"),
        tx=sum(len(v) for v in W.txs.values()), q1=q1, q2=q2, hist=sum(1 for a in W.alerts if a["queue"] is None),
        eur=f"{C.EUR_SEK:.2f}", floor=C.SCREEN_RECORD_FLOOR, facts=n_facts, baseline_rows="\n".join(rows),
        atm=C.ATM_DAILY_LIMIT, swish=C.SWISH_DAILY_LIMIT, clf=leakage["classifier_auc"],
        fs=leakage["counterparty_first_seen_auc"], txt=leakage["counterparty_reference_text_auc"])
    with open(os.path.join(out_dir, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    with open(os.path.join(C.HERE, "publication_names.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "what", "root", "bolagsverket_result"])
        w.writerows([r + [""] for r in names_to_check(W)])
