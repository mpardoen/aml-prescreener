# Part B results

32 questions; top 10 results per arm. Strict = right provision and the version in force on the question's date.

| Arm | Strict hit@1 | Strict hit@5 | Strict hit@10 | Provision hit@5 (any version) | Wrong version first (of hits) | Median search ms |
|---|---|---|---|---|---|---|
| keyword, no date | 9/32 | 13/32 | 17/32 | 13/32 | 0/17 | 3 |
| keyword + date | 9/32 | 14/32 | 17/32 | 14/32 | 0/17 | 3 |
| bge-m3, no date | 7/32 | 12/32 | 16/32 | 14/32 | 2/18 | 7 |
| bge-m3 + date | 7/32 | 12/32 | 17/32 | 12/32 | 0/17 | 8 |
| qwen3-4b, no date | 13/32 | 20/32 | 22/32 | 22/32 | 2/23 | 16 |
| qwen3-4b + date | 15/32 | 22/32 | 27/32 | 22/32 | 0/27 | 18 |
| hybrid bge-m3 + date | 9/32 | 15/32 | 20/32 | 15/32 | 0/20 | 10 |
| hybrid qwen3-4b + date | 13/32 | 24/32 | 26/32 | 24/32 | 0/26 | 19 |
| hybrid qwen3-4b + date, catalogue only | 19/32 | 25/32 | 30/32 | 25/32 | 0/30 | 18 |
| hybrid bge-m3 + date, two lanes | 17/32 | 23/32 | 27/32 | 23/32 | 0/27 | 19 |
| hybrid qwen3-4b + date, two lanes | 20/32 | 23/32 | 27/32 | 23/32 | 0/27 | 38 |

Query embedding, median ms: bge 21, qwen 37

## Strict hit@5 by question group

| Arm | date-dependent | narrative | precedent | lookup | Swedish questions | English questions | gold outside the catalogue |
|---|---|---|---|---|---|---|---|
| keyword, no date | 4/15 | 2/6 | 1/3 | 6/8 | 4/11 | 9/21 | 0/2 |
| keyword + date | 4/15 | 3/6 | 1/3 | 6/8 | 4/11 | 10/21 | 0/2 |
| bge-m3, no date | 4/15 | 1/6 | 3/3 | 4/8 | 3/11 | 9/21 | 0/2 |
| bge-m3 + date | 4/15 | 1/6 | 3/3 | 4/8 | 3/11 | 9/21 | 0/2 |
| qwen3-4b, no date | 7/15 | 4/6 | 3/3 | 6/8 | 6/11 | 14/21 | 0/2 |
| qwen3-4b + date | 9/15 | 4/6 | 3/3 | 6/8 | 6/11 | 16/21 | 2/2 |
| hybrid bge-m3 + date | 5/15 | 3/6 | 3/3 | 4/8 | 3/11 | 12/21 | 0/2 |
| hybrid qwen3-4b + date | 9/15 | 5/6 | 3/3 | 7/8 | 7/11 | 17/21 | 1/2 |
| hybrid qwen3-4b + date, catalogue only | 9/15 | 5/6 | 3/3 | 8/8 | 10/11 | 15/21 | 0/2 |
| hybrid bge-m3 + date, two lanes | 13/15 | 4/6 | 0/3 | 6/8 | 9/11 | 14/21 | 2/2 |
| hybrid qwen3-4b + date, two lanes | 12/15 | 4/6 | 0/3 | 7/8 | 8/11 | 15/21 | 2/2 |

## Per question: rank of the first strict hit (- = not in top 10)

| Question | keyword, no date | keyword + date | bge-m3, no date | bge-m3 + date | qwen3-4b, no date | qwen3-4b + date | hybrid bge-m3 + date | hybrid qwen3-4b + date | hybrid qwen3-4b + date, catalogue only | hybrid bge-m3 + date, two lanes | hybrid qwen3-4b + date, two lanes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Q01 (date, en, 2026-03-02) | - | - | 9 | 9 | 3 | 1 | - | 3 | 6 | 3 | 1 |
| Q02 (date, en, 2028-03-01) | 1 | 1 | - | - | - | - | 2 | 3 | 2 | 3 | 3 |
| Q03 (date, en, 2022-06-01) | - | - | - | - | - | - | - | - | 9 | - | - |
| Q04 (date, en, 2023-06-01) | - | - | - | - | - | - | - | - | 9 | - | - |
| Q05 (date, en, 2027-09-01) | - | - | 1 | 1 | 1 | 1 | 1 | 4 | 1 | 1 | 2 |
| Q06 (date, sv, 2025-05-01) | - | - | 8 | 8 | 1 | 1 | - | 3 | 1 | 1 | 1 |
| Q07 (date, sv, 2028-05-01) | - | - | - | - | - | 9 | - | - | 1 | 1 | 1 |
| Q08 (date, sv, 2026-01-15) | - | - | - | - | - | 10 | - | - | 7 | 4 | - |
| Q09 (date, en, 2027-11-01) | 1 | 1 | 4 | 4 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Q10 (date, sv, 2025-02-01) | 2 | 2 | 4 | 4 | 1 | 1 | 2 | 1 | 1 | 1 | 1 |
| Q11 (date, sv, 2028-02-01) | - | - | - | - | - | - | - | - | 3 | 3 | 1 |
| Q12 (date, sv, 2024-06-01) | 8 | 8 | 7 | 6 | 1 | 1 | 7 | 4 | 1 | 1 | 1 |
| Q13 (date, en, 2027-12-01) | 2 | 2 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Q14 (narrative, en, 2026-04-10) | - | - | - | - | 1 | 1 | - | 1 | 1 | 3 | 1 |
| Q15 (narrative, en, 2028-04-10) | 9 | 9 | - | - | - | 10 | - | 2 | 3 | - | - |
| Q16 (precedent, sv, 2026-09-01) | 1 | 1 | 1 | 1 | 2 | 2 | 1 | 1 | 1 | 6 | 6 |
| Q17 (precedent, en, 2026-09-01) | - | - | 3 | 3 | 2 | 2 | 5 | 3 | 1 | 10 | 8 |
| Q18 (precedent, en, 2026-09-01) | - | - | 1 | 1 | 1 | 1 | 2 | 1 | 3 | 6 | 6 |
| Q19 (narrative, en, 2026-10-01) | 1 | 1 | 8 | 8 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Q20 (narrative, en, 2026-10-01) | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Q21 (narrative, en, 2026-10-01) | - | - | - | - | - | - | - | - | 6 | - | - |
| Q22 (lookup, en, 2026-10-01) | 1 | 1 | 1 | 1 | 2 | 2 | 1 | 1 | 1 | 1 | 1 |
| Q23 (narrative, en, 2026-05-01) | 6 | 2 | - | - | 2 | 2 | 5 | 4 | 2 | 1 | 1 |
| Q24 (lookup, en, 2028-01-01) | 1 | 1 | 2 | 2 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Q25 (lookup, en, 2028-01-01) | 1 | 1 | 3 | 3 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Q26 (lookup, en, 2028-01-01) | 5 | 5 | - | - | 1 | 1 | 9 | 1 | 1 | - | 1 |
| Q27 (lookup, sv, 2025-10-01) | 7 | 7 | - | - | 2 | 2 | 10 | 4 | 3 | 1 | 1 |
| Q28 (lookup, sv, 2025-10-01) | 1 | 1 | - | - | 6 | 6 | 2 | 1 | 1 | 7 | 7 |
| Q29 (lookup, sv, 2026-02-01) | - | - | 1 | 1 | 2 | 1 | 8 | 7 | 1 | 1 | 1 |
| Q30 (lookup, sv, 2028-06-01) | 4 | 4 | - | - | - | 10 | 8 | 3 | 1 | 1 | 1 |
| Q31 (date, en, 2019-06-01) | - | - | - | - | - | 4 | - | 7 | - | 5 | 3 |
| Q32 (date, en, 2021-06-01) | - | - | - | 10 | 7 | 2 | - | 3 | - | 1 | 1 |
