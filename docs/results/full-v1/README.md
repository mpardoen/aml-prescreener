# Results of the 50-alert run (full-v1)

Written 2026-11-12 for task B5, following `docs/eval-protocol.md` section by section. Run:
`claude-haiku-5-5` (effort medium), prompt `draft-v4`, evidence `evidence-v2`, claim extraction
`claims-v2`, legal summaries `summary-v1`, rebuilt legal index (`legal/`), 3 repeats of all 50 queued
alerts, 150 drafts, 0 errors. Nothing was changed between the dry run and this text. Tables:
`summary.md` (all figures), `summary.json`, `report-r1.md` to `report-r3.md` (one per repeat).

**How to read this.** Every alert needs a human review, also to confirm that it is legitimate. The
analyzer only documents an alert and suggests a priority. "Escalate" means "suggest this alert is
looked at first and with care", never "this one needs review and the others do not". A missed crime
is a prioritisation and documentation failure that a person would still have to catch.

## 1. Short version

- On the 39 alerts the prompts were never tuned on (the headline set), the analyzer puts the crimes
  higher up the review order than the two simple baselines do, but not by a clear margin and not
  stably: pooled AUC 0.83 on the mean of the 3 repeats (0.74 to 0.83 for single repeats), against
  0.68 for rules only (B0) and 0.59 for declared fields (B1). With 4 crimes in this set, one alert
  moves these numbers a lot.
- On the 11 tuning alerts the result is near perfect (AUC 1.0). That is expected after tuning and is
  not evidence of how the analyzer generalises.
- It suggests escalation for all 9 crimes in the majority of repeats (one crime in one repeat was
  rated "explained"), but also for 16 of the 41 non-crime alerts. The 16 are not random: they are
  the legitimate cases built to look like crimes (see section 4).
- Every citation points to a source that was offered and was in force on the alert's date (730/730).
  Whether the cited provision supports the claim was not measured on the unseen alerts.
- 83% of the facts stated in the narratives were confirmed by the data, 4.6% were scored as
  contradicted and 12% could not be checked. Task C1 audited the contradicted claims: only 28 of the
  255 (0.5% of all claims) were errors of the drafter, the rest were checker artefacts
  (`docs/results/claim-audit.md`). After the checker fixes of task C2, 4.6% became 1.2% (section 6a).

## 2. Sets

| Set | Alerts | Crime | Review needed | Legitimate |
|---|---|---|---|---|
| Dev (tuning, the 11 queued showcases) | 11 | 5 | 2 | 4 |
| Unseen (headline) | 39 | 4 | 1 | 34 |
| All | 50 | 9 | 3 | 38 |

Counts match section 2 of the protocol.

## 3. Ranking (review order by mean risk score of 3 repeats)

Full tables, with ranges from score ties (worst case to best case), are in `summary.md`.

| Set, scope | Analyzer AUC (mean score) | Single repeats | B0 rules only | B1 declared fields |
|---|---|---|---|---|
| Unseen, pooled (39, 4 crimes) | 0.829 | 0.821 / 0.829 / 0.736 | 0.679 | 0.586 |
| Unseen, queue 1 (27, 3 crimes) | 0.806 | 0.812 / 0.819 / 0.674 | 0.597 | 0.569 |
| Unseen, queue 2 (12, 1 crime) | 0.909 | 0.864 / 0.818 / 0.955 | 0.909 | 0.636 |
| Dev, pooled (11, 5 crimes) | 1.000 | 1.0 / 1.0 / 0.983 | 0.933 | 0.900 |
| All, pooled (50, 9 crimes) | 0.871 | 0.886 / 0.867 / 0.816 | 0.794 | 0.701 |

Other measures, unseen pooled: average precision 0.32 to 0.36 for the analyzer (B0 0.25, B1 0.24 to
0.37); 1 of 4 crimes in the top decile (4 alerts) for the analyzer, B0 and B1 alike; the last crime
sits about 49% of the way down the order (B0 85%, B1 100%).

What this shows: in queue 2 the analyzer and B0 are level, in queue 1 the analyzer is ahead. In
queue 1, repeat 3 is clearly worse than repeats 1 and 2: it rated one crime (AL-ELNGXL76GA) at 45
and several look-alike legitimate alerts at 70 to 85. The spread between repeats (0.74 to 0.83) is
about as large as the gap to the baselines, so the honest statement is "ahead of the baselines in
this sample, not shown to be reliably ahead".

## 4. Escalation and the failure list

Recommendation `escalate` against the label (majority of 3 repeats = at least 2 of 3):

| Set | Crimes escalated | Other alerts escalated |
|---|---|---|
| Unseen | 4/4 | 16/35 |
| Dev | 5/5 | 0/6 |
| All | 9/9 | 16/41 |

By single repeat, all 50 alerts: crimes 9/9, 9/9, 8/9; other alerts 19/41, 15/41, 16/41.

### Crimes the analyzer did not clearly prioritise

| Alert | Case type | Set | Scores (3 repeats) | What went wrong |
|---|---|---|---|---|
| AL-ELNGXL76GA | T2b: deposits just under the limit, sole trader with declared cash use | unseen, queue 1 | 72, 72, 45 (rank 16 of 35) | In repeat 3 it read the declared cash use and market-stall business as an explanation ("explained"). In repeats 1 and 2 the same facts were listed as points for an explanation but outweighed. The look-alike legitimate case (L1b) differs from this crime in details the narrative does not treat as decisive. |

The other 8 crimes were recommended "escalate" in all 3 repeats, with risk 72 to 88; all 8 are in
the top 13 of their queue (queue 1: positions 1, 3, 5, 12, 13; queue 2: 1, 2, 4). The alerts ranked lower among the labelled cases are the "review
needed" ones, which are not crimes (see "KYC alerts").

### Non-crimes suggested for escalation (16 by majority, all legitimate by label)

| Case type (meaning) | Escalated by majority | Typical reason in the narrative |
|---|---|---|
| L3 (inheritance, pass-through after dormancy) | 4 of 4 | Funds leave within hours to new counterparties, far above the declared profile; the estate reference is listed as an explanation but not trusted. Risk 80 to 85 in every repeat. |
| L4 (private account, foreign inflow forwarded the same day) | 5 of 6 | "Almost all inflow left the same day", counterparty without history, activity above the declared profile. Rent or study references and a long customer history are listed as points for, but do not outweigh. |
| L4b (Swish fan-in, then loan or car payment) | 5 of 6 | Fan-in from nine new senders and near-complete onward transfer. The car-sale or loan references are listed as points for. |
| L2 (Swish fan-in, club fees) | 1 of 5 | One of five alerts; in the other repeats the fan-in was explained by the references. |
| L1b (deposits near the limit, declared cash business) | 1 of 5 | AL-WJ7I7LEC5H: declared_cash_use is "no", a conflict the analyzer rightly noted. |
| L1, L5, L7 and the background alert | 0 of 12 | - |

In one line: the analyzer follows the structure of the transaction pattern (pass-through, fan-in)
and treats the explanatory reference text and the customer's history as weaker than the pattern. On
legitimate cases built to resemble the crime types this over-escalates. Whether an analyst would
work faster or slower with such flags is not measured here (task F2).

### KYC alerts (review needed)

All 3 "review needed" alerts got the recommendation `kyc_review` with a KYC action in all 3
repeats (9/9). Other alerts also got `kyc_review` in 14 of the 141 other drafts, so the KYC
proposal is not specific.

## 5. Alerts that flip between repeats

13 of 50 alerts get a different recommendation in different repeats (table in `summary.md`): 12
legitimate alerts (one of them in the dev set) and 1 crime (AL-ELNGXL76GA above). The risk score of
a single alert varies by up to 45 points (AL-QVLFJYVLQM: 75, 40, 80). A single run is therefore not
stable enough to use its escalation flag on its own; the mean of three runs is steadier.

## 6. Faithfulness (claims-v2 against facts.csv)

| Set | Claims | Supported | Contradicted | Uncheckable |
|---|---|---|---|---|
| Unseen, pooled over 3 repeats | 4,277 | 82.5% | 5.4% | 12.1% |
| Dev | 1,210 | 86.3% | 1.8% | 11.9% |
| All | 5,487 | 83.3% | 4.6% | 12.0% |

Limits: the checker is the same small model as the drafter, and earlier reviews found that many
"contradicted" claims are formatting or mapping artefacts of the extractor and scorer. The higher
contradicted share on unseen alerts (5.4% against 1.8%) may reflect such artefacts on fact types the
tuning did not cover. Task C1 audits them; any scorer fix gets a version and earlier runs are
rescored.

## 6a. Faithfulness after the checker fixes (tasks C1 and C2)

The same 150 drafts were checked again with a new claim extractor (claims-v3: one-line descriptions
next to the fact names that were misread, and "none" for a figure that covers only part of the
alert) and a new scorer (scorer-v2: diacritics, plurals, year-only dates, whole numbers for
ratios; `datagen/test_scoring.py` holds a case that must still fail for each relaxation). The drafts
are unchanged. Claims are counted over all 50 alerts and 3 repeats.

| Check | Claims | Supported | Contradicted | Uncheckable |
|---|---|---|---|---|
| claims-v2, scorer-v1 (section 6) | 5,487 | 83.3% | 4.6% (255) | 12.0% (660) |
| claims-v2, scorer-v2 (same claims) | 5,487 | 83.8% | 4.1% | 12.0% |
| claims-v3, scorer-v2 | 5,047 | 88.0% | 1.2% (59) | 10.9% (549) |

Unseen alerts only, pooled: contradicted 5.4% (v2/v1) and 4.9% (v2 claims, scorer-v2) become 1.3%
(claims-v3). The scorer change alone explains little; the extractor change explains most.

What is left of the 59 contradicted claims, read from the list, not yet classified one by one: 24
are the "balance rose from X" error of the drafter (X is the balance after the first deposit; see
the audit, finding 2); a handful more are drafter errors (a count of 10 senders where the rule says
9, "surname and birth year" where the pack says "name + birth year"); about 30 are the scope
problem on the three high-value alerts AL-OL7YIY, AL-V7CKGV and AL-N2B6B4, where the facts cover an
earlier transaction from 2026-03-25 that the narrative does not count in the pattern. The plan's
acceptance (every remaining contradicted claim is, by a second read, a drafter error) is therefore
**not met**: about half are. Closing the gap needs facts for the rule-computed values and for the
cluster (a dataset change, v1.4, which waits for a decision). The extractor also finds fewer
claims (5,047 against 5,487), so the shares are not over identical claim sets.

## 7. Citations

- All 730 cited ids (all repeats, 50 alerts) resolve to an offered source and were in force on the
  alert's date; no unknown ids.
- On the 11 showcases with gold citations, summed over the repeats: required citations cited 61/69,
  required citations offered by the search 69/69, cited ids in the gold list 151/168.
- Not measured: whether a cited provision supports the sentence it is attached to, on the 39
  unseen alerts.

## 8. What the numbers do not show

- Nine crimes in total, four in the headline set. No significance or confidence claims are made, and
  a difference of one alert is not a difference between versions.
- The queues are enriched with crime and look-alike cases, and the data is synthetic
  ("Fiktivbanken"); real alert populations will differ in both directions.
- One model and one prompt; the three repeats vary as described in section 5.
- The legal index is the rebuild of task A3: source lists could not be reproduced exactly from the
  earlier index, so numbers are not directly comparable with `showcases-v6a/b`.
- Faithfulness is checked by a model of the drafter's own family and has not been audited yet (task C1).
- No human reviewer has used the output, so nothing here says whether the narratives help a review.
- Escalation is only the suggested priority; every alert still needs a human review.

## 9. Open items

- The freeze (rule 6 of the plan) is lifted when the user has read this text.
- Whether to update `docs/status-report.html` or replace it by the demo view: to be decided with the user.
