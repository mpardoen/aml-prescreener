# Task 14: sample re-check

Written by the orchestrator from the agent's final report; the agent wrote only `state.json`.
28 findings (seeded random 10% of 274 from tasks 01-13) checked against their sources with about
32 fetches. The key from sample number to task and line is in
`../../../round4-keys/task14-sample-key.json`.

## Result

- 27 of 28 quotes were found at the cited source. One was not (#9).
- 17 fully confirmed: #1, #3, #4, #7, #11, #12, #13, #14, #15, #18, #19, #20, #21, #23, #24, #25, #28.
- 11 with a reservation, listed below.

## Reservations

| # | Task, line | Issue |
|---|---|---|
| 9 | 04, 15 | Quote is not in the cited page (data.public.lu describes only Lex). It is the agent's own search-summary sentence; the other MCP servers named were not opened. Do not use |
| 2 | 04, 14 | lagen.nu document counts match the API response exactly; the date, the three CELEX resolutions and the FFFS 2021:32 identifier are not in that response and were not checked |
| 22 | 04, 5 | se-eli-mcp: README, licence and release v0.3.3 (2026-08-24) confirmed; creation date and star count not checked; "no as-of-date" rests only on the README not mentioning one |
| 16 | 02, 13 | LazyGraphRAG "700 times lower query cost" holds for one configuration and for global queries; the claim states it without that condition |
| 26 | 03, 10 | PwC paper's own cost figures are inconsistent: $30.62 per 10-K in Table 1 against $6.12 and $0.97 in Tables 2 and 3. Both are in the finding without comment |
| 17 | 10, 10 | ICAIL German-statute study: statistics match, but "peer-reviewed" is not confirmed by the PDF ("In Proceedings of ICAIL 2026", v2 2026-09-25); per-model ranges only partly checked |
| 27 | 13, 9 | FI FFFS page: absence of consolidated text, API and reuse statement holds only for the extracted page text; PDFs not opened |
| 10 | 10, 4 | Confirmed; "same preprint" is ambiguous (arXiv 2608.06305 is the cited URL) |
| 5, 6, 8 | 07 | Licence strings differ in case from the source (`apache-2.0`, `cc-by-nc-4.0`); parameters, dates and input limits match |
| 11, 14, 18, 25 | 07 | The "quote" field is a description of JSON result files, not source text; the scores were re-read from the MTEB results repo and match (one rounding: 70.81 given as 70.8) |
| 21 | 08, 10 | Quote is stitched from separate passages with "..."; each part is present |

## Not checked

The three CELEX resolutions and FFFS 2021:32 (#2); creation date and star count (#22).
