# Open items from round 2, claim verification, and what is still open (round 3, gaps G12-G13)

Built from tasks 18-21, plus the reconciliation of conflicts between tasks.

## 1. Swedish law as it stood on a past date (task 18)

No official source returns a statute (SFS) or FI regulation (FFFS) as of a given date.

| Source | Holds | Machine access |
|---|---|---|
| Riksdagen open data | Current consolidated text only; amending acts return 404 | JSON, XML, text |
| Regeringskansliet SFSR | Register of every amendment with in-force date and scope; full text current only | Web pages; no API found |
| svenskforfattningssamling.se | Authentic PDFs of each act from 2018-04-01; no consolidation | PDF |
| lagen.nu (private, secondary) | Per-amendment versions of the whole law at `/2017:630/konsolidering/<SFS no>`; versions endpoint with `ikraft` dates; bulk NDJSON; git repo | JSON API |
| FI FFFS register | Original, each amending PDF, one current consolidated PDF | PDF |

- Test passed: both wordings of 4 kap. 9 § lagen (2017:630) were retrieved (SFS 2021:903 wording for 2022-06-01; SFS 2022:1537 wording for 2023-06-01). The later one's first paragraph is confirmed in the authentic PDF; the earlier one rests on lagen.nu.
- lagen.nu lists versions by SFS number; sort on `ikraft`. It omits SFS 2019:774, which SFSR lists; reason unknown.
- FFFS: a past state must be rebuilt from the original plus amendments (2019:28, 2021:37, 2024:4).

**Effect on the round-2 recommendation (orchestrator's):** option A (versioned file tree) remains feasible. EU texts come versioned from Cellar; Swedish statutes from lagen.nu, cross-checked against SFSR dates; FFFS 2017:11 by hand (three amendments). The corpus gathered so far (39 documents in `round3/corpus/`: 28 FI decisions, the bill, AMLR, AI Act, two AMLA drafts, five Finanspolisen and risk-assessment reports) is roughly 1.7m tokens, estimated as characters divided by four. That confirms round 2's assumption that whole-corpus loading is not an option.

## 2. Reuse terms (task 19)

| Body | Terms |
|---|---|
| FATF | CC BY 4.0 for written content; cite "[FATF (month, year), Title, URL]"; excerpts not out of context; no implied endorsement |
| EUR-Lex | Legal documents reusable for commercial or non-commercial purposes (Decision 2011/833/EU); consolidated texts CC BY 4.0; only the Official Journal is authentic |
| Polismyndigheten | No open licence; parts of text may generally be used, but the authority asks to be contacted first; images need permission |
| lagen.nu | Operator's statement that state legal text and authority decisions are outside copyright; reuse encouraged |
| Egmont, Wolfsberg, Regeringskansliet | Not found |

Round 2 already had: FI free reuse with citation; EBA with acknowledgement; AMLA non-commercial with attribution.

## 3. Claim verification (task 20; two passes, 70 calls, 12 of 22 claims with a verdict)

| # | Claim | Verdict |
|---|---|---|
| 1 | FI published English summaries of the 2020 Swedbank and SEB decisions | Supported; the pages also link full English decision PDFs (not opened). Round 2 reported no English decision PDFs: check |
| 2 | A FATF report dedicated to cash-intensive businesses | None found |
| 3 | FinCEN: who, what, when, where, why, how | Differs: five elements; "how" is "also important" |
| 4 | PwC 90-95% false positives | Unverified in two rounds (403) |
| 5 | Finanspolisen 2025: 76,098 reports, 66,341 + 9,757, 11,632 rejected transactions, 133 orders | Supported exactly |
| 6 | Finanspolisen professional money launderers report, August 2024 | Probably wrong: March 2024 (snippet, not opened) |
| 7 | Crypto report of 2024-09-23 with convictions of SEK 30.3m and 74m | Not found; the 2024 annual report cites a different crypto case |
| 9 | EBA July 2025 opinion: 55% and 32% | Supported with differences: 55% "significant or very significant" (RegTech outsourcing), 32% "significant" (concentration); EBA/Op/2025/10 paras 44-45 |
| 10 | EY 2025: about 30% of Nordic banks use AI in monitoring | Supported from an EY article of 2025-11-12; survey not opened |
| 11 | Wolfsberg Parts I and II: quality of leads over volume | Partly: Part I criticises quantity metrics; that wording not found; Part II not opened |
| 12 | FATF financial-inclusion guidance, June 2025 | Page exists; date not seen |
| 13 | FATF 2021: fewer false positives is ML's greatest advantage | Differs: the "greatest advantage" is learning from existing systems (para 79) |
| 14 | AI Act Annex III 5(b) wording | Supported exactly against the Cellar text. Closes round 2's caveat |
| 15 | Prop. 2025/26:129 adopted, in force 2026-07-01 | Adopted (FiU35); date is the bill's proposal; SFS not checked |
| 19 | FI's Swedbank due-diligence review still open | Not confirmed |
| 21 | Ikano SEK 140m, Norion SEK 90m, JAK SEK 1.6m | Ikano and Norion confirmed by task 20; JAK confirmed by task 05 (dnr 19-2342, 2020-06-17). All three supported |
| 8, 16, 18, 20, 22 | Mule commission and ages; Commission adoption of AMLA standards; AI Act guidelines still draft; no Swedish bill yet; the quoted "case-handling documentation" sentence | Not checked |
| 17 | No final AMLA guideline under Art. 26(5) | Not checked by task 20; task 02 found none as of 2026-10-13 |

## 4. Sample re-check (task 21)

46 findings (seeded random 10% of 455 from tasks 01-19) checked against their sources: every quote is present. Eleven have locator or scope issues and should not be cited as written; they are listed in `tasks/21/summary.md` and noted in the other three synthesis files where they matter. The key from sample number to task and line is in `../round3-keys/task21-sample-key.json`.

## 5. Corrections to the project documents (orchestrator's list)

`docs/elin-persona-use-case.md`:
- "90-95% of alerts are false positives", "20-45 minutes per alert", "70% of hours": no measured source; mark as assumptions.
- "FI has fined Swedish banks for inadequate alert handling (Swedbank 4bn, SEB 1bn)": replace with Trustly 2022, Länsförsäkringar Bank 2022 and the SEB order of 2020.
- "Mandatory even to close an alert as no suspicion": cite AMLR Art. 77(1)(b) from 2027-07-10; today 5 kap. 3 § p. 1 and Trustly.
- "Must not auto-close alerts. A human disposition is a regulatory requirement": restate as a design choice supported by draft paras 78-79 and Spar Nord, not as a legal rule.
- "FATF report on money laundering through cash-intensive businesses": no such dedicated report.
- "SAR to Finanspolisen": the compliance officer sends the report under AMLR Art. 69(6).

`docs/aml-triage-go-no-go-onepager.md`:
- Section 2: no existing generator fits; see `build-inputs.md` section 1.
- Section 3: thresholds are not published anywhere; see `analyst-world.md` section 3.
- Section 6: definitions in `build-inputs.md` section 5.

## 6. Still open after round 3

- Final AMLA guideline under Art. 26(5) (expected Q4 2026) and whether paras 75-79 survive.
- AMLA draft implementing standard, Annex I field list (not in the corpus).
- Measured Swedish alert statistics; FI holds them unpublished (a request under offentlighetsprincipen is possible).
- Claims 4, 7, 8, 16, 18, 19, 20, 22 above.
- BaFin, DNB (Netherlands), ACPR on automated alert handling.
- Rule catalogues of Marble, Tazama, Jube.
- English FI decision PDFs for Swedbank and SEB 2020.
- Why lagen.nu omits SFS 2019:774.

## Run notes

21 tasks, 2026-10-13 19:30 to about 23:50, across one usage reset. Budget exhausted in tasks 04, 09, 10, 12, 13, 18, 19, 20; tasks 04 and 20 were relaunched once with extra calls. `summary.md` for tasks 07, 15, 18, 19 was written by the orchestrator from the agent's report because the agent's file write was refused.
