# The analyst's world from measured sources (round 3, gaps G5-G8)

Built from tasks 10-13. Quotes and locators are in each `tasks/<id>/findings.jsonl`.

## 1. Alert volumes, false positives, time per alert (task 10)

Weak result: 8 findings, 5 of them from search snippets or fetch summaries.

- No source publishes the chain alerts, closures, reports, minutes per alert, staff for any Swedish or Nordic bank.
- FI collects alert counts from banks and the median time from alert to report, and publishes neither (FI dnr 21-15795 p. 6; FI report "Erfarenheter från penningtvättsrapporteringen" p. 20). FI says both a very low and a very high alert-to-report ratio signal poor calibration, with no benchmark.
- Banks and credit-market firms filed 17,166 reports in 2019 and 17,579 in 2020 (same FI report, Table 3, p. 24).
- Danske Bank 2017: more than 150,000 "warnings" and 8,600 reports, terms undefined, no method.
- Real-bank studies (task 15): under 3% of alerted accounts suspicious (Eddin et al., Feedzai); 147 reported against 4,820 not reported in a rebalanced test set (Jullum et al., DNB); about 17% of alerted clients reported in SynthAML's source data (Spar Nord, task 14).
- PwC "90 to 95 percent false positives": no primary document opened in two rounds (PDF returns 403). "20 to 60 minutes per alert": vendor only.

**Consequence (orchestrator's):** the persona's figures (80-120 alerts a day, 90-95% false positives, 20-45 minutes, 70% of hours) have no measured public source. Present them as assumptions. The three academic figures above are the only ones with a method, and they range from 3% to 17% suspicious.

## 2. Laundering methods observed in Sweden (task 11, 71 findings)

| Method | Pattern and quantities | Source |
|---|---|---|
| Swish and private-account layering | Swish is 50% of transactions reported in 2024. Network actors' accounts: high Swish turnover, many counterparties, even amounts seldom above SEK 5,000, up to about SEK 1m a year, low balance, cash withdrawals | Finanspolisen Nov 2023 (dnr A666.290/2023, p. 1); annual report |
| Fraud proceeds | Split via Swish right after the fraud, then ATM cash-out, abroad or crypto | Finanspolisen May 2025 |
| Account mules, exploited identities | Often under 25; salary-like deposits withdrawn at ATMs right after deposit; no everyday spending; shared IP or device; c/o addresses. Recruitment via Snapchat and Instagram for neobank accounts | Finanspolisen 2018, 2022 |
| Pass-through companies | Taken-over firms with bank history; dormant, then fast in and out for a limited period, then bankruptcy; board replaced several times within months; money often in and out the same day. Typical: 1-4 employees, turnover SEK 1-5m; "group loan" or "shareholder contribution" texts, SEK 200,000 to SEK 30m | Ekobrottsmyndigheten via Brå 2025:20; Finanspolisen Feb 2026 |
| Neobanks, foreign payment services | Immediate onward transfer from a traditional bank, then ATM or crypto; Lithuania and Belgium frequent | Finanspolisen 2022, 2026 |
| Payment agents, hawala | Structuring below the EUR 1,000 due-diligence level; SEK 889m reported 2015-19; couriers paid about SEK 500 via Swish | Finanspolisen 2021, 2025 |
| Terrorist financing | Many small Swish receipts forwarded via payment intermediaries or cash; no single modus | National risk assessment 2024/25 |

Disagreements recorded, not resolved: cross-border share of suspicious transactions 12% (p. 16) and "one in ten" (p. 18) in the same 2024 report; Finanspolisen May 2025 says criminal actors' private-account Swish turnover is lower than other reported actors, against the Nov 2023 high-turnover pattern.

Not found: an FI typology publication; any account-age threshold. Not opened: Brå 2021:6, the Ekobrottsmyndigheten 2024 original, the English national risk assessment 2024/25. Round 1's Finanspolisen "professional money launderers" report is dated March 2024, not August 2024 (task 20); the crypto report with two convictions (SEK 30.3m and 74m) could not be found.

Länsförsäkringar Bank 2022 (task 07, p. 9) adds a supervisory angle: FI faulted the bank for having no scenario that caught a Swish pass-through pattern.

## 3. Monitoring scenarios (task 12)

- No public source gives a scenario with condition, numeric threshold, look-back window and segment together.
- What the FI decisions describe: generic thresholds per scenario; thresholds per product or per counterparty; two customer segments only; alert-suppression windows of 1 day to 12 months; scenarios that ignore the customer's own history, stated purpose and risk class (the recurring finding in Swedbank 2020, SEB 2020, Länsförsäkringar 2022, Trustly 2022).
- Wolfsberg 2024 (read on a mirror): segmentation, above-the-line and below-the-line testing, false-negative testing by, for example, 10% threshold drops.
- Dutch banks' baseline (NVB): peer-group profiles; thresholds explicit and documented; backtest and tune.
- Oracle documentation (vendor): USD 10,000; look-back "typically two weeks or 30 days".
- Open-source engines: Marble (Elastic License 2.0, v1.11.0, 2026-10-08), Tazama (Apache-2.0, rule-901 v4.0.0, 2026-07-23), Jube (AGPL-3.0, no GitHub releases). Their rule catalogues were not read.
- AMLworld patterns (fan-in, fan-out, cycles, scatter-gather; 6-hour and 1-day windows): synthetic only.

**Consequence (orchestrator's):** the prototype's thresholds are design choices. They can be anchored on section 2 (for example Swish amounts at or below SEK 5,000, same-day in and out, the EUR 1,000 level), and the "deliberately imperfect" rules in the one-pager can reproduce the documented defects: uniform thresholds, no use of customer history.

## 4. Content of a report and of a case record (task 13, 53 findings)

Report to the FIU:
- Finanspolisen annual report 2025 (pp. 7-8, 14): the suspicion description should at minimum say what triggered the suspicion and whom it concerns. Deficiencies: 41% of reported accounts had no account-holder information; counterparty data missing; suspicion descriptions missing or poor; slow replies.
- Finanspolisen brochure, Dec 2023 (pp. 6-7): all circumstances, suspicion described well, supporting documents attached. Task 21 notes this brochure addresses firms supervised by county administrative boards, not banks.
- AMLR Art. 69(2): the basis of suspicion covers customer and counterparts, size, nature and pattern, links, origin, destination and use of funds, consistency with the customer's profile.
- AMLA draft implementing standard Art. 69(3): data points are in Annex I, with treatments mandatory / mandatory if available / optional. Annex I was not in the corpus file and is not read.
- FATF R.20 and Egmont: no content specification. Egmont 2024: capture IP, phone, e-mail, geolocation.
- FinCEN (comparison): who, what, when, where, why; "how" is "also important" but not one of the five (task 20 claim 3).

Internal record: AMLR Art. 77(1)(b) (see `alert-handling-requirements.md`); FATF R.11.

Not found: the goAML field list (login-gated); EBA material (not searched); any rule on the content of a no-suspicion record.

**Consequence (orchestrator's):** a draft narrative has a sourced minimum: trigger, who, counterparties, the Art. 69(2) elements, and the information considered with the result. Finanspolisen's own deficiency list (missing account holder and counterparty data) can serve as completeness checks.

## Caveats from the re-check (task 21)

- Item 18 (SIFMA/BPI letter): the 21.41 hours per report and "15 banks" are in a different sentence from the quote; "USD 100bn assets" is not in the letter.
- Item 20 (national risk assessment): the quote is stitched from several passages.
- Items 32-33: PMFS 2020:3 has been superseded by PMFS 2026:1; the findings do not say so.
- Item 25 (FATF 2008): the claim "no numeric detection rules" is not shown by the quote.
