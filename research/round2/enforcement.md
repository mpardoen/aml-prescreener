# Enforcement decisions: corrected section (round 2)

Built from `tasks/01`-`04` findings (quotes with page locators are in each `findings.jsonl`). All decisions are by Finansinspektionen (FI), in Swedish; no English decision PDF was found. Agents restored Swedish diacritics in quotes by hand because the first corpus conversion lost them; the task 16 re-check found every sampled quote present in its source.

## Inventory (task 01)

| Date | Bank | FI dnr | Law | Sanction | Subject | AML? |
|---|---|---|---|---|---|---|
| 2020-03-19 | Swedbank | 18-21044 / 19-7504 | LBF 15:1, 15:7 | Warning + SEK 4bn | Governance and control of AML in Baltic subsidiaries; Swedish AML compliance | Yes |
| 2020-06-25 | SEB | 19-8698 | LBF 15:1, 15:7 | Remark + SEK 1bn | AML governance and control of Baltic subsidiaries | Yes |
| 2024-12-10 | Klarna Bank | 22-11505 | LBF 15:1, 15:7; breaches of lag (2017:630) | Remark + SEK 500m | General risk assessment, CDD procedures, model risk management | Yes |
| 2023-03-14 | Swedbank | 22-18430 | LBF 15:1, 15:7 | Remark + SEK 850m | Internal control, IT incident April 2022 | No |
| 2024-09-02 | Swedbank | 24-8984 | LHF (1991:980) 6:3a | SEK 50,000 | Late flagging | No |
| 2025-05-13 | Swedbank | 24-5729 | Säkerhetsskyddslagen (2018:585) 7:1, 7:4 | SEK 12.5m | Security-protection analyses | No |

`swedbank_fi_decision_translation.md` and `beslut-swedbank-24-5729.pdf` in the repo are the last row, not an AML case.

Not opened: older SEB decisions (2010 SEK 2.5m, 2011 SEK 2m custody, 2017 SEK 12m transaction reporting). No per-year sweep of FI's lists for 2021-2026 was done.

## What the three AML decisions find

| Topic | Swedbank 2020 (task 02) | SEB 2020 (task 03) | Klarna 2024 (task 04) |
|---|---|---|---|
| Entity / period | Swedish business 2018-04-01..2018-11-28 (PEP and private-banking samples, 30 each); Baltic subsidiaries 2015..Q1 2019, assessed at parent level | Parent-level control of SEB Pank, SEB banka, SEB bankas; 2015..Q1 2019 | Klarna Bank AB; risk assessment 2021-09-27..2022-03-31; CDD and models 2021-04-01..2022-03-31 |
| (a) Transaction monitoring, calibration | **Findings.** 12 scenarios (+4 PEP) applied to all groups, no comparison with customer's own history or stated purpose, risk class not used in monitoring. 4 kap. 1 § st. 1 and 2 PML (pp. 69-73) | No finding on thresholds or calibration. Board and CEO did not act on repeated control-function reports of scenario gaps and backlogs: SRK 6:7 (p. 41) | Not examined |
| (b) Alert handling, documentation | No finding | Backlogs reported 2016-2018; no finding on alert documentation | Not in decision |
| (c) Risk classification | **Finding.** Model omitted high-risk industries and products (2 kap. 3 § PML); not validated (6 kap. 16 § FFFS 2017:11; 6 kap. 1 § st. 2 PML) (pp. 64-68) | No consolidated risk assessment before Dec 2017 (LBF 6:2, tillsynslagen 3:4) | General risk assessment did not analyse how products can be exploited, nor the 61 STRs (2 kap. 1-2 §§ PML, pp. 5-11) |
| (d) Resources, competence | Baltic only: SRK 6:3 and related (pp. 46-53) | Insufficient resources 2016-2018 (SRK 6:3, p. 46); TM inside compliance breached independence (SRK 6:6) | Not in decision |
| (e) Investigation quality, FIU reporting | No finding (principle stated pp. 11, 68) | No finding | Only that STR information was unused in the risk assessment (p. 10) |
| Models | Validation required before use or material change | n/a | CDD-trigger criteria are a "model"; no model risk management routine (6 kap. 1 § st. 2 PML, p. 20) |

## What this means for citing the first report
- None of the three decisions contains a finding on alert-handling documentation or the quality of STR investigations. Statements to that effect need another source.
- SEB and the Baltic part of Swedbank are parent-governance cases decided under LBF and FFFS 2014:1, not direct tests of Swedish monitoring rules. Swedbank's Swedish-business part is the only direct monitoring finding.
- The Klarna decision is about risk assessment, CDD and model risk management, not transaction monitoring.

## Caveats
- Page numbers are as printed; Swedbank annex 2 is unpaginated in the text (task 16).
- Swedbank 6 kap. 7 § SRK breach finding is on p. 50, not p. 49 (task 16).
- Task 04 flags a probable cross-reference slip in the Klarna decision (section 3.2.2 vs 3.3.2).
