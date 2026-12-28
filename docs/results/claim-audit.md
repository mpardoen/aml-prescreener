# Claim audit of `full-v1` (task C1)

Input: the cached claim extractions (`claims-v2`) of the three `full-v1` repeats, 5,487 claims in all. Facts: `data/synthetic/v1.3/facts.csv`. Scorer as of `datagen/scoring.py` at commit `400e0b0`. Nothing was changed in the code or the data.

**Who classified:** the causes below were assigned by Claude (the model working in this session), reading each quote against the evidence pack stored in the run file and against `facts.csv`. They have not yet had a second read by a person. Where a claim is true only in a loose sense, the table says so.

## Result

| Verdict in `score_runs` | Claims | Share of all claims |
|---|---|---|
| Supported | 4,572 | 83.3% |
| Contradicted | 255 | 4.6% |
| Uncheckable | 660 | 12.0% |

### Contradicted claims (all 255, by cause)

| Cause | Claims | Share of the 255 | Share of all claims |
|---|---|---|---|
| drafter error | 28 | 11% | 0.5% |
| extractor mapping | 198 | 78% | 3.6% |
| scorer format | 28 | 11% | 0.5% |
| fact missing | 0 | 0% | 0.0% |
| not a data claim | 1 | 0% | 0.0% |

**The drafter-error rate is 28 of 5,487 claims (0.51%), not the 4.6% the report shows.** The other 227 contradicted claims are true statements that the extractor mapped to the wrong fact or the scorer compared too strictly. This reading is only about claims that were *contradicted*; a claim that is wrong but happens to match a fact name wrongly mapped as supported would not show up here (not audited), and the 660 uncheckable claims could hide errors (sample below).

Drafter errors per repeat: full-v1-r1 9, full-v1-r2 12, full-v1-r3 7.

### Where they come from

| Fact | Total | drafter error | extractor mapping | scorer format | not a data claim |
|---|---|---|---|---|---|
| `trigger.*` | 151 | 4 | 138 | 9 | 0 |
| `balance.before_trigger_sek` | 32 | 22 | 10 | 0 | 0 |
| `counterparty.*.first_seen` | 19 | 0 | 13 | 6 | 0 |
| `turnover.in_30d_vs_declared` | 13 | 0 | 10 | 2 | 1 |
| `customer.declared_cash_use` | 11 | 0 | 11 | 0 | 0 |
| `prev_year_month.window` | 5 | 0 | 0 | 5 | 0 |
| `cash.atm_withdrawals_30d` | 3 | 0 | 3 | 0 | 0 |
| `customer.birth_date` | 3 | 0 | 0 | 3 | 0 |
| `balance.after_trigger_sek` | 2 | 0 | 2 | 0 | 0 |
| `customer.declared_pep` | 2 | 0 | 2 | 0 | 0 |
| `screening.best_matched_on` | 2 | 1 | 1 | 0 | 0 |
| `turnover.out_30d_sek` | 2 | 0 | 2 | 0 | 0 |
| `alert.raised_at` | 1 | 0 | 1 | 0 | 0 |
| `cash.atm_max_daily_30d_sek` | 1 | 0 | 1 | 0 | 0 |
| `customer.empty_fields` | 1 | 0 | 1 | 0 | 0 |
| `customer.name` | 1 | 0 | 0 | 1 | 0 |
| `customer.relationship_years` | 1 | 0 | 0 | 1 | 0 |
| `flow.forwarded_within_24h_share` | 1 | 1 | 0 | 0 | 0 |
| `negative.household_bills_90d` | 1 | 0 | 1 | 0 | 0 |
| `rule.R1.window_days` | 1 | 0 | 1 | 0 | 0 |
| `screening.best_screened_at` | 1 | 0 | 0 | 1 | 0 |
| `turnover.in_30d_sek` | 1 | 0 | 1 | 0 | 0 |

## Findings

1. **Scope of the `trigger.*` facts (about 138 claims).** `facts.csv` states `trigger.*` over *all* transactions attached to the alert. For the high-value alerts this set holds more than the cluster the narrative describes: an unrelated pension credit on 2028-03-24, a small ATM withdrawal two days later, earlier small Swish payments. The narrative is right about the cluster ("on 2028-04-07 the account received SEK 574,000.00") and the scorer compares it with the whole set (first date 2028-03-24, sum SEK 585,494.95). Counts of "11 Swish payments from 9 senders" are the rule's own values (`values computed by the rule`), which also differ from the whole set (13 incoming, 11 distinct senders). Fix: a fact set for the rule-computed values (dataset change), and claims-v3 telling the extractor that `trigger.*` covers every transaction on the alert.
2. **Balance before the deposits (22 drafter errors).** In 22 claims the narrative says the balance "rose from SEK X" where X is the balance *after* the first deposit (the first row of the evidence table's "balance after" column), so the rise is understated by the first deposit. Example: AL-25VSGIENG2, deposits SEK 9,620 + 9,460 + 9,620; the narrative says the balance rose from 58,978.38 to 72,656.44; the balance before the first deposit was 49,358.38. All three repeats make this error on this alert. This is the one systematic drafter error found, and a scorer fix cannot remove it. Candidate for phase G: show "balance before the first triggering transaction" explicitly in the evidence pack.
3. **"No" written as empty (13 claims).** For `customer.declared_cash_use` and `declared_pep` the extractor gave an empty value for "no cash use declared" because its instruction says an empty value means a missing field. Claims-v3 should say that the value is `yes` or `no`.
4. **Wording the scorer does not fold (28 claims):** year only for a date (10: first seen, birth date, screening date), a month in words for `2025-04` (5), "deposit machines" for `deposit_machine`, a reference without its diacritic ("Insattning") or shortened ("Faktura"), "about 19 times" for 19.69, `Nystrom` for `Nyström`.
5. **Turnover against declared (13 claims: 10 mapped to the wrong fact, 2 tolerance, 1 qualitative).** The narrative divides the rule's 30-day turnover (inflow plus outflow) by the declared figure ("about 2.9 times"); the fact is the inflow only. True, but no fact states it.
6. **Other drafter errors (6):** a count that is wrong against both the rule values and the table (10 senders for 9; 12 senders for 10; five counterparties for four), "surname and birth year" where the pack says "name + birth year", and "no quick onward transfer" where the data shows 17.8% forwarded within 24 hours (AL-6PL2EPDHUF; the pack for that rule does not show the figure, so the narrative claims something the pack does not support).

## Uncheckable claims: a sample of 100 (seed 20261211)

All 660 uncheckable claims have the fact `none`: the extractor found no fact that states the same thing.

| Cause | In the sample |
|---|---|
| fact missing | 96 |
| extractor mapping | 2 |
| not a data claim | 2 |

Of the 100, 88 have their value in the evidence pack, so they are true to what the drafter was shown (a small count such as 0 or 3 can match by chance, so this is a weak test for those). The other 12 are derived figures (an average, a ratio, a duration between two transactions, a net inflow) or statements about what the record lacks; none was verified to be wrong, none was verified to be right. So the 12% uncheckable share is mostly facts the dataset does not carry (90-day counts of ATM withdrawals and salary payments, single transaction amounts, balances after a particular transaction, earlier-transaction aggregates, account and screening ids), not statements without support. One cause is not a fact gap: "no card purchases" and the queue date map to facts that exist.

## Proposed work for C2 (not started)

- Claims-v3: fact descriptions for the confusable facts (`trigger.*` covers every transaction on the alert; `declared_*` is `yes` or `no`; `days_spanned` counts calendar days inclusive; `turnover.in_30d_vs_declared` is inflow only and a ratio, 1.22 = 122%).
- Scorer: fold diacritics; accept year-only or month-in-words for a date or month; accept plural and underscore variants; let a shortened reference or a subset of a set match when it matches something; a larger tolerance for "about" on a ratio; add `SCORER_VERSION`. Each relaxation gets a case that must still fail.
- Dataset v1.4 (needs your decision): add rule-computed values (R2 receipts and senders, R4 turnover) and a total-turnover ratio as facts, so the true statements in finding 1 and 5 can be checked instead of mis-scored. Without it, those claims stay contradicted or uncheckable after claims-v3.
- Not for C2: the balance error (finding 2) and the six other drafter errors; they belong to phase G and stay unfixed while the freeze holds.

## Full table: contradicted claims

Alert short ids are the first six characters after `AL-`. `r1`-`r3` are the repeats.

| # | Run | Alert | Fact | Claim | Data | Cause | Note | Quote |
|---|---|---|---|---|---|---|---|---|
| 0 | r3 | G4TUI2 | `alert.raised_at` | 2026-04-09 | 2026-04-10T06:00:00+02:00 | extractor mapping | date the rules fired (activity day), not the alert raise time | Rule R2 (Swish fan-in) and rule R3 (pass-through) fired on 2026-04-09 |
| 1 | r1 | B62SSV | `balance.after_trigger_sek` | 121873.87 | 120773.87 | extractor mapping | balance after the cluster; fact is after the last triggering transaction | to SEK 121,873.87 |
| 2 | r3 | QQ6MHB | `balance.after_trigger_sek` | 9182.80 | 8830.98 | extractor mapping | balance after the cluster; fact is after the last triggering transaction | leaving SEK 9,182.80 |
| 3 | r1 | 25VSGI | `balance.before_trigger_sek` | 58978.38 | 49358.38 | drafter error | balance after the first deposit given as the balance before | the balance rose from SEK 58,978.38 |
| 4 | r2 | 25VSGI | `balance.before_trigger_sek` | 58978.38 | 49358.38 | drafter error | balance after the first deposit given as the balance before | rose from SEK 58,978.38 |
| 5 | r3 | 25VSGI | `balance.before_trigger_sek` | 58978.38 | 49358.38 | drafter error | balance after the first deposit given as the balance before | the balance rose from SEK 58,978.38 |
| 6 | r2 | 3IZ7PJ | `balance.before_trigger_sek` | 61430.14 | 60830.14 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 61 430.14 |
| 7 | r3 | 3IZ7PJ | `balance.before_trigger_sek` | 61430.14 | 60830.14 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 61430.14 |
| 8 | r2 | 4VUPWT | `balance.before_trigger_sek` | 177799.34 | 124499.34 | extractor mapping | balance after the first cluster transaction; fact is before the first triggering transaction | the balance fell from SEK 177 799.34 to SEK 128 799.34 |
| 9 | r1 | 6PL2EP | `balance.before_trigger_sek` | 171753.92 | 162133.92 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 171,753.92 |
| 10 | r1 | B62SSV | `balance.before_trigger_sek` | 655873.87 | 73670.52 | extractor mapping | balance after the first cluster transaction; fact is before the first triggering transaction | The balance fell from SEK 655,873.87 |
| 11 | r2 | B62SSV | `balance.before_trigger_sek` | 655873.87 | 73670.52 | extractor mapping | balance after the first cluster transaction; fact is before the first triggering transaction | The balance fell from SEK 655,873.87 |
| 12 | r3 | B62SSV | `balance.before_trigger_sek` | 655873.87 | 73670.52 | extractor mapping | balance after the first cluster transaction; fact is before the first triggering transaction | fell from SEK 655,873.87 |
| 13 | r1 | C4QJTL | `balance.before_trigger_sek` | 268169.79 | 267369.79 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 268 169.79 |
| 14 | r3 | C4QJTL | `balance.before_trigger_sek` | 268169.79 | 267369.79 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 268 169.79 |
| 15 | r2 | F56N2B | `balance.before_trigger_sek` | 731417.11 | 639355.83 | extractor mapping | balance after the first cluster transaction; fact is before the first triggering transaction | SEK 731 417.11 before the first outgoing payment |
| 16 | r1 | FZU6YD | `balance.before_trigger_sek` | 2507.81 | 1307.81 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 2 507.81 |
| 17 | r1 | G4TUI2 | `balance.before_trigger_sek` | 133628.02 | 46185.09 | extractor mapping | balance after the first cluster transaction; fact is before the first triggering transaction | from SEK 133,628.02 |
| 18 | r3 | I2B2Z7 | `balance.before_trigger_sek` | 92926.99 | 42639.88 | extractor mapping | balance after the first cluster transaction; fact is before the first triggering transaction | The balance fell from SEK 92 926.99 |
| 19 | r1 | IVRKA7 | `balance.before_trigger_sek` | 24725.71 | 15225.71 | drafter error | balance after the first deposit given as the balance before | the balance rose from SEK 24,725.71 |
| 20 | r1 | KYAIB4 | `balance.before_trigger_sek` | 23719.86 | 14419.86 | drafter error | balance after the first deposit given as the balance before | The balance after the deposits rose from SEK 23,719.86 |
| 21 | r2 | KYAIB4 | `balance.before_trigger_sek` | 23719.86 | 14419.86 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 23,719.86 |
| 22 | r1 | LG2NVL | `balance.before_trigger_sek` | 133900.65 | 124500.65 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 133,900.65 |
| 23 | r2 | LG2NVL | `balance.before_trigger_sek` | 133900.65 | 124500.65 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 133,900.65 |
| 24 | r1 | MAXVJE | `balance.before_trigger_sek` | 9549.39 | 2162.17 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 9,549.39 to 90,549.39. |
| 25 | r3 | MAXVJE | `balance.before_trigger_sek` | 549.39 | 2162.17 | extractor mapping | balance before the first cluster transaction; fact is before the first triggering transaction | rose from SEK 549.39 |
| 26 | r2 | MHLKY4 | `balance.before_trigger_sek` | 151429.38 | 150629.38 | drafter error | balance after the first deposit given as the balance before | the balance rose from SEK 151 429.38 to SEK 164 004.38 |
| 27 | r1 | N2B6B4 | `balance.before_trigger_sek` | 804774.45 | 122315.75 | extractor mapping | balance after the first cluster transaction; fact is before the first triggering transaction | The balance fell from SEK 804,774.45 |
| 28 | r3 | N2B6B4 | `balance.before_trigger_sek` | 804774.45 | 122315.75 | extractor mapping | balance after the first cluster transaction; fact is before the first triggering transaction | the balance fell from SEK 804,774.45 |
| 29 | r3 | ODN5JY | `balance.before_trigger_sek` | 130032.51 | 120482.51 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 130,032.51 to SEK 142,135.09 across the three deposits. |
| 30 | r2 | OHWROI | `balance.before_trigger_sek` | 103613.27 | 94043.27 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 103,613.27 |
| 31 | r3 | OHWROI | `balance.before_trigger_sek` | 103613.27 | 94043.27 | drafter error | balance after the first deposit given as the balance before | the balance rose from SEK 103 613.27 |
| 32 | r1 | U46FWX | `balance.before_trigger_sek` | 325999.34 | 324799.34 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 325,999.34 |
| 33 | r2 | U46FWX | `balance.before_trigger_sek` | 325999.34 | 324799.34 | drafter error | balance after the first deposit given as the balance before | The balance rose from SEK 325 999.34 |
| 34 | r3 | WJ7I7L | `balance.before_trigger_sek` | 66242.98 | 56792.98 | drafter error | balance after the first deposit given as the balance before | The balance after the deposits rose from SEK 66,242.98 |
| 35 | r2 | 5E4NMO | `cash.atm_max_daily_30d_sek` | 1200.00 | 0.00 | extractor mapping | 90-day ATM figure mapped to the 30-day fact | one ATM withdrawal of SEK 1200.00 |
| 36 | r2 | 5E4NMO | `cash.atm_withdrawals_30d` | 1 | 0 | extractor mapping | 90-day ATM figure mapped to the 30-day fact | one ATM withdrawal of SEK 1200.00 |
| 37 | r3 | 5E4NMO | `cash.atm_withdrawals_30d` | none | 0 | extractor mapping | 90-day ATM figure mapped to the 30-day fact | one ATM withdrawal of SEK 1 200.00 |
| 38 | r1 | PGYE35 | `cash.atm_withdrawals_30d` | 4 | 1 | extractor mapping | 90-day ATM figure mapped to the 30-day fact | 4 ATM withdrawals totalling SEK 5200.00 |
| 39 | r1 | 2JVQHJ | `cp.CP-4Y3YZJDP4G.first_seen` | 2025 | 2025-04-04 | scorer format | year only against a full date | both are recorded as first seen in 2025 |
| 40 | r3 | TGOMQC | `cp.CP-AIQ55MAKMW.first_seen` | 2027-04-19 | 2025-04-29 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | has paid SEK 15,033.35 in five earlier transfers since 2027-04-19 |
| 41 | r2 | F56N2B | `cp.CP-BO35GYZJRH.first_seen` | 2025-05-15 | 2025-04-14 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | Xorvafo Bilverkstad AB (11 since 2025-05-15) |
| 42 | r2 | I2B2Z7 | `cp.CP-DGYXUGLUKC.first_seen` | 2025 | 2025-04-05 | scorer format | year only against a full date | Aisha Claesson and Oskar Blomqvist since 2025 |
| 43 | r3 | C4QJTL | `cp.CP-EB4IZXPYP7.first_seen` | 2025-04-29 | 2025-04-03 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | Viktor Blomqvist: 3 payments in (SEK 1 257.00) and 8 out (SEK 3 211.00) since 2025-04-29 |
| 44 | r2 | F56N2B | `cp.CP-FSZLBMTFWB.first_seen` | 2025-06-23 | 2025-04-01 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | Wobbex Transport AB paid 6 times since 2025-06-23 |
| 45 | r3 | F56N2B | `cp.CP-FSZLBMTFWB.first_seen` | 2025-06-23 | 2025-04-01 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | Wobbex Transport AB has paid six invoices since 2025-06-23 |
| 46 | r3 | QQ6MHB | `cp.CP-GT4X7U3SNY.first_seen` | 2025 | 2025-04-01 | scorer format | year only against a full date | Xambemo Livs and Wyrkora Gym have history since 2025 |
| 47 | r1 | 2JVQHJ | `cp.CP-NXCSUQODLO.first_seen` | 2025 | 2025-04-02 | scorer format | year only against a full date | both are recorded as first seen in 2025 |
| 48 | r1 | 7SXNZM | `cp.CP-QPVMA4HL6Y.first_seen` | 2027-04-23 | 2025-04-01 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | Zelkex Design AB was paid four times, SEK 50,764.33, between 2027-04-23 and 2027-09-14 |
| 49 | r2 | I2B2Z7 | `cp.CP-RI7IHYMHK6.first_seen` | 2025 | 2025-04-04 | scorer format | year only against a full date | Aisha Claesson and Oskar Blomqvist since 2025 |
| 50 | r3 | UVDHVZ | `cp.CP-SQPBSFC3MU.first_seen` | 2025-04-11 | 2025-04-01 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | since 2025-04-11 |
| 51 | r3 | QQ6MHB | `cp.CP-VWWDMO7EDR.first_seen` | 2025 | 2025-04-01 | scorer format | year only against a full date | Xambemo Livs and Wyrkora Gym have history since 2025 |
| 52 | r2 | F56N2B | `cp.CP-Y4NYJX5QI5.first_seen` | 2025-04-10 | 2025-04-08 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | Xorvumba Bilverkstad AB (14 outgoing since 2025-04-10) |
| 53 | r3 | F56N2B | `cp.CP-Y4NYJX5QI5.first_seen` | 2025-04-10 | 2025-04-08 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | 14 outgoing payments since 2025-04-10 |
| 54 | r1 | I2B2Z7 | `cp.CP-YIQJSK6BOD.first_seen` | 2025-04-11 | 2025-04-02 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | since 2025-04-11 |
| 55 | r2 | I2B2Z7 | `cp.CP-YIQJSK6BOD.first_seen` | 2025-04-11 | 2025-04-02 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | Elias Jakobsson: 12 payments in and 9 out since 2025-04-11 |
| 56 | r1 | 7SXNZM | `cp.CP-YXKGZFAD6C.first_seen` | 2027-04-15 | 2025-04-15 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | Wobbora El AB paid seven times, SEK 96,242.03, between 2027-04-15 and 2027-09-17 |
| 57 | r2 | F56N2B | `cp.CP-YZIZMICQQH.first_seen` | 2025-05-13 | 2025-04-10 | extractor mapping | start of earlier transactions with the counterparty, not the first-seen date | Wyrkex Bygg AB (14 since 2025-05-13) |
| 58 | r1 | MAXVJE | `customer.birth_date` | 1973 | 1973-08-21 | scorer format | year only against a full date | born 1973 |
| 59 | r3 | MAXVJE | `customer.birth_date` | 1973 | 1973-08-21 | scorer format | year only against a full date | born 1973 |
| 60 | r3 | OFWNMS | `customer.birth_date` | 1966 | 1966-07-31 | scorer format | year only against a full date | born 1966 |
| 61 | r3 | 4VUPWT | `customer.declared_cash_use` |  | no | extractor mapping | "no" given as empty or "none" by the extractor | no declared cash use |
| 62 | r3 | 5E4NMO | `customer.declared_cash_use` | none | no | extractor mapping | "no" given as empty or "none" by the extractor | no declared cash use |
| 63 | r1 | F56N2B | `customer.declared_cash_use` | none | no | extractor mapping | "no" given as empty or "none" by the extractor | no cash use declared |
| 64 | r3 | FRSFBE | `customer.declared_cash_use` |  | no | extractor mapping | "no" given as empty or "none" by the extractor | no cash use declared |
| 65 | r1 | GSWF2Y | `customer.declared_cash_use` | none | no | extractor mapping | "no" given as empty or "none" by the extractor | no declared cash use |
| 66 | r1 | I2B2Z7 | `customer.declared_cash_use` |  | no | extractor mapping | "no" given as empty or "none" by the extractor | no cash use declared |
| 67 | r2 | I2B2Z7 | `customer.declared_cash_use` |  | no | extractor mapping | "no" given as empty or "none" by the extractor | no declared cash use |
| 68 | r2 | MAXVJE | `customer.declared_cash_use` |  | no | extractor mapping | "no" given as empty or "none" by the extractor | no cash use declared |
| 69 | r3 | N2B6B4 | `customer.declared_cash_use` |  | no | extractor mapping | "no" given as empty or "none" by the extractor | no declared cash use |
| 70 | r2 | QQ6MHB | `customer.declared_cash_use` | none | no | extractor mapping | "no" given as empty or "none" by the extractor | no declared cash use |
| 71 | r1 | V7CKGV | `customer.declared_cash_use` |  | no | extractor mapping | "no" given as empty or "none" by the extractor | No cash use declared |
| 72 | r1 | I2B2Z7 | `customer.declared_pep` |  | no | extractor mapping | "no" given as empty or "none" by the extractor | no PEP declaration |
| 73 | r3 | OHWROI | `customer.declared_pep` |  | no | extractor mapping | "no" given as empty or "none" by the extractor | No PEP declaration |
| 74 | r1 | OFWNMS | `customer.empty_fields` | declared_pep_role |  | extractor mapping | fact lists required fields that are empty; the narrative says an optional field is empty | except declared_pep_role, which is empty |
| 75 | r3 | F3LV7Z | `customer.name` | Petra Nystrom | Petra Nyström | scorer format | diacritic dropped | Petra Nystrom |
| 76 | r1 | WJ7I7L | `customer.relationship_years` | 13 | 13.86 | scorer format | 13 for 13.86 years, rounding down | a 13-year relationship |
| 77 | r2 | 6PL2EP | `flow.forwarded_within_24h_share` | 0 | 0.1779 | drafter error | "no quick onward transfer" not shown in the evidence; 17.8% was forwarded within 24 h | no quick onward transfer |
| 78 | r2 | V7CKGV | `negative.household_bills_90d` | 12 | 9 | extractor mapping | all autogiro payments mapped to the household-bills fact | 12 autogiro payments in the last 90 days |
| 79 | r1 | 4LKC34 | `prev_year_month.window` | same month a year earlier | 2027-04 | scorer format | phrase for a month against a YYYY-MM value | In the same month a year earlier |
| 80 | r3 | I2B2Z7 | `prev_year_month.window` | same month a year earlier | 2025-04 | scorer format | phrase for a month against a YYYY-MM value | In the same month a year earlier |
| 81 | r2 | IVRKA7 | `prev_year_month.window` | April 2025 | 2025-04 | scorer format | phrase for a month against a YYYY-MM value | In April 2025 there were 4 transactions |
| 82 | r2 | WJ7I7L | `prev_year_month.window` | same month last year | 2027-04 | scorer format | phrase for a month against a YYYY-MM value | In the same month last year |
| 83 | r2 | YSCRM2 | `prev_year_month.window` | April 2025 | 2025-04 | scorer format | phrase for a month against a YYYY-MM value | April 2025 had only 2 transactions |
| 84 | r1 | ODN5JY | `rule.R1.window_days` | 6 | 7 | extractor mapping | span of the deposits, fact is the rule window | within 6 days |
| 85 | r3 | FZU6YD | `screening.best_matched_on` | surname and birth year | name + birth year | drafter error | evidence says "name + birth year"; narrative says "surname and birth year" | on surname and birth year only |
| 86 | r2 | SQLLF4 | `screening.best_matched_on` | Omar Isaksson | name | extractor mapping | value is the name matched, not the matching field | on the name Omar Isaksson |
| 87 | r2 | ELNGXL | `screening.best_screened_at` | 2020 | 2020-11-29 | scorer format | year only against a full date | A 2020 PEP screening hit (score 0.773) was recorded on Johan Tran, born 1994 |
| 88 | r3 | OR7H3Y | `trigger.channels` | deposit machines | deposit_machine | scorer format | plural and underscore | through deposit machines |
| 89 | r1 | G4TUI2 | `trigger.count` | 11 | 14 | extractor mapping | rule-computed value; the fact covers all triggering transactions | in 11 Swish payments |
| 90 | r2 | MAXVJE | `trigger.count` | 11 | 17 | extractor mapping | rule-computed value; the fact covers all triggering transactions | eleven Swish payments of SEK 6,500.00 to 9,500.00 came in |
| 91 | r3 | YKPMY6 | `trigger.count` | 11 | 17 | extractor mapping | rule-computed value; the fact covers all triggering transactions | eleven Swish payments arrived from nine senders |
| 92 | r3 | DM6IS3 | `trigger.days_spanned` | 1 | 2 | extractor mapping | ['extractor mapping', 'cluster on one day; trigger set runs into the next day'] | paying between SEK 7,000.00 and SEK 9,500.00 on one day |
| 93 | r1 | ELNGXL | `trigger.days_spanned` | 5 | 6 | extractor mapping | fact counts calendar days inclusive; narrative gives the gap | within five days |
| 94 | r2 | FRSFBE | `trigger.days_spanned` |  | 1 | extractor mapping | hours between transactions mapped to days_spanned | almost the whole inflow was passed on within about 2 hours and 28 minutes |
| 95 | r2 | IVRKA7 | `trigger.days_spanned` | 4 | 5 | extractor mapping | fact counts calendar days inclusive; narrative gives the gap | Three deposits just under SEK 10 000 within four days |
| 96 | r3 | WJ7I7L | `trigger.days_spanned` | 5 | 6 | extractor mapping | fact counts calendar days inclusive; narrative gives the gap | three deposits sit just under the bank's SEK 10,000 origin-check limit within five days |
| 97 | r3 | YSCRM2 | `trigger.days_spanned` | 4 | 5 | extractor mapping | fact counts calendar days inclusive; narrative gives the gap | within about four days |
| 98 | r2 | N2B6B4 | `trigger.distinct_counterparties` | 4 | 5 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | None of the four counterparties had earlier transactions with the customer. |
| 99 | r3 | OL7YIY | `trigger.distinct_counterparties` | 3 | 5 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | split across three new counterparties |
| 100 | r2 | V7CKGV | `trigger.distinct_counterparties` | 4 | 5 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | None of the four new counterparties |
| 101 | r2 | F56N2B | `trigger.distinct_receivers` | 5 | 4 | drafter error | five counterparties; the data has five payments to four counterparties | five payments to five counterparties |
| 102 | r2 | 7KJHPO | `trigger.distinct_senders` | 10 | 9 | drafter error | 10 senders; the rule counted 9 | None of the 10 senders |
| 103 | r2 | F56N2B | `trigger.distinct_senders` | 5 | 1 | drafter error | five paying counterparties; the account has one payer and four payees | five paying counterparties |
| 104 | r1 | G4TUI2 | `trigger.distinct_senders` | 9 | 10 | extractor mapping | rule-computed value; the fact covers all triggering transactions | from 9 senders |
| 105 | r2 | G4TUI2 | `trigger.distinct_senders` | 12 | 10 | drafter error | 12 senders; the data has 10 distinct senders | 12 Swish payments from 12 senders arrived |
| 106 | r1 | MAXVJE | `trigger.distinct_senders` | 9 | 11 | extractor mapping | rule-computed value; the fact covers all triggering transactions | eleven Swish payments from nine senders arrived |
| 107 | r2 | MAXVJE | `trigger.distinct_senders` | 9 | 11 | extractor mapping | rule-computed value; the fact covers all triggering transactions | from nine senders |
| 108 | r3 | MAXVJE | `trigger.distinct_senders` | 9 | 11 | extractor mapping | rule-computed value; the fact covers all triggering transactions | from nine senders |
| 109 | r1 | YKPMY6 | `trigger.distinct_senders` | 9 | 10 | extractor mapping | rule-computed value; the fact covers all triggering transactions | from 9 senders |
| 110 | r2 | YKPMY6 | `trigger.distinct_senders` | 9 | 10 | extractor mapping | rule-computed value; the fact covers all triggering transactions | from 9 senders |
| 111 | r3 | YKPMY6 | `trigger.distinct_senders` | 9 | 10 | extractor mapping | rule-computed value; the fact covers all triggering transactions | eleven Swish payments arrived from nine senders |
| 112 | r1 | N2B6B4 | `trigger.earliest_hour` | 16 | 2 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Between 16:00 and 18:13 the same day |
| 113 | r2 | OL7YIY | `trigger.earliest_hour` | 13 | 2 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Between 13:39 and 16:56 the same day |
| 114 | r1 | B62SSV | `trigger.first_date` | 2028-04-07 | 2028-03-24 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2028-04-07 the account received |
| 115 | r3 | B62SSV | `trigger.first_date` | 2028-04-07 | 2028-03-24 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2028-04-07 SEK 574,000.00 arrived |
| 116 | r1 | G4TUI2 | `trigger.first_date` | 2026-04-09 | 2026-04-06 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Between 2026-04-09 08:55 |
| 117 | r2 | MAXVJE | `trigger.first_date` | 2026-04-09 | 2026-04-03 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09 |
| 118 | r1 | N2B6B4 | `trigger.first_date` | 2026-04-09 | 2026-03-25 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09 the account received SEK 671,000.00 |
| 119 | r2 | N2B6B4 | `trigger.first_date` | 2026-04-09 | 2026-03-25 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09 SEK 671,000.00 arrived |
| 120 | r3 | N2B6B4 | `trigger.first_date` | 2026-04-09 | 2026-03-25 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09 |
| 121 | r1 | OL7YIY | `trigger.first_date` | 2026-04-09 | 2026-03-25 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09 |
| 122 | r2 | OL7YIY | `trigger.first_date` | 2026-04-09 | 2026-03-25 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09 at 12:50 the account received SEK 703,000.00 |
| 123 | r3 | OL7YIY | `trigger.first_date` | 2026-04-09 | 2026-03-25 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09 the account received |
| 124 | r2 | V7CKGV | `trigger.first_date` | 2026-04-09 | 2026-03-25 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09 a domestic transfer of SEK 585,000.00 arrived at 12:14:33 |
| 125 | r3 | V7CKGV | `trigger.first_date` | 2026-04-09 | 2026-03-25 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09 |
| 126 | r1 | YKPMY6 | `trigger.first_date` | 2028-04-08 | 2028-04-04 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | all received on 8 April 2028 |
| 127 | r3 | YKPMY6 | `trigger.first_date` | 2028-04-08 | 2028-04-04 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2028-04-08, between 08:04 and 19:49 |
| 128 | r2 | B62SSV | `trigger.first_timestamp` | 2028-04-07T15:47 | 2028-03-24T00:34:28+01:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Between 15:47 and 19:03 the same day |
| 129 | r3 | B62SSV | `trigger.first_timestamp` | 2028-04-07T15:47:56 | 2028-03-24T00:34:28+01:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Between 15:47:56 |
| 130 | r1 | G4TUI2 | `trigger.first_timestamp` | 2026-04-09 08:55 | 2026-04-06T18:12:26+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Between 2026-04-09 08:55 |
| 131 | r1 | MAXVJE | `trigger.first_timestamp` | 2026-04-09 08:31 | 2026-04-03T19:03:42+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 2026-04-09 08:31 and 20:42 |
| 132 | r2 | MAXVJE | `trigger.first_timestamp` | 2026-04-09 08:31 | 2026-04-03T19:03:42+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 08:31 |
| 133 | r3 | MAXVJE | `trigger.first_timestamp` | 2026-04-09 08:31 | 2026-04-03T19:03:42+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 08:31 and 20:42 |
| 134 | r2 | N2B6B4 | `trigger.first_timestamp` | 2026-04-09 16:00:52 | 2026-03-25T02:18:59+01:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Between 16:00:52 and 18:13:56 |
| 135 | r3 | N2B6B4 | `trigger.first_timestamp` | 2026-04-09 16:00:52 | 2026-03-25T02:18:59+01:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Between 16:00:52 and 18:13:56 |
| 136 | r1 | OL7YIY | `trigger.first_timestamp` | 2026-04-09 12:50:26 | 2026-03-25T02:00:28+01:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09, between 12:50:26 and 16:56:41 |
| 137 | r2 | OL7YIY | `trigger.first_timestamp` | 2026-04-09T12:50 | 2026-03-25T02:00:28+01:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09 at 12:50 the account received SEK 703,000.00 |
| 138 | r1 | V7CKGV | `trigger.first_timestamp` | 2026-04-09 12:14:33 | 2026-03-25T03:37:21+01:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09 the account received SEK 585,000.00 from Agneta Engström at 12:14:33 |
| 139 | r2 | V7CKGV | `trigger.first_timestamp` | 2026-04-09T12:14:33 | 2026-03-25T03:37:21+01:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | a domestic transfer of SEK 585,000.00 arrived at 12:14:33 |
| 140 | r3 | V7CKGV | `trigger.first_timestamp` | 2026-04-09 12:14:33 | 2026-03-25T03:37:21+01:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2026-04-09 at 12:14:33 |
| 141 | r2 | YKPMY6 | `trigger.first_timestamp` | 2028-04-08 08:04 | 2028-04-04T17:18:37+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 2028-04-08 08:04 and 19:49 |
| 142 | r3 | YKPMY6 | `trigger.first_timestamp` | 2028-04-08T08:04 | 2028-04-04T17:18:37+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 08:04 and 19:49 |
| 143 | r1 | G4TUI2 | `trigger.in_count` | 11 | 12 | extractor mapping | rule-computed value; the fact covers all triggering transactions | 11 incoming Swish payments |
| 144 | r1 | MAXVJE | `trigger.in_count` | 11 | 13 | extractor mapping | rule-computed value; the fact covers all triggering transactions | eleven Swish payments from nine senders arrived |
| 145 | r2 | MAXVJE | `trigger.in_count` | 11 | 13 | extractor mapping | rule-computed value; the fact covers all triggering transactions | eleven Swish payments of SEK 6,500.00 to 9,500.00 came in |
| 146 | r3 | MAXVJE | `trigger.in_count` | 11 | 13 | extractor mapping | rule-computed value; the fact covers all triggering transactions | eleven Swish receipts |
| 147 | r1 | YKPMY6 | `trigger.in_count` | 11 | 12 | extractor mapping | rule-computed value; the fact covers all triggering transactions | 11 incoming Swish payments |
| 148 | r2 | YKPMY6 | `trigger.in_count` | 11 | 12 | extractor mapping | rule-computed value; the fact covers all triggering transactions | 11 incoming Swish payments |
| 149 | r3 | YKPMY6 | `trigger.in_count` | 11 | 12 | extractor mapping | rule-computed value; the fact covers all triggering transactions | eleven Swish payments arrived from nine senders |
| 150 | r1 | B62SSV | `trigger.in_sum_sek` | 574000 | 585494.95 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | received SEK 574,000.00 from Lucas Tran |
| 151 | r2 | B62SSV | `trigger.in_sum_sek` | 574000 | 585494.95 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | a domestic transfer of SEK 574,000.00 arrived from Lucas Tran |
| 152 | r3 | B62SSV | `trigger.in_sum_sek` | 574000 | 585494.95 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | SEK 574,000.00 arrived |
| 153 | r1 | G4TUI2 | `trigger.in_sum_sek` | 89000 | 89100.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | totalling SEK 89,000.00 in the window |
| 154 | r2 | N2B6B4 | `trigger.in_sum_sek` | 671000 | 682807.70 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | SEK 671,000.00 inflow on 2026-04-09 |
| 155 | r3 | N2B6B4 | `trigger.in_sum_sek` | 671000 | 682807.70 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | SEK 671,000.00 arrived |
| 156 | r1 | OL7YIY | `trigger.in_sum_sek` | 703000 | 722602.72 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | received SEK 703,000.00 from Frida Haddad |
| 157 | r2 | OL7YIY | `trigger.in_sum_sek` | 703000 | 722602.72 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | the account received SEK 703,000.00 from Frida Haddad |
| 158 | r3 | OL7YIY | `trigger.in_sum_sek` | 703000 | 722602.72 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | received 703,000.00 SEK from Frida Haddad (Zelkora Bank) |
| 159 | r1 | V7CKGV | `trigger.in_sum_sek` | 585000 | 610426.97 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | the account received SEK 585,000.00 from Agneta Engström |
| 160 | r2 | V7CKGV | `trigger.in_sum_sek` | 585000 | 610426.97 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | a domestic transfer of SEK 585,000.00 arrived |
| 161 | r1 | YKPMY6 | `trigger.in_sum_sek` | 83500 | 83646.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | totalling SEK 83,500.00 |
| 162 | r2 | YKPMY6 | `trigger.in_sum_sek` | 83500 | 83646.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | totalling SEK 83,500.00 |
| 163 | r1 | DM6IS3 | `trigger.last_date` | 2028-04-08 | 2028-04-09 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | all received on 2028-04-08 between 08:14 and 19:18 |
| 164 | r2 | DM6IS3 | `trigger.last_date` | 2028-04-08 | 2028-04-09 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | All 11 Swish payments arrived on 2028-04-08, between 08:14 and 19:18 |
| 165 | r3 | DM6IS3 | `trigger.last_date` | 2028-04-08 | 2028-04-09 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2028-04-08, between 08:14 and 19:18 |
| 166 | r3 | TGOMQC | `trigger.last_date` | 2028-04-08 | 2028-04-09 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | (7-8 April 2028) |
| 167 | r1 | YKPMY6 | `trigger.last_date` | 2028-04-08 | 2028-04-09 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | all received on 8 April 2028 |
| 168 | r3 | YKPMY6 | `trigger.last_date` | 2028-04-08 | 2028-04-09 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2028-04-08, between 08:04 and 19:49 |
| 169 | r2 | 7KJHPO | `trigger.last_timestamp` | 2026-04-09 20:57:45 | 2026-04-09T21:42:17+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Between 09:53:08 and 20:57:45 on 2026-04-09 |
| 170 | r3 | 7KJHPO | `trigger.last_timestamp` | 2026-04-09 20:57:45 | 2026-04-09T21:42:17+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 2026-04-09 09:53:08 and 20:57:45 |
| 171 | r2 | B62SSV | `trigger.last_timestamp` | 2028-04-07T19:03 | 2028-04-09T20:51:49+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Between 15:47 and 19:03 the same day |
| 172 | r3 | B62SSV | `trigger.last_timestamp` | 2028-04-07T19:03:42 | 2028-04-09T20:51:49+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | and 19:03:42 the same day |
| 173 | r1 | DM6IS3 | `trigger.last_timestamp` | 2028-04-08T19:18:00 | 2028-04-09T18:11:20+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 08:14 and 19:18 |
| 174 | r3 | DM6IS3 | `trigger.last_timestamp` | 2028-04-08 19:18 | 2028-04-09T18:11:20+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | On 2028-04-08, between 08:14 and 19:18 |
| 175 | r1 | G4TUI2 | `trigger.last_timestamp` | 2026-04-09 19:33 | 2026-04-09T20:35:10+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | and 19:33 |
| 176 | r1 | MAXVJE | `trigger.last_timestamp` | 2026-04-09 20:42 | 2026-04-09T21:41:03+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 2026-04-09 08:31 and 20:42 |
| 177 | r3 | MAXVJE | `trigger.last_timestamp` | 2026-04-09 20:42 | 2026-04-09T21:41:03+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 08:31 and 20:42 |
| 178 | r1 | OFWNMS | `trigger.last_timestamp` | 2026-04-09 20:25 | 2026-04-09T21:06:35+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Between 09:48 and 20:25 the account received 11 Swish payments |
| 179 | r1 | QQ6MHB | `trigger.last_timestamp` | 2028-04-07 15:59:41 | 2028-04-08T11:02:40+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | At 15:59:41 |
| 180 | r3 | QQ6MHB | `trigger.last_timestamp` | 2028-04-07T15:59:41 | 2028-04-08T11:02:40+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | At 15:59:41 SEK 50,300.00 went domestically |
| 181 | r3 | TGOMQC | `trigger.last_timestamp` | 2028-04-07 13:17 | 2028-04-09T18:06:51+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | at 13:17 |
| 182 | r2 | TIMZMY | `trigger.last_timestamp` | 2026-04-09 21:01 | 2026-04-09T22:15:09+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | 2026-04-09 21:01 |
| 183 | r3 | TIMZMY | `trigger.last_timestamp` | 2026-04-09 18:28 | 2026-04-09T22:15:09+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | and 2026-04-09 18:28 |
| 184 | r2 | YKPMY6 | `trigger.last_timestamp` | 2028-04-08 19:49 | 2028-04-09T16:21:50+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 2028-04-08 08:04 and 19:49 |
| 185 | r3 | YKPMY6 | `trigger.last_timestamp` | 2028-04-08T19:49 | 2028-04-09T16:21:50+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 08:04 and 19:49 |
| 186 | r2 | ZSQDZW | `trigger.last_timestamp` | 2028-04-09 19:23 | 2028-04-09T22:15:27+02:00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Between 2028-04-06 16:03 and 2028-04-09 19:23 |
| 187 | r1 | DM6IS3 | `trigger.latest_hour` | 19 | 20 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 08:14 and 19:18 |
| 188 | r2 | DM6IS3 | `trigger.latest_hour` | 19 | 20 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 08:14 and 19:18 |
| 189 | r2 | G4TUI2 | `trigger.latest_hour` | 19 | 20 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | and 19:33 |
| 190 | r1 | YKPMY6 | `trigger.latest_hour` | 19 | 20 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between 08:04 and 19:49 |
| 191 | r2 | B62SSV | `trigger.max_amount_sek` | 178000 | 574000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers of SEK 178,000.00 each |
| 192 | r3 | DM6IS3 | `trigger.max_amount_sek` | 9500 | 89000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Nine senders with no earlier transactions paying between SEK 7,000.00 and SEK 9,500.00 on one day |
| 193 | r1 | G4TUI2 | `trigger.max_amount_sek` | 9500 | 85000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | paid SEK 6,500.00 to 9,500.00 each |
| 194 | r1 | MAXVJE | `trigger.max_amount_sek` | 9500.00 | 86000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | each between SEK 6,500.00 and 9,500.00 |
| 195 | r2 | MAXVJE | `trigger.max_amount_sek` | 9500 | 86000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | eleven Swish payments of SEK 6,500.00 to 9,500.00 came in |
| 196 | r3 | MAXVJE | `trigger.max_amount_sek` | 9500 | 86000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | SEK 7,500.00 to 9,500.00 |
| 197 | r2 | N2B6B4 | `trigger.max_amount_sek` | 208000 | 671000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers of SEK 208,000.00 each |
| 198 | r3 | N2B6B4 | `trigger.max_amount_sek` | 208000 | 671000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers of SEK 208,000.00 each left |
| 199 | r2 | OFWNMS | `trigger.max_amount_sek` | 9000 | 80000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | to SEK 9,000.00 |
| 200 | r2 | OL7YIY | `trigger.max_amount_sek` | 218000 | 703000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers of SEK 218,000.00 each |
| 201 | r3 | OL7YIY | `trigger.max_amount_sek` | 218000 | 703000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers of 218,000.00 SEK each |
| 202 | r1 | TIMZMY | `trigger.max_amount_sek` | 4900 | 27600.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | between SEK 4 390.00 and SEK 4 900.00 |
| 203 | r2 | TIMZMY | `trigger.max_amount_sek` | 4900 | 27600.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | 4,900 |
| 204 | r3 | TIMZMY | `trigger.max_amount_sek` | 4900 | 27600.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | SEK 4,390.00 to 4,900.00 each |
| 205 | r1 | UVDHVZ | `trigger.max_amount_sek` | 48200 | 52400.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | The largest outflow was SEK 48 200.00 |
| 206 | r2 | YKPMY6 | `trigger.max_amount_sek` | 9000 | 79000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | to 9,000.00 |
| 207 | r1 | ZSQDZW | `trigger.max_amount_sek` | 4900 | 42000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | are SEK 4,900.00 each |
| 208 | r3 | ZSQDZW | `trigger.max_amount_sek` | 4900 | 42000.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | SEK 4,900.00 each |
| 209 | r2 | B62SSV | `trigger.min_amount_sek` | 178000 | 1100.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers of SEK 178,000.00 each |
| 210 | r3 | C4QJTL | `trigger.min_amount_sek` | 600.00 | 297.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | amounts from 600.00 to 1 200.00 |
| 211 | r3 | DM6IS3 | `trigger.min_amount_sek` | 7000 | 97.39 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Nine senders with no earlier transactions paying between SEK 7,000.00 and SEK 9,500.00 on one day |
| 212 | r2 | ELNGXL | `trigger.min_amount_sek` | 9310 | 9250.00 | extractor mapping | a single transaction quoted, mapped to the minimum of all | SEK 9,310.00 (2026-04-04) |
| 213 | r1 | G4TUI2 | `trigger.min_amount_sek` | 6500 | 100.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | paid SEK 6,500.00 to 9,500.00 each |
| 214 | r1 | MAXVJE | `trigger.min_amount_sek` | 6500.00 | 137.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | each between SEK 6,500.00 and 9,500.00 |
| 215 | r2 | MAXVJE | `trigger.min_amount_sek` | 6500 | 137.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | eleven Swish payments of SEK 6,500.00 to 9,500.00 came in |
| 216 | r3 | MAXVJE | `trigger.min_amount_sek` | 7500 | 137.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | SEK 7,500.00 to 9,500.00 |
| 217 | r2 | N2B6B4 | `trigger.min_amount_sek` | 208000 | 11807.70 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers of SEK 208,000.00 each |
| 218 | r3 | N2B6B4 | `trigger.min_amount_sek` | 208000 | 11807.70 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers of SEK 208,000.00 each left |
| 219 | r2 | OFWNMS | `trigger.min_amount_sek` | 6000 | 350.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Inflows range from SEK 6,000.00 |
| 220 | r2 | OL7YIY | `trigger.min_amount_sek` | 218000 | 19602.72 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers of SEK 218,000.00 each |
| 221 | r3 | OL7YIY | `trigger.min_amount_sek` | 218000 | 19602.72 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers of 218,000.00 SEK each |
| 222 | r2 | YKPMY6 | `trigger.min_amount_sek` | 6500 | 56.13 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | Swish amounts range from SEK 6,500.00 |
| 223 | r1 | B62SSV | `trigger.out_count` | 3 | 4 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | sent three transfers of SEK 178,000.00 each |
| 224 | r2 | B62SSV | `trigger.out_count` | 3 | 4 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers of SEK 178,000.00 each |
| 225 | r3 | B62SSV | `trigger.out_count` | 3 | 4 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers |
| 226 | r3 | MAXVJE | `trigger.out_count` | 1 | 4 | extractor mapping | one transfer quoted, mapped to the count of all outgoing | SEK 86,000.00 was sent |
| 227 | r1 | B62SSV | `trigger.out_sum_sek` | 534000 | 535100.00 | extractor mapping | narrative describes the cluster; the fact covers all triggering transactions | three transfers of SEK 178,000.00 each |
| 228 | r1 | G4TUI2 | `trigger.out_sum_sek` | 85000 | 86000.00 | extractor mapping | one transfer quoted, mapped to the sum of all outgoing | SEK 85,000.00 went by domestic transfer |
| 229 | r1 | MAXVJE | `trigger.out_sum_sek` | 86000.00 | 87387.00 | extractor mapping | one transfer quoted, mapped to the sum of all outgoing | SEK 86,000.00 went by domestic transfer to Zirpitta Kredit |
| 230 | r3 | MAXVJE | `trigger.out_sum_sek` | 86000 | 87387.00 | extractor mapping | one transfer quoted, mapped to the sum of all outgoing | SEK 86,000.00 was sent |
| 231 | r1 | 6PL2EP | `trigger.reference_texts` | Insattning;Insattning dagskassa | Insättning;Insättning dagskassa | scorer format | diacritic dropped or shortened reference | The reference texts read 'Insattning' and 'Insattning dagskassa' |
| 232 | r3 | F3LV7Z | `trigger.reference_texts` | Insattning dagskassa | Insättning dagskassa | scorer format | diacritic dropped or shortened reference | carry the reference 'Insattning dagskassa' |
| 233 | r3 | GSWF2Y | `trigger.reference_texts` | Faktura | Faktura 66502;Faktura 92992;Faktura  | scorer format | diacritic dropped or shortened reference | Faktura references |
| 234 | r1 | IVRKA7 | `trigger.reference_texts` | Insattning | Insättning | scorer format | diacritic dropped or shortened reference | the reference is Insattning |
| 235 | r1 | OHWROI | `trigger.reference_texts` | Insattning dagskassa;Insattning | Insättning;Insättning dagskassa | scorer format | diacritic dropped or shortened reference | One deposit carries the reference Insattning dagskassa (daily takings) and two carry Insattning |
| 236 | r3 | OHWROI | `trigger.reference_texts` | Insattning dagskassa;Insattning | Insättning;Insättning dagskassa | scorer format | diacritic dropped or shortened reference | Two of the three deposits carry the reference 'Insattning dagskassa' (daily takings) and one carries 'Insattni |
| 237 | r3 | S3CB3S | `trigger.reference_texts` | Faktura | Faktura 19083;Faktura 5240;Faktura 8 | scorer format | diacritic dropped or shortened reference | carry Faktura references |
| 238 | r1 | ZSQDZW | `trigger.reference_texts` | Biljetter;Hyra;Lan;Blocket | Biljetter;Blocket;Fika;Hyra;Lunch;Lå | scorer format | diacritic dropped or shortened reference | The reference texts (Biljetter, Hyra, Lan, Blocket) |
| 239 | r3 | QYAR7X | `turnover.in_30d_sek` | 25550 | 110549.76 | extractor mapping | derived figure (30-day inflow minus the alert transactions), no such fact | the last 30 days show about SEK 25,550 in |
| 240 | r1 | 7SXNZM | `turnover.in_30d_vs_declared` | 2.9 | 1.9843 | extractor mapping | ratio of in + out (rule turnover) to declared; fact is inflow only | the 30-day turnover is about 2.9 times the declared monthly turnover |
| 241 | r2 | 7SXNZM | `turnover.in_30d_vs_declared` | 2.9 | 1.9843 | extractor mapping | ratio of in + out (rule turnover) to declared; fact is inflow only | the 30-day turnover is about 2.9 times the declared monthly expectation |
| 242 | r1 | B62SSV | `turnover.in_30d_vs_declared` | 112 | 58.5495 | extractor mapping | ratio of in + out (rule turnover) to declared; fact is inflow only | 30-day turnover about 112 times the expected monthly figure |
| 243 | r2 | ELNGXL | `turnover.in_30d_vs_declared` |  | 2.7508 | not a data claim | qualitative "well above", no value | well above the declared SEK 40,000 a month |
| 244 | r1 | FRSFBE | `turnover.in_30d_vs_declared` | 6 | 3.0952 | extractor mapping | ratio of in + out (rule turnover) to declared; fact is inflow only | about six times the declared monthly expectation |
| 245 | r3 | FRSFBE | `turnover.in_30d_vs_declared` | 6 | 3.0952 | extractor mapping | ratio of in + out (rule turnover) to declared; fact is inflow only | about six times the expected monthly turnover |
| 246 | r2 | GSWF2Y | `turnover.in_30d_vs_declared` | 1.6 | 1.1381 | extractor mapping | ratio of in + out (rule turnover) to declared; fact is inflow only | 30-day turnover is about 1.6 times the declared monthly expectation |
| 247 | r2 | MDDSSZ | `turnover.in_30d_vs_declared` | 2.5 | 1.7808 | extractor mapping | ratio of in + out (rule turnover) to declared; fact is inflow only | Turnover is about 2.5 times the declared monthly expectation |
| 248 | r3 | MDDSSZ | `turnover.in_30d_vs_declared` | 2.5 | 1.7808 | extractor mapping | ratio of in + out (rule turnover) to declared; fact is inflow only | the 30-day turnover is about 2.5 times the expected monthly turnover |
| 249 | r2 | OL7YIY | `turnover.in_30d_vs_declared` | 107 | 55.5848 | extractor mapping | ratio of in + out (rule turnover) to declared; fact is inflow only | the 30-day turnover is about 107 times the expected monthly turnover |
| 250 | r3 | SQLLF4 | `turnover.in_30d_vs_declared` | 0.2 | 1.2251 | extractor mapping | "20 percent above" extracted as 0.2; the fact is the ratio 1.2251 | Monthly inflows are about 20 percent above the declared SEK 20000 |
| 251 | r2 | V7CKGV | `turnover.in_30d_vs_declared` | 19 | 19.6912 | scorer format | "about" 19 for 19.69, "about" nine for 9.42; tolerance 2% | The inflow is about 19 times the expected monthly turnover |
| 252 | r1 | ZSQDZW | `turnover.in_30d_vs_declared` | 9 | 9.4230 | scorer format | "about" 19 for 19.69, "about" nine for 9.42; tolerance 2% | about nine times the expected monthly turnover |
| 253 | r2 | FRSFBE | `turnover.out_30d_sek` | 1290000 | 640000.00 | extractor mapping | rule value turnover_30d (in + out) mapped to outflow | turnover in the following 30 days was SEK 1,290,000.00 |
| 254 | r3 | QYAR7X | `turnover.out_30d_sek` | 22431 | 104430.83 | extractor mapping | derived figure (30-day outflow minus the alert transactions), no such fact | about SEK 22,431 out |

## Full table: the sample of uncheckable claims

| # | Run | Alert | Claim | Cause | Note | Quote |
|---|---|---|---|---|---|---|
| 0 | r3 | B62SSV | no earlier transactions | fact missing | true to the evidence pack (value found there); no fact covers it | Lucas Tran, Mika Lindström and Aino Olofsson have no earlier transactions with the customer |
| 1 | r1 | ODN5JY | 9340 | fact missing | true to the evidence pack (value found there); no fact covers it | SEK 9 340.00 on 2028-04-09 |
| 2 | r1 | IVRKA7 | 17 | fact missing | true to the evidence pack (value found there); no fact covers it | there were 17 deposit-machine inflows |
| 3 | r2 | F56N2B | 32050.81 | fact missing | true to the evidence pack (value found there); no fact covers it | SEK 32 050.81 |
| 4 | r2 | FWNORB | 34624.52 | fact missing | true to the evidence pack (value found there); no fact covers it | Zorfinka Städ AB paid SEK 34,624.52 in three payments from 2025-08-21 to 2025-09-23. |
| 5 | r2 | TGOMQC | 15033.35 | fact missing | true to the evidence pack (value found there); no fact covers it | Mariam Nyberg's five earlier payments total SEK 15,033.35 |
| 6 | r3 | V7CKGV | 11 | fact missing | true to the evidence pack (value found there); no fact covers it | arrived 11 times since 2025-04-25 |
| 7 | r2 | TIMZMY | 13500 | fact missing | true to the evidence pack (value found there); no fact covers it | SEK 13,500.00 to Emma Persson (2026-04-08 20:08) |
| 8 | r1 | MDDSSZ | 0 | fact missing | true to the evidence pack (value found there); no fact covers it | no ATM withdrawals |
| 9 | r1 | U46FWX | AC-MLWCIHMD5I | fact missing | true to the evidence pack (value found there); no fact covers it | account AC-MLWCIHMD5I |
| 10 | r2 | YSCRM2 | 2200 | fact missing | true to the evidence pack (value found there); no fact covers it | 2 ATM withdrawals totalling SEK 2,200.00 |
| 11 | r3 | SQLLF4 | 3 | fact missing | true to the evidence pack (value found there); no fact covers it | 3 salary inflows |
| 12 | r1 | TIMZMY | 0 | fact missing | true to the evidence pack (value found there); no fact covers it | Overdraft limit SEK 0.00 |
| 13 | r3 | B62SSV | Arv;Arv;- | fact missing | derived or partial figure; value not in the pack as such, not verified | with references 'Arv', 'Arv' and '-' |
| 14 | r1 | UVDHVZ | 0 | fact missing | true to the evidence pack (value found there); no fact covers it | and no ATM withdrawals |
| 15 | r2 | MDDSSZ | AC-T6HQ4FXY5G | fact missing | true to the evidence pack (value found there); no fact covers it | account AC-T6HQ4FXY5G |
| 16 | r1 | O7ALJ4 | 37 | fact missing | true to the evidence pack (value found there); no fact covers it | 37 transactions |
| 17 | r3 | C4QJTL | 3 | fact missing | true to the evidence pack (value found there); no fact covers it | three known senders with a personal history |
| 18 | r2 | O7ALJ4 | 5400.00 | fact missing | true to the evidence pack (value found there); no fact covers it | 8 ATM withdrawals totalling SEK 5,400.00 |
| 19 | r1 | O7ALJ4 | PL-YA4DAFV36J | fact missing | true to the evidence pack (value found there); no fact covers it | PL-YA4DAFV36J (Ida Lindgren, born 2004, family member, spouse of a child of a PEP, score 0.766) |
| 20 | r1 | FRSFBE | 0 | extractor mapping | fact negative.everyday_card_purchases_90d exists | There were no card purchases |
| 21 | r2 | G4TUI2 | 2026-04-06 | fact missing | true to the evidence pack (value found there); no fact covers it | SEK 100.00 on 2026-04-06 |
| 22 | r2 | 4VUPWT | 17975.71 | fact missing | true to the evidence pack (value found there); no fact covers it | SEK 17 975.71 in total |
| 23 | r2 | O7ALJ4 | 8 | fact missing | true to the evidence pack (value found there); no fact covers it | 8 ATM withdrawals totalling SEK 5,400.00 |
| 24 | r3 | ZSQDZW | 61142.43 | fact missing | true to the evidence pack (value found there); no fact covers it | from SEK 61,142.43 |
| 25 | r1 | BHBC5H | 3 | fact missing | true to the evidence pack (value found there); no fact covers it | salary on 3 occasions |
| 26 | r2 | N2B6B4 | no earlier transactions | fact missing | true to the evidence pack (value found there); no fact covers it | None of the four counterparties had earlier transactions with the customer. |
| 27 | r2 | 4VUPWT | 6 | fact missing | true to the evidence pack (value found there); no fact covers it | 6 salary payments |
| 28 | r2 | FWNORB | 86455.98 | fact missing | true to the evidence pack (value found there); no fact covers it | Wexxex Catering AB paid SEK 86,455.98 in three payments from 2025-04-22 to 2025-07-10. |
| 29 | r1 | QVLFJY | 5 | fact missing | true to the evidence pack (value found there); no fact covers it | Frida Wikström made five earlier payments |
| 30 | r3 | V7CKGV | 0 | fact missing | true to the evidence pack (value found there); no fact covers it | no ATM withdrawals |
| 31 | r1 | TIMZMY | 13400 | fact missing | true to the evidence pack (value found there); no fact covers it | SEK 13 400.00 on 2026-04-07 |
| 32 | r1 | QQ6MHB | 54700 | fact missing | true to the evidence pack (value found there); no fact covers it | an international inflow of SEK 54,700.00 |
| 33 | r2 | FWNORB | 92011.35 | fact missing | true to the evidence pack (value found there); no fact covers it | Xibbobo Redovisning AB SEK 92,011.35 in five payments during 2025 |
| 34 | r3 | B62SSV | 126444.45 | fact missing | true to the evidence pack (value found there); no fact covers it | totalling SEK 126,444.45 |
| 35 | r3 | 7KJHPO | 7 | fact missing | true to the evidence pack (value found there); no fact covers it | Seven of the 11 payments carry the reference 'Bil' or 'Bilen' |
| 36 | r2 | OFWNMS | 9 | fact missing | true to the evidence pack (value found there); no fact covers it | Nine of the 11 senders have no earlier transactions with the customer. |
| 37 | r2 | ZSQDZW | 61142.43 | fact missing | true to the evidence pack (value found there); no fact covers it | took the balance from SEK 61,142.43 to SEK 19,142.43 |
| 38 | r2 | PGYE35 | 3 | fact missing | true to the evidence pack (value found there); no fact covers it | salary in 3 times |
| 39 | r3 | 7SXNZM | 2 | fact missing | true to the evidence pack (value found there); no fact covers it | Zuntobo Import AB twice |
| 40 | r1 | TIMZMY | 8 | fact missing | true to the evidence pack (value found there); no fact covers it | there were 8 ATM withdrawals |
| 41 | r2 | TGOMQC | 5 | fact missing | true to the evidence pack (value found there); no fact covers it | Mariam Nyberg's five earlier payments total SEK 15,033.35 |
| 42 | r2 | MAXVJE | 3 | fact missing | true to the evidence pack (value found there); no fact covers it | salary credits (3) |
| 43 | r1 | FRSFBE | 2.5 | fact missing | derived or partial figure; value not in the pack as such, not verified | within about two and a half hours |
| 44 | r3 | G4TUI2 | 85000 | fact missing | true to the evidence pack (value found there); no fact covers it | SEK 85,000.00 to Wexxafo Kredit |
| 45 | r2 | FZU6YD | 4 | fact missing | true to the evidence pack (value found there); no fact covers it | four say Swish |
| 46 | r3 | 7SXNZM | 0 | fact missing | true to the evidence pack (value found there); no fact covers it | No ATM withdrawals |
| 47 | r1 | YSCRM2 | 57000 | fact missing | derived or partial figure; value not in the pack as such, not verified | about SEK 57,000 in per month on average |
| 48 | r1 | YSCRM2 | 41 | fact missing | true to the evidence pack (value found there); no fact covers it | over 41 transactions |
| 49 | r3 | 7SXNZM | 2.9 | fact missing | derived or partial figure; value not in the pack as such, not verified | is roughly 2.9 times the declared monthly turnover |
| 50 | r2 | MDDSSZ | 77624.94 | fact missing | true to the evidence pack (value found there); no fact covers it | Zirpinka Maleri AB received SEK 77,624.94 |
| 51 | r2 | 7KJHPO | Bil;Bilen;Swish | fact missing | derived or partial figure; value not in the pack as such, not verified | Seven references read 'Bil' or 'Bilen', three are empty and one reads 'Swish' |
| 52 | r1 | GSWF2Y | 373706.64 | fact missing | true to the evidence pack (value found there); no fact covers it | 14 outgoing, SEK 373 706.64 |
| 53 | r2 | DM6IS3 | 6 | fact missing | true to the evidence pack (value found there); no fact covers it | six have no reference or only 'Swish' |
| 54 | r2 | O7ALJ4 | 35 | fact missing | true to the evidence pack (value found there); no fact covers it | 35 card outflows (28 everyday purchases) |
| 55 | r1 | TGOMQC | 79 | fact missing | true to the evidence pack (value found there); no fact covers it | 79 transactions |
| 56 | r1 | 2JVQHJ |  | not a data claim | statement about what the record does not contain | The customer record contains no group ownership, group-loan or beneficial owner information for either counter |
| 57 | r1 | V7CKGV | 279696.67 | fact missing | true to the evidence pack (value found there); no fact covers it | SEK 279,696.67 from 2025-04-25 to 2026-02-25 |
| 58 | r3 | OHWROI | 46 | fact missing | true to the evidence pack (value found there); no fact covers it | across 46 transactions |
| 59 | r3 | 4VUPWT | 800 | fact missing | true to the evidence pack (value found there); no fact covers it | only SEK 800.00 in ATM withdrawals |
| 60 | r2 | G4TUI2 | 5 | fact missing | true to the evidence pack (value found there); no fact covers it | Five incoming references read 'Bil' or 'Bilen'. |
| 61 | r2 | S3CB3S | 0 | fact missing | true to the evidence pack (value found there); no fact covers it | No ATM withdrawals occurred in the last 90 days. |
| 62 | r2 | MDDSSZ | 0 | fact missing | true to the evidence pack (value found there); no fact covers it | Zuntafo Maleri AB has no transactions in the 365-day lookback window |
| 63 | r2 | TGOMQC | 6 | fact missing | true to the evidence pack (value found there); no fact covers it | six salary payments |
| 64 | r1 | S3CB3S | 53883.82 | fact missing | derived or partial figure; value not in the pack as such, not verified | Net inflow was SEK 53,883.82. |
| 65 | r3 | 3IZ7PJ | 12 | fact missing | true to the evidence pack (value found there); no fact covers it | 12 of 13 counterparties have no transactions in the 365 days before the first receipt |
| 66 | r1 | OL7YIY | 215629.92 | fact missing | true to the evidence pack (value found there); no fact covers it | 11 payments totalling SEK 215,629.92 between 2025-04-25 and 2026-02-25 |
| 67 | r2 | WJ7I7L | 2 | fact missing | true to the evidence pack (value found there); no fact covers it | 2 ATM withdrawals totalling SEK 1,200.00 |
| 68 | r3 | N2B6B4 | 67 | fact missing | derived or partial figure; value not in the pack as such, not verified | about 67 times the declared monthly turnover |
| 69 | r3 | SQLLF4 | 95 | fact missing | true to the evidence pack (value found there); no fact covers it | 95 transactions |
| 70 | r1 | QQ6MHB | 0.92 | fact missing | true to the evidence pack (value found there); no fact covers it | about 92 percent left within 29 minutes |
| 71 | r1 | GSWF2Y | 141638.60 | fact missing | true to the evidence pack (value found there); no fact covers it | Turnover over 30 days is SEK 141 638.60 |
| 72 | r2 | DM6IS3 | 5 | fact missing | true to the evidence pack (value found there); no fact covers it | Five of the Swish payments carry the reference 'Bil' or 'Bilen' |
| 73 | r2 | FZU6YD | 3 | fact missing | true to the evidence pack (value found there); no fact covers it | three say Medlemsavgift |
| 74 | r2 | C4QJTL | 10 | fact missing | true to the evidence pack (value found there); no fact covers it | Ten of the 13 senders have no earlier transactions with the customer |
| 75 | r3 | 6PL2EP | 9640 | fact missing | true to the evidence pack (value found there); no fact covers it | SEK 9,640.00 on 2028-04-07 |
| 76 | r1 | YKPMY6 | 22 | fact missing | true to the evidence pack (value found there); no fact covers it | 22 incoming Swish payments |
| 77 | r2 | 3IZ7PJ | 2796.00 | fact missing | true to the evidence pack (value found there); no fact covers it | five outgoing of SEK 2 796.00 |
| 78 | r1 | ZSQDZW | 22 | fact missing | true to the evidence pack (value found there); no fact covers it | Last 90 days: 22 ATM withdrawals |
| 79 | r1 | DM6IS3 | 258735.98 | fact missing | true to the evidence pack (value found there); no fact covers it | The balance after the last outflow was SEK 258,735.98 |
| 80 | r3 | FRSFBE | 929106.44 | fact missing | true to the evidence pack (value found there); no fact covers it | leaving a balance of SEK 929,106.44 |
| 81 | r1 | 5E4NMO | 1200.00 | fact missing | true to the evidence pack (value found there); no fact covers it | one ATM withdrawal of SEK 1200.00 |
| 82 | r1 | YKPMY6 | 0 | fact missing | true to the evidence pack (value found there); no fact covers it | This counterparty has no transactions in the prior 365 days |
| 83 | r3 | FRSFBE |  | not a data claim | statement about what the record does not contain | The record contains no ownership or beneficial owner information. |
| 84 | r2 | TIMZMY | 0 | fact missing | true to the evidence pack (value found there); no fact covers it | Overdraft limit SEK 0.00 |
| 85 | r2 | SQLLF4 | 95 | fact missing | true to the evidence pack (value found there); no fact covers it | over 95 transactions |
| 86 | r3 | MAXVJE | 9 | fact missing | true to the evidence pack (value found there); no fact covers it | Nine of the 13 incoming counterparties have no transactions |
| 87 | r1 | TGOMQC | 1:52 | fact missing | derived or partial figure; value not in the pack as such, not verified | about 1 h 52 min later |
| 88 | r1 | V7CKGV | 9 | fact missing | true to the evidence pack (value found there); no fact covers it | over 9 transactions |
| 89 | r2 | LG2NVL | 2026-04-10 | extractor mapping | queue date; fact alert.raised_at exists | on the queue date of 2026-04-10 |
| 90 | r1 | 25VSGI | 0 | fact missing | true to the evidence pack (value found there); no fact covers it | There were no ATM withdrawals in 90 days |
| 91 | r1 | YKPMY6 | 156951.84 | fact missing | true to the evidence pack (value found there); no fact covers it | The balance fell from SEK 156,951.84 |
| 92 | r3 | FZU6YD | 3 | fact missing | true to the evidence pack (value found there); no fact covers it | 3 salary payments |
| 93 | r2 | 5E4NMO | 26000 | fact missing | derived or partial figure; value not in the pack as such, not verified | Average monthly inflow is about SEK 26000 |
| 94 | r1 | V7CKGV | 157 | fact missing | derived or partial figure; value not in the pack as such, not verified | about 2 hours 37 minutes |
| 95 | r1 | ELNGXL | 57 | fact missing | true to the evidence pack (value found there); no fact covers it | over 57 transactions |
| 96 | r2 | ODN5JY | 13 | fact missing | true to the evidence pack (value found there); no fact covers it | there were 13 deposit-machine inflows |
| 97 | r2 | ZSQDZW | 19142.43 | fact missing | true to the evidence pack (value found there); no fact covers it | took the balance from SEK 61,142.43 to SEK 19,142.43 |
| 98 | r2 | 3IZ7PJ | 2600.00 | fact missing | true to the evidence pack (value found there); no fact covers it | two incoming payments of SEK 2 600.00 in total |
| 99 | r2 | O7ALJ4 | 22 | fact missing | true to the evidence pack (value found there); no fact covers it | 22 Swish outflows |
