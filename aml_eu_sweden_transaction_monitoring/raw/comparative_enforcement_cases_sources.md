# Raw sources — Comparative enforcement cases (Danske Bank Estonia + 2023-2026 Swedish enforcement wave)

Research date: 2026-07-04. Compiled by web-search-agent. All figures cross-checked against primary regulator/prosecutor sources where possible.

---

## 1. Danske Bank Estonia (benchmark megacase)

### Source: DOJ Office of Public Affairs press release (13 Dec 2022)
URL: https://www.justice.gov/archives/opa/pr/danske-bank-pleads-guilty-fraud-us-banks-multi-billion-dollar-scheme-access-us-financial
(Direct WebFetch returned HTTP 403; content corroborated via ACFCS + WebSearch snippet of DOJ release.)

Notes / excerpts:
- On 13 Dec 2022 Danske Bank A/S pleaded guilty to ONE count of conspiracy to commit bank fraud.
- Agreed to forfeit approximately **USD 2.059 billion**.
- Conspired to defraud U.S. banks 2008-2016 to maintain/open USD correspondent accounts, processing billions in highly suspicious transactions through the U.S. financial system from high-risk non-resident (NRP) customers of the Estonia branch — without appropriate AML policies, procedures and controls.
Supports JSON: forfeiture amount, guilty-plea charge, timeframe, control-failure narrative.

### Source: ACFCS summary
URL: https://www.acfcs.org/danske-bank-pays-us-danish-authorities-more-than-2-billion-for-hefty-aml-failings
Excerpts (WebFetch):
- Estonia branch processed **~USD 160 billion** through U.S. banks for non-resident customers **2008-2016**.
- Total coordinated settlement **> USD 2.06 billion** across U.S. and Danish authorities.
- DOJ penalty cited ~USD 1.209 billion; SEC USD 178.6 million; **Danish Special Crime Unit DKK 4.749 billion**.
- By Feb 2014 internal audit + whistleblower reports documented "some NRP customers were engaged in highly suspicious and potentially criminal transactions"; bank continued deceiving U.S. correspondent partners.
- Emphasises correspondent-banking due-diligence lessons.
Supports JSON: ~USD 160bn flows, coordinated total, Denmark penalty, internal-alert-ignored red flag.

### Source: SEC press release 2022-220 (13 Dec 2022)
URL: https://www.sec.gov/newsroom/press-releases/2022-220
Excerpts (WebSearch snippet):
- SEC charged Danske with misleading investors about AML compliance in Estonia branch and failing to disclose deficiency risks.
- Settlement: **USD 178.6m disgorgement + USD 55.8m prejudgment interest + USD 178.6m civil penalty.**
- Part of integrated global resolution with SEC, DOJ, SDNY, Denmark's Special Crime Unit; total > USD 2bn.
Supports JSON: SEC settlement breakdown.

### Source: Wikipedia — Danske Bank money laundering scandal
URL: https://en.wikipedia.org/wiki/Danske_Bank_money_laundering_scandal
Note: background; commonly cited ~EUR 200bn non-resident flow figure (equivalent to ~USD 160bn cited by DOJ). Secondary tier.

Uncertainty note: DOJ vs coordinated totals are reported with different offsets/credits across sources (forfeiture $2.059bn vs "$1.209bn DOJ penalty" vs ">$2bn total"). Marked key_facts/quantitative_benchmarks uncertain.

---

## 2. Klarna Bank AB — FI decision (11 Dec 2024)

### Source: Finansinspektionen (primary supervisory decision)
URL: https://www.fi.se/en/published/sanctions/financial-firms/2024/klarna-receives-a-remark-and-an-administrative-fine/
Excerpts (WebFetch):
- Sanction: **remark + administrative fine SEK 500,000,000** (~USD 46m).
- Decision date: **11 Dec 2024**.
- Investigation period: **1 Apr 2021 - 31 Mar 2022**.
- Deficiencies: general risk assessment had "significant deficiencies" and "has not contained any assessments of how the bank's products and services could be used for money laundering or terrorist financing"; bank lacked procedures/guidelines capturing all situations for when due diligence should be taken for customers using **Klarna's invoice product**.
- Warning/authorisation-withdrawal deemed unnecessary given financial position.
- **No mention of "model risk management" in FI's own press release** (verified by WebFetch: "No mention of model risk management procedures appears in this document").
Supports JSON: Klarna amount/date/period/deficiencies; and the caveat that "no model-risk-management procedures" is interpretive commentary, not FI wording.

Secondary corroboration: paymentexpert.com (SEK 500m penalty), fintechfutures.com (~$46m), OCCRP.

---

## 3. Ikano Bank AB — FI decision (17 Jun 2026)

### Source: Finansinspektionen (primary)
URL: https://www.fi.se/en/published/sanctions/financial-firms/2026/ikano-bank-receives-a-remark-and-an-administrative-fine/
Excerpts (WebFetch):
- Sanction: **remark + SEK 140,000,000** (~USD 15m / ~EUR 12.8m).
- Decision date: **17 Jun 2026**.
- Deficiencies: no separate, comprehensive, realistic assessment of how corporate products could be misused for TF; failed to consider corporate-customer risk factors; did not consider authority information on risks/methods; risk assessment could not serve as basis for procedures/guidelines; did not apply necessary enhanced customer due diligence for high-risk customers.
- Under AML/CTF Act (2017:630).
Supports JSON: Ikano amount/date/deficiencies.
Secondary: ComplyCube, Law360 (SEK 140m / $14.9m), grcreport (EUR 12.8m). Note task hinted this as recent; actual decision is 2026.

---

## 4. Norion Bank AB — FI decision (28 May 2026)

### Source: Finansinspektionen (primary)
URL: https://www.fi.se/en/published/sanctions/financial-firms/2026/remark-and-administrative-fine/
Excerpts (WebFetch):
- Sanction: **remark + SEK 90,000,000** (~USD 8.3m / ~EUR 8.33m).
- Decision date: **28 May 2026**.
- Deficiencies: did not take necessary measures to assess whether medium/high-risk customers' beneficial owners were PEPs (or PEP family/known associates); did not apply enhanced CDD to obtain fuller info on high-risk customers' business activities / financial situation / source of funds.
- Under AML/CTF Act (2017:630).
Supports JSON: Norion amount/date/PEP-UBO-EDD deficiencies.
Secondary: Reuters/TradingView ("warning, SEK 90m penalty"), AML Intelligence (EUR 8.33m), grcreport ($8.3m). Note: one secondary source says "warning"; FI primary says "remark" — remark used in JSON.

---

## 5. Avida Finans AB — FI decision (~12 Nov 2025)  [NOT AML]

### Source: Finansinspektionen (primary)
URL: https://www.fi.se/en/published/sanctions/financial-firms/2025/avida-finans-receives-a-remark-and-administrative-fine/
Excerpts (WebSearch snippet of FI page + mondovisione dated 20251112):
- Sanction: **remark + SEK 20,000,000**.
- **This is a Consumer Credit Act (2010:1846, ss.6 and 12) creditworthiness matter — NOT anti-money laundering.**
- FI found lack of coordination between application form and creditworthiness assessment led to loans paid to **at least 34 consumers** whose finances did not support them.
- Scope: loans granted weeks 24, 25, 29, 30 of 2024.
Supports JSON: Avida amount + the correction that it is consumer-credit, not AML. IMPORTANT correction to the task's framing.

---

## 6. JAK Medlemsbank — FI decision (18 Jun 2020)

### Source: Finansinspektionen (primary)
URL: https://www.fi.se/en/published/sanctions/financial-firms/2020/jak-medlemsbank-receives-a-remark-and-an-administrative-fine/
Excerpts (WebFetch):
- Sanction: **remark + SEK 1,600,000**.
- Decision date: **18 Jun 2020** (2020-06-18). Note: this is a 2020 case, not part of the 2023-26 wave, but included for comparison.
- Deficiencies: significant deficiencies in general risk assessment; multiple CDD breaches incl. failure to identify/verify customers in many cases; failure to store CDD records.
- Sanction limited to remark partly due to relatively extensive remediation JAK had taken/committed to.
Supports JSON: JAK amount/date/deficiencies.

---

## 7. Swedbank — renewed CDD review (2023-2025, ongoing)

### Source: Fincrime Central (secondary/industry)
URL: https://fincrimecentral.com/swedbank-investigation-finansinspektionen-cdd/
Also: VinciWorks, Global Banking & Finance, MarketScreener, GRIP.
Excerpts (WebSearch):
- FI opened a NEW investigation into whether Swedbank met Swedish AML CDD and customer-knowledge requirements.
- Scope covers conduct **1 Dec 2023 - 30 Nov 2025**.
- Focus: customer/beneficial-owner identification & verification, purpose/nature of relationship, risk-rating + EDD, keeping info current via trigger events/periodic review, monitoring & escalation of unusual/suspicious behaviour.
- Prompted by information from ongoing supervision.
- Follows **U.S. DOJ closing its Swedbank probe in January 2026 without enforcement.**
- FI states AML/CTF is a 2026 supervisory priority.
- No fine as of research date (live review).
- Prior Swedbank sanction: warning + SEK 4 billion (2020).
Supports JSON: Swedbank renewed review scope/dates/status. Marked interpretive (secondary tier) in uncertain.

---

## Cross-check: FI sanctions register (index)
URL: https://www.fi.se/en/published/sanctions/financial-firms/
Used to confirm existence/placement of each decision.

## Uncertainty summary (fields marked [uncertain] in JSON)
- regulatory_status_and_dates: some decision dates for the 2026 Ikano/Norion cases and the Avida date rely partly on secondary confirmation; Swedbank review is ongoing.
- quantitative_benchmarks: Danske DOJ vs coordinated totals reported with differing offsets across sources; SEK->USD/EUR conversions approximate.
- key_facts: the "model risk management" framing for Klarna is interpretive (not FI's own wording); Swedbank review scope from secondary sources.
