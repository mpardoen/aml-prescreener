# Part B: what the test showed (2026-10-18)

32 questions, 1,678 units, eleven retrieval arms, all on the developer's machine (RTX 4070 SUPER,
Ollama 0.40.5, LanceDB 0.40.0). Full tables in `results/summary.md`; every result list in
`results/runs.jsonl`. "Strict" means the right provision **and** the version in force on the
question's date. Interpretation below is the orchestrator's.

## Headline numbers

| Arm | Strict hit@1 | Strict hit@5 | Strict hit@10 |
|---|---|---|---|
| Keyword only, date filter | 9 | 14 | 17 |
| bge-m3 only, date filter | 7 | 12 | 17 |
| Qwen3-Embedding-4B only, date filter | 15 | 22 | 27 |
| Hybrid bge-m3, date filter | 9 | 15 | 20 |
| Hybrid Qwen3-Embedding-4B, date filter | 13 | 24 | 26 |
| Hybrid Qwen3-Embedding-4B, date filter, catalogue only | 19 | 25 | 30 (all 30 questions whose answer is in the catalogue) |
| Hybrid Qwen3-Embedding-4B, date filter, two lanes | 20 | 23 | 27 |

Two lanes = five results from binding texts and guidance (Swedish act, FFFS, AMLR, AMLA draft),
five from decisions and the bill, ranked separately. Scored by lane (`lanes.py`): Qwen finds the
answer in its lane for 27 of 32 questions, first in its lane for 22; bge-m3 27 and 19.

Time per query: embedding 21 ms (bge-m3) or 37 ms (Qwen), search 3-38 ms. Building the index
took about 11 minutes for Qwen on 1,678 units; the index is 26 MB plus 24 MB of cached vectors.

## What it means

1. **Qwen3-Embedding-4B beats bge-m3 clearly** on this set (strict hit@5 22 against 12 alone,
   24 against 15 in hybrid), on Swedish and English questions alike. Round 4 had no Swedish legal
   measurement for either; this is the first, on 32 questions.
2. **Keyword search alone is weak** (14 of 32): Swedish inflection, no stemming, and English
   questions about Swedish text. In hybrid it adds little to Qwen at hit@5 (+2) and costs at
   hit@1.
3. **The date filter matters less than expected for versions and more for eras.** Without it,
   Qwen put a wrong version first twice and fell from 27 to 22 at hit@10; most of the loss is
   AMLR articles returned for dates before 2027-07-10 and the reverse. Only four questions
   target a section with several versions (Q03, Q04, Q31, Q32), so version selection itself is
   thinly tested.
4. **The bill drowns the provisions.** 1,022 of the 1,678 units are bill pages. In a single
   ranked list they push statutes out of the top 10 (Q07, Q11 found nothing in plain hybrid).
   Separating binding texts from supporting material fixed both (rank 1). This is a design
   choice for B, not a model limit.
5. **The catalogue helps the narrative path and fails outside it, as expected.** Restricted to
   66 catalogue rows, the hybrid finds all 30 in-catalogue answers within 10 and 19 at rank 1, and
   by construction nothing for Q31-Q32.
6. **English questions about Swedish-only text are the main weakness.** Q03 and Q04 (tipping-off
   before 2027) fail in every general arm: the Swedish act exists only in Swedish ("röja",
   "tystnadsplikt"), and the English AMLR article that matches is correctly excluded by the date
   filter. Fix candidates: an English gloss stored with each Swedish unit (the catalogue already
   needs one), or translating the query before search.
7. **Remaining misses are near misses.** Q08 returned the sibling 5 kap. 4 § (retention beyond
   five years) instead of 5 kap. 3 §; Q15 returned Art. 69 (the assessment) instead of Art. 77
   (the record of it); Q21 says "backlog" where the guideline says "accumulation of pending
   monitoring outputs".

## Recommended settings for B (orchestrator's)

- Qwen3-Embedding-4B, hybrid with keyword search, hard date filter, two lanes.
- English gloss per Swedish unit, starting with the catalogue rows; re-test Q03-Q04.
- Catalogue-only search for the narrative tool's citations, with a fallback to the full index
  when the catalogue returns nothing above a score threshold (threshold not yet tested).
- Next tests: more questions on multi-version sections; the citation checks after generation;
  a local answering model on top.

## Limits of this test

- 32 questions, written by the orchestrator from rounds 2-3, not yet reviewed by the user
  (`review-questions.md`).
- One gold provision set per question; a defensible alternative answer counts as a miss.
- Simplifications in the base data are listed in `README.md` (version dates, the assumed
  2027-07-09 end of the Swedish act, FFFS gap 2020-2024).
