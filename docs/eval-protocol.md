# Evaluation protocol for the 50-alert run

Written 2026-11-12 for task B2 of `docs/implementation-plan.md`, **before** task B4 produces any
number. It fixes what is measured, on which alerts, how, and what will not be changed afterwards,
so the method cannot be bent to the result. Status: draft until the user has read it; it must be
committed before B4 starts.

## 1. What is run

| Item | Frozen value |
|---|---|
| Dataset | `data/synthetic/v1.3` (50 queued alerts: queue 1 = 35 on 2026-04-10, queue 2 = 15 on 2028-04-10) |
| Drafting model | `claude-haiku-5-5`, effort `medium`, `MAX_TOKENS` 16000 |
| Prompt | `draft-v4` (`analyzer/draft.py`) |
| Evidence | `evidence-v2` (`analyzer/evidence.py`) |
| Claim extraction | `claims-v2` (`analyzer/claims.py`), same model |
| Legal sources | per alert, 5 binding texts/guidance + 3 decisions/preparatory works per question (`analyzer/legal.py`), shown as summaries `summary-v1` |
| Legal index | the one at `LEGAL_INDEX` on the day of B4, rebuilt under task A3. Its identity (row count and hash of `legal/data/units.jsonl`) is written into B5. Task A3 found that the October index and a rebuild differ slightly in ranking; B4 uses one index for all repeats |
| Runs | 3 repeats of all 50 alerts: `<name>-r1`, `-r2`, `-r3` (task B1) |

The analyzer reads data only through `datagen/loader.py`. It never closes or decides an alert;
"escalate" below is the analyzer's recommendation to a human, nothing more.

**Human review of every alert.** Legally, every alert needs a human review before anything is
reported, and also before an alert is closed as legitimate. The analyzer's job is to document each
alert and to give an assessment. So no figure in this protocol means "this alert can skip review".
The ranking is read as the order in which a reviewer should take the alerts, and "escalate" /
"explained" as the analyzer's suggested priority and framing. A crime that is not escalated, or ranked
low, is a prioritisation and documentation failure that a human would still have to catch; it is
not a saved review. The write-up (B5) states this next to the numbers.

## 2. Sets

Counts below were checked against `ground_truth.csv` and `showcase.csv` on 2026-11-12; B5 repeats
the check in code and stops if they differ.

| Set | Alerts | Crime | Review needed | Legitimate | By queue |
|---|---|---|---|---|---|
| **Dev** (the 11 queued showcases S01-S06, S08-S12; S07 has no queued alert) | 11 | 5 | 2 | 4 | 8 in queue 1, 3 in queue 2 |
| **Unseen** (the other queued alerts) | 39 | 4 | 1 | 34 | 27 in queue 1 (3 crime), 12 in queue 2 (1 crime) |
| All | 50 | 9 | 3 | 38 | 35 (6 crime) / 15 (3 crime) |

Dev alerts were used to tune prompts v1-v5 and gold citations v1.1-v1.3. Unseen alerts have never
been drafted. Everything is reported for dev, unseen and all. **The headline numbers are the unseen
ones**; dev numbers are shown but are not evidence of how the analyzer generalises.

Reading of the plan, stated here so the user can overrule it: the headline ranking is computed on
the 39 unseen alerts ranked among themselves (per queue and pooled), because ranking dev alerts
that the prompts were tuned on would flatter the result. The ranking over all 50 alerts is also
shown, labelled as including the tuning set.

## 3. Ranking

Score per alert = mean of `risk_score` over the 3 repeats. Metrics come from
`datagen/scoring.py` (`ranking`, `evaluate_ranking`), per queue and pooled (pooled = rank within
the queue, as an analyst works one queue at a time):

- AUC, crime against everything else, ties count half;
- average precision;
- how far down the review order the last crime sits, and the 80th-percentile crime: the share of the
  queue a reviewer would have worked through before reaching them (all alerts are still reviewed;
  this measures prioritisation, not review that could be skipped);
- crimes in the top decile (size = ceil(n/10): queue 1 = 4, queue 2 = 2, pooled = 5 of 50; for the
  unseen set, ceil of its own size).

**Ties.** `risk_score` moves in steps of 5, and crimes scored 70-88 in earlier runs, so ties will
occur. The current scorer breaks ties by alert id, which is arbitrary. Therefore:

1. Average precision and every rank-based figure are reported as a range: best case (crimes first
   within a tie) and worst case (crimes last within a tie). AUC counts ties half, as it already does.
   Task B3 implements this.
2. The top decile is reported twice, with ties ordered best case and worst case. The id-ordered
   figure is not reported alone.
3. Each single repeat is also scored on its own and the three results are shown as a range next to
   the mean-score result.

**Baselines on the same alerts and sets:** B0 (rules only: number of rules fired, then the
triggering amount) and B1 (declared-field heuristic), from `datagen/scoring.py` `b0` and `b1`. They
are computed for the same subsets (dev, unseen, all). Reference values from the review of
2026-11-12, to be recomputed rather than trusted: B0 AUC 0.713 (queue 1) / 0.972 (queue 2),
B1 0.661 / 0.778, each 3 of 9 crimes in the pooled top decile.

## 4. Escalation

Recommendation `escalate` against the label (a measure of how well the suggested priority matches
the injected truth; every alert is reviewed by a human either way): crimes escalated n/9 (dev n/5, unseen n/4), other
alerts escalated n/41 (dev n/6, unseen n/35). Shown per repeat and by majority of the 3 repeats
(escalated in at least 2 of 3). The list of alerts whose recommendation differs between repeats is
reported with their scores. The 3 "review needed" alerts are scored separately: share with a KYC
action proposed, and KYC actions proposed on other alerts (`review_needed` in the scorer).

## 5. Faithfulness

Supported / contradicted / uncheckable shares over all extracted claims, per repeat and pooled,
for dev, unseen and all, by `claims-v2` against `facts.csv`. Two limits are stated with the numbers:
the extractor is the same small model as the drafter, and earlier reviews suggest many
"contradicted" claims are extractor or scorer artefacts. Task C1 audits them and task C2 may fix
the scorer; per rule 8 of the plan any such change gets a version, and the earlier runs are
rescored and reported with old and new figures side by side. The numbers in B5 are labelled with the
extractor and scorer version that produced them.

## 6. Citations

- On the 11 showcases only (the only alerts with gold): required citations cited, required
  citations offered by the search, and cited ids that are in the gold list (required or acceptable).
- On all 50 alerts, with no gold: share of cited ids that resolve to an offered source, and share
  whose version was in force on the alert's date. Whether the cited provision actually supports the
  claim is **not** measured on the 39 unseen alerts; that would need human judgement (task F2).

## 7. Small sample

Nine crimes in the queues, four of them in the unseen set. No confidence intervals or significance
claims are made. Every count is shown as a count, and every result states how many alerts it rests
on. A difference of one alert is not reported as a difference between versions.

## 8. What will not be done

- No change to the prompt, evidence, claims extractor, legal questions, source counts, summaries,
  model settings or gold citations between the dry run and the write-up (task B5). Changes belong to
  phase G.
- No selection among repeats or among sets after seeing results; all three repeats and all sets
  are reported.
- No re-running an alert to get a "better" draft. A retry is allowed only for an API error (resume
  logic of task B1) and is reported as such.
- Failures are listed, not hidden: errors, refusals, alerts without a score.

## 9. Output

B4 writes the runs; B3's `score_runs.py` writes `summary.md` and `summary.json` next to them;
B5 writes the results and the failure list from them, with the index identity and the scorer and
extractor versions.
