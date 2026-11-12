# What the law and supervisors require of alert handling (round 3, gaps G1-G4)

Built from tasks 01-09 (quotes and locators are in each `tasks/<id>/findings.jsonl`). "Alert" is used here for what the AMLA draft calls a "monitoring output". Nothing below is an interpretation by the agents; where this document draws a conclusion it says so.

## 1. Which rule applies on which date

| Period | Rules | Source |
|---|---|---|
| Until 2027-07-09 | Lagen (2017:630) and FFFS 2017:11 | Round 2 task 09; task 03 |
| From 2027-07-10 | Regulation (EU) 2024/1624 (AMLR), directly applicable (Art. 90) | Task 01 |
| Soft law, not yet final | AMLA draft guidelines under Art. 26(5) AMLR, consultation paper of 2026-06-03; final expected Q4 2026, not published as of 2026-10-13 | Task 02 |

## 2. Requirement by requirement

| Topic | Today (Sweden) | From 2027-07-10 (AMLR) | AMLA draft guideline (all "should") |
|---|---|---|---|
| Monitoring | 4 kap. 1 § | Art. 26(1); stays mandatory under simplified due diligence, Art. 33(1) | Paras 44, 48-50, 53: scenarios defined, calibrated to the customer's baseline, documented, tested; defaults not used without a documented assessment |
| Examining a deviation | 4 kap. 2 § | Art. 34(2), Art. 69(2); the entity "may prioritise" (69(2)) | Para 75: assessed "without undue delay, prioritised based on risk", escalated to staff with customer knowledge |
| Record of the examination, also when no report is filed | No express duty in 4 kap. 2 §. Indirect: 5 kap. 3 § p. 1 (five-year retention of records of measures under 4 kap. 2 §; prop. 2016/17:173 p. 544). No content or form prescribed | **Express:** Art. 77(1)(b): "a record of the assessment undertaken pursuant to Article 69(2), including the information and circumstances considered and the results of such assessment, whether or not such assessment results in a suspicious transaction report". Not to be redacted | Para 75: able to explain on request how each output was "assessed, escalated and acted upon", with the documented rationale |
| Form and retention | FFFS 2017:11 5 kap. 1 §: secure, electronic or paper, easy to retrieve. Five years; up to ten (5 kap. 4 §) | Five years, plus five on request (Art. 77(3)) | n/a |
| Backlog | No rule; FI findings on procedures (see 3) | No article | Para 76: mechanisms to address accumulation of pending outputs. No time limit is set anywhere |
| Automated closing | No rule | Art. 76(5): automated or AI-based decisions allowed if (a) data limited to Chapter III data, (b) meaningful human intervention for decisions on entering or keeping a relationship, occasional transactions, and the extent of due diligence, (c) customer may obtain an explanation and challenge (not for Art. 69 reports) | Para 78: only where automated analysis shows no suspicious or unusual activity "or other material ML/TF risk indicators", and not for higher-risk customers. Para 79: decision logic understood and documented; "effective human oversight, including periodic validation through sampling" |
| Report to the FIU | 4 kap. 3 §, without delay | Art. 69(1)(a) promptly; sent by the compliance officer (69(6)) | Para 57 |
| Refrain | 3 kap. 3 § | Art. 71 | n/a |
| Tipping-off | 4 kap. 9 § | Art. 73(1) | n/a |
| Models, ML | 6 kap. 1 § PML; FFFS 2017:11 6 kap. 15-16 §§ (model risk, validation before use and after material change) | No article; no standard delegated for Art. 76(5) | Paras 87-91, 94-95: AI is not itself evidence of effectiveness; explainable to authorities; no reliance on opaque third-party tools for material functions; drift; no discrimination |
| Test data | No rule | No article | Para 82: testing "should, where appropriate, rely on synthetic or anonymised data" |
| Outsourcing | n/a | Art. 18: full liability stays; FIU reporting and approval of detection criteria cannot be outsourced (18(3)) | n/a |

**Reading of Art. 76(5) (orchestrator's, not sourced):** point (b) lists the decisions that need human intervention. Closing an alert and deciding to report are not in that list. The limit on automated closing therefore comes from the draft guideline (paras 78-79), not from the regulation. Task 01 flags the same point as an open question.

## 3. Enforcement that concerns alert handling

Task 05 inventoried 26 FI sanction decisions on anti-money-laundering rules from 2015 to 2026-10-13 (list with dnr and PDF links in `tasks/05/summary.md`). The ones with findings on alerts:

| Decision | Finding on alerts | Provision |
|---|---|---|
| Handelsbanken and Nordea, 2015-05-18 (old act 2009:62) | Alerts dismissed without documented analysis or reasoning (task 03) | 2009 regime; the provision relied on has no counterpart in FFFS 2017:11 |
| SEB order, 2020-06-25, FI ref. 18-19413 (task 06) | 53 of 60 scenarios suppressed themselves for a customer for 1 day to 12 months after an alert, regardless of investigation. Ordered: no suppression before the bank has assessed that reasonable grounds for suspicion do not exist | 4 kap. 1 § PML |
| Trustly, 2022-02-22, SEK 130m (task 08) | 7 of 10 sampled alerts dismissed with the same generic comment as the only documented step; 8 of 10 inadequately examined (pp. 38-39) | 4 kap. 2 § PML |
| Länsförsäkringar Bank, 2022-12-13, SEK 90m (task 07) | Procedures lacked detail on alert handling, prioritisation, time frames and quality checks (pp. 11-13). Scenarios ignored customer knowledge and risk class; no validation after all scenarios were replaced. Staff handled the generated alerts appropriately (p. 16) | 2 kap. 8 §; 4 kap. 1 §; 6 kap. 1 § PML; FFFS 2017:11 6 kap. 15-16 §§ |

Nordic supervisors (task 09, full texts opened):

| Decision | Finding |
|---|---|
| Spar Nord, Danish FSA report 2023-12-15 | Order to clear the alarm backlog. A machine-learning tool handled alarms inconsistently and wrongly; ordered to reopen every alarm it handled without manual review, Q3 2022 to Q2 2023, and to set procedures and controls for the tool |
| Arbejdernes Landsbank, Danish FSA 2023-05-22 and June 2025 | Backlog order; alarms not sufficiently investigated or recorded |
| Danske Bank, Danish FSA 2020-11-30 | Order to investigate alarms in good time and clear the backlog |
| DNB, Norway 2021-04-30, NOK 400m | Investigations insufficient to dispel suspicion |
| Komplett Bank 2019 (NOK 18m), Santander Consumer Bank 2019 (NOK 9m), Norway | Hits checked up to five months late; undocumented spot checks; late investigations |

No decision, Swedish or Nordic, was found with a finding on the quality of reports sent to the FIU.

## 4. Other supervisors on machine scoring and closing (task 04)

- No EBA, FI or FATF text expressly permits or forbids machine scoring, suppression or automatic closing. The AMLA draft is the only primary text that addresses closing.
- Czech National Bank 2023 benchmark: closing an alert without a reconstructable reason is imprudent.
- FATF 2021: keep a human-analysis element for alerts and higher-risk areas; "alert scoring" listed as a use.
- Wolfsberg 2022 principles and 2025 Part II: responsibility stays with the institution; validate regularly; explainability of alerts.
- FCA (FCG 3.2): names ML "to triage existing alerts"; asks firms to justify automated triage. Guidance only.
- MAS December 2024 information paper: human-in-the-loop as a mitigant. Not specific to money laundering.
- FinCEN v. U.S. Bank (2018): fixed alert caps; below-threshold testing showed about a 50% report rate. Not machine learning.

**Conflict between tasks:** task 04 reports no EU enforcement on automated closing; task 09 found one (Spar Nord). The Spar Nord quote is in `tasks/09/findings.jsonl` from the opened report, so task 04's "not found" reflects its search, not an absence.

## 5. What this changes in the project documents (orchestrator's conclusions)

- "A disposition note is mandatory even to close an alert": supported from 2027-07-10 by AMLR Art. 77(1)(b). Under current Swedish law it rests on 5 kap. 3 § p. 1 plus the Trustly finding, with no prescribed content.
- "Must not auto-close alerts. A human disposition is a regulatory requirement": too strong. No binding rule says so. The draft guideline allows automated closing under conditions; Spar Nord shows what happens when the conditions are not met. A tool that ranks and drafts but leaves the decision to the analyst is outside both.
- "FI fined Swedbank and SEB for inadequate alert handling": not what those two fine decisions say (round 2). The Swedish decisions to cite for alert handling are Trustly 2022, Länsförsäkringar Bank 2022 and the SEB order of 2020.
- Ranking alerts by risk matches draft para 75 ("prioritised based on risk") and AMLR Art. 69(2) ("may prioritise").

## Caveats

- Draft guideline paragraph numbers may change in the final text. Both quoted segments cited as pp. 41-42 by one finding are on PDF p. 42 (task 21).
- Task 21 item 3: the Art. 18(2) finding quotes only the liability sentence.
- Not retrieved: BaFin, DNB (Netherlands), ACPR, FINTRAC texts; final MAS guidelines; Irish, Lithuanian and German (N26) decisions; Finnish cases (none found).
- Task 05 swept only FI's "Finansiella företag" listing. Safello 2015 is an image-only PDF.
- Task 20 saw press snippets from July 2026 mentioning a SEK 4bn Swedbank sanction. Task 05 found no 2026 Swedbank decision in FI's listing; unresolved, probably the 2020 decision.
