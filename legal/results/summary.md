# Part B results

35 questions; top 10 results per arm. Strict = right provision and the version in force on the question's date.

| Arm | Strict hit@1 | Strict hit@5 | Strict hit@10 | Provision hit@5 (any version) | Wrong version first (of hits) | Median search ms |
|---|---|---|---|---|---|---|
| keyword, no date | 9/35 | 15/35 | 19/35 | 15/35 | 0/19 | 3 |
| keyword + date | 9/35 | 16/35 | 19/35 | 16/35 | 0/19 | 3 |
| qwen3-4b, no date | 14/35 | 22/35 | 26/35 | 24/35 | 2/27 | 15 |
| qwen3-4b + date | 15/35 | 24/35 | 29/35 | 24/35 | 0/29 | 16 |
| hybrid qwen3-4b + date | 14/35 | 25/35 | 28/35 | 25/35 | 0/28 | 18 |
| hybrid qwen3-4b + date, catalogue only | 19/35 | 25/35 | 30/35 | 25/35 | 0/30 | 16 |
| hybrid qwen3-4b + date, two lanes | 21/35 | 25/35 | 29/35 | 25/35 | 0/29 | 35 |

Query embedding, median ms: qwen 22

## Strict hit@5 by question group

| Arm | date-dependent | narrative | precedent | lookup | Swedish questions | English questions | gold outside the catalogue |
|---|---|---|---|---|---|---|---|
| keyword, no date | 6/17 | 2/6 | 1/3 | 6/9 | 5/12 | 10/23 | 2/5 |
| keyword + date | 6/17 | 3/6 | 1/3 | 6/9 | 5/12 | 11/23 | 2/5 |
| qwen3-4b, no date | 8/17 | 4/6 | 3/3 | 7/9 | 7/12 | 15/23 | 1/5 |
| qwen3-4b + date | 10/17 | 4/6 | 3/3 | 7/9 | 7/12 | 17/23 | 3/5 |
| hybrid qwen3-4b + date | 10/17 | 5/6 | 3/3 | 7/9 | 8/12 | 17/23 | 3/5 |
| hybrid qwen3-4b + date, catalogue only | 9/17 | 5/6 | 3/3 | 8/9 | 10/12 | 15/23 | 0/5 |
| hybrid qwen3-4b + date, two lanes | 14/17 | 4/6 | 0/3 | 7/9 | 9/12 | 16/23 | 4/5 |

## Per question: rank of the first strict hit (- = not in top 10)

| Question | keyword, no date | keyword + date | qwen3-4b, no date | qwen3-4b + date | hybrid qwen3-4b + date | hybrid qwen3-4b + date, catalogue only | hybrid qwen3-4b + date, two lanes |
|---|---|---|---|---|---|---|---|
| Q01 (date, en, 2026-03-02) | - | - | 4 | 2 | 6 | 6 | 1 |
| Q02 (date, en, 2028-03-01) | 1 | 1 | - | - | 4 | 2 | 3 |
| Q03 (date, en, 2022-06-01) | - | - | - | - | - | 9 | - |
| Q04 (date, en, 2023-06-01) | - | - | - | - | - | 9 | - |
| Q05 (date, en, 2027-09-01) | - | - | 1 | 1 | 4 | 1 | 2 |
| Q06 (date, sv, 2025-05-01) | - | - | 1 | 1 | 3 | 1 | 1 |
| Q07 (date, sv, 2028-05-01) | - | - | - | 9 | - | 1 | 1 |
| Q08 (date, sv, 2026-01-15) | - | - | - | 10 | - | 7 | - |
| Q09 (date, en, 2027-11-01) | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Q10 (date, sv, 2025-02-01) | 2 | 2 | 1 | 1 | 1 | 1 | 1 |
| Q11 (date, sv, 2028-02-01) | - | - | - | - | - | 3 | 1 |
| Q12 (date, sv, 2024-06-01) | 8 | 8 | 1 | 1 | 4 | 1 | 1 |
| Q13 (date, en, 2027-12-01) | 2 | 2 | 1 | 1 | 1 | 1 | 1 |
| Q14 (narrative, en, 2026-04-10) | - | - | 1 | 1 | 1 | 1 | 1 |
| Q15 (narrative, en, 2028-04-10) | 9 | 9 | 8 | 7 | 2 | 3 | - |
| Q16 (precedent, sv, 2026-09-01) | 1 | 1 | 2 | 2 | 1 | 1 | 6 |
| Q17 (precedent, en, 2026-09-01) | - | - | 2 | 2 | 3 | 1 | 8 |
| Q18 (precedent, en, 2026-09-01) | - | - | 1 | 1 | 1 | 3 | 6 |
| Q19 (narrative, en, 2026-10-01) | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Q20 (narrative, en, 2026-10-01) | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Q21 (narrative, en, 2026-10-01) | - | - | - | - | - | 7 | - |
| Q22 (lookup, en, 2026-10-01) | 1 | 1 | 2 | 2 | 1 | 1 | 1 |
| Q23 (narrative, en, 2026-05-01) | 6 | 2 | 2 | 2 | 4 | 2 | 1 |
| Q24 (lookup, en, 2028-01-01) | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Q25 (lookup, en, 2028-01-01) | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Q26 (lookup, en, 2028-01-01) | 5 | 5 | 1 | 1 | 1 | 1 | 1 |
| Q27 (lookup, sv, 2025-10-01) | 7 | 7 | 2 | 2 | 4 | 3 | 1 |
| Q28 (lookup, sv, 2025-10-01) | 1 | 1 | 5 | 5 | 1 | 1 | 6 |
| Q29 (lookup, sv, 2026-02-01) | - | - | 2 | 1 | 7 | 1 | 1 |
| Q30 (lookup, sv, 2028-06-01) | 4 | 4 | 10 | 9 | 3 | 1 | 1 |
| Q31 (date, en, 2019-06-01) | - | - | - | 4 | 7 | - | 3 |
| Q32 (date, en, 2021-06-01) | - | - | 9 | 3 | 5 | - | 3 |
| Q33 (date, sv, 2026-04-10) | 3 | 3 | 6 | 6 | 2 | - | 1 |
| Q34 (date, en, 2028-04-10) | 2 | 2 | 1 | 1 | 1 | - | 1 |
| Q35 (lookup, en, 2026-04-10) | - | - | - | - | - | - | - |
