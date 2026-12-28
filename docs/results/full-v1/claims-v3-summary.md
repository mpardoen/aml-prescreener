# Summary of 3 repeats: full-v1c3-r1, full-v1c3-r2, full-v1c3-r3

Headline = the unseen set; dev alerts were used for tuning (docs/eval-protocol.md). Ranges are worst-best with score ties ordered against and for the crimes.

## Ranking

| Set | Source | Scope | Alerts | Crimes | AUC | Average precision | Crimes in top decile (size) | Share reviewed to find all crimes |
|---|---|---|---|---|---|---|---|---|
| unseen | mean of 3 repeats | queue 1 | 27 | 3 | 0.806 | 0.321-0.410 | 1 (3) | 0.481 |
| unseen | mean of 3 repeats | queue 2 | 12 | 1 | 0.909 | 0.500 | 1 (2) | 0.167 |
| unseen | mean of 3 repeats | pooled | 39 | 4 | 0.829 | 0.322-0.361 | 1 (4) | 0.487 |
| unseen | full-v1c3-r1 | queue 1 | 27 | 3 | 0.812 | 0.294-0.472 | 0-2 (3) | 0.481-0.444 |
| unseen | full-v1c3-r1 | queue 2 | 12 | 1 | 0.864 | 0.333-0.500 | 0-1 (2) | 0.250-0.167 |
| unseen | full-v1c3-r1 | pooled | 39 | 4 | 0.821 | 0.259-0.417 | 0-2 (4) | 0.487-0.436 |
| unseen | full-v1c3-r2 | queue 1 | 27 | 3 | 0.819 | 0.324-0.646 | 1-2 (3) | 0.444-0.407 |
| unseen | full-v1c3-r2 | queue 2 | 12 | 1 | 0.818 | 0.250-0.500 | 0-1 (2) | 0.333-0.167 |
| unseen | full-v1c3-r2 | pooled | 39 | 4 | 0.829 | 0.245-0.588 | 1-2 (4) | 0.436-0.410 |
| unseen | full-v1c3-r3 | queue 1 | 27 | 3 | 0.674 | 0.184-0.279 | 0 (3) | 0.704-0.593 |
| unseen | full-v1c3-r3 | queue 2 | 12 | 1 | 0.955 | 0.500-1.000 | 1 (2) | 0.167-0.083 |
| unseen | full-v1c3-r3 | pooled | 39 | 4 | 0.736 | 0.198-0.484 | 0-1 (4) | 0.718-0.590 |
| unseen | B0 rules only | queue 1 | 27 | 3 | 0.597 | 0.229 | 1 (3) | 0.852 |
| unseen | B0 rules only | queue 2 | 12 | 1 | 0.909 | 0.500 | 1 (2) | 0.167 |
| unseen | B0 rules only | pooled | 39 | 4 | 0.679 | 0.250 | 1 (4) | 0.846 |
| unseen | B1 declared fields | queue 1 | 27 | 3 | 0.569 | 0.444 | 1 (3) | 1.000 |
| unseen | B1 declared fields | queue 2 | 12 | 1 | 0.636 | 0.200 | 0 (2) | 0.417 |
| unseen | B1 declared fields | pooled | 39 | 4 | 0.586 | 0.239-0.368 | 1 (4) | 1.000 |
| dev | mean of 3 repeats | queue 1 | 8 | 3 | 1.0 | 1.000 | 1 (1) | 0.375 |
| dev | mean of 3 repeats | queue 2 | 3 | 2 | 1.0 | 1.000 | 1 (1) | 0.667 |
| dev | mean of 3 repeats | pooled | 11 | 5 | 1.0 | 1.000 | 2 (2) | 0.455 |
| dev | full-v1c3-r1 | queue 1 | 8 | 3 | 1.0 | 1.000 | 1 (1) | 0.375 |
| dev | full-v1c3-r1 | queue 2 | 3 | 2 | 1.0 | 1.000 | 1 (1) | 0.667 |
| dev | full-v1c3-r1 | pooled | 11 | 5 | 1.0 | 1.000 | 2 (2) | 0.455 |
| dev | full-v1c3-r2 | queue 1 | 8 | 3 | 1.0 | 1.000 | 1 (1) | 0.375 |
| dev | full-v1c3-r2 | queue 2 | 3 | 2 | 1.0 | 1.000 | 1 (1) | 0.667 |
| dev | full-v1c3-r2 | pooled | 11 | 5 | 1.0 | 1.000 | 2 (2) | 0.455 |
| dev | full-v1c3-r3 | queue 1 | 8 | 3 | 0.967 | 0.917-1.000 | 1 (1) | 0.500-0.375 |
| dev | full-v1c3-r3 | queue 2 | 3 | 2 | 1.0 | 1.000 | 1 (1) | 0.667 |
| dev | full-v1c3-r3 | pooled | 11 | 5 | 0.983 | 0.927-1.000 | 2 (2) | 0.545-0.455 |
| dev | B0 rules only | queue 1 | 8 | 3 | 0.933 | 0.917 | 1 (1) | 0.500 |
| dev | B0 rules only | queue 2 | 3 | 2 | 1.0 | 1.000 | 1 (1) | 0.667 |
| dev | B0 rules only | pooled | 11 | 5 | 0.933 | 0.927 | 2 (2) | 0.545 |
| dev | B1 declared fields | queue 1 | 8 | 3 | 0.867 | 0.806 | 1 (1) | 0.500 |
| dev | B1 declared fields | queue 2 | 3 | 2 | 1.0 | 1.000 | 1 (1) | 0.667 |
| dev | B1 declared fields | pooled | 11 | 5 | 0.9 | 0.877 | 2 (2) | 0.545 |
| all | mean of 3 repeats | queue 1 | 35 | 6 | 0.828 | 0.432-0.565 | 2 (4) | 0.457 |
| all | mean of 3 repeats | queue 2 | 15 | 3 | 0.958 | 0.806-0.917 | 1-2 (2) | 0.267 |
| all | mean of 3 repeats | pooled | 50 | 9 | 0.871 | 0.494-0.673 | 2-4 (5) | 0.460 |
| all | full-v1c3-r1 | queue 1 | 35 | 6 | 0.865 | 0.412-0.586 | 1-3 (4) | 0.457-0.429 |
| all | full-v1c3-r1 | queue 2 | 15 | 3 | 0.931 | 0.589-0.917 | 1-2 (2) | 0.333-0.267 |
| all | full-v1c3-r1 | pooled | 50 | 9 | 0.886 | 0.434-0.709 | 1-4 (5) | 0.460-0.420 |
| all | full-v1c3-r2 | queue 1 | 35 | 6 | 0.836 | 0.431-0.660 | 2-3 (4) | 0.429-0.400 |
| all | full-v1c3-r2 | queue 2 | 15 | 3 | 0.931 | 0.722-0.917 | 1-2 (2) | 0.400-0.267 |
| all | full-v1c3-r2 | pooled | 50 | 9 | 0.867 | 0.483-0.726 | 3-4 (5) | 0.440-0.400 |
| all | full-v1c3-r3 | queue 1 | 35 | 6 | 0.75 | 0.294-0.489 | 1 (4) | 0.714-0.600 |
| all | full-v1c3-r3 | queue 2 | 15 | 3 | 0.958 | 0.639-1.000 | 1-2 (2) | 0.267-0.200 |
| all | full-v1c3-r3 | pooled | 50 | 9 | 0.816 | 0.357-0.625 | 1-3 (5) | 0.720-0.600 |
| all | B0 rules only | queue 1 | 35 | 6 | 0.713 | 0.452 | 2 (4) | 0.771 |
| all | B0 rules only | queue 2 | 15 | 3 | 0.972 | 0.917 | 2 (2) | 0.267 |
| all | B0 rules only | pooled | 50 | 9 | 0.794 | 0.574 | 3 (5) | 0.780 |
| all | B1 declared fields | queue 1 | 35 | 6 | 0.661 | 0.507 | 2 (4) | 1.000 |
| all | B1 declared fields | queue 2 | 15 | 3 | 0.778 | 0.587 | 1 (2) | 0.467 |
| all | B1 declared fields | pooled | 50 | 9 | 0.701 | 0.519-0.521 | 3 (5) | 1.000 |

### Range over the repeats

| Set | Scope | AUC | Average precision | Crimes in top decile | Share reviewed to find all crimes |
|---|---|---|---|---|---|
| all | pooled | 0.816-0.886 | 0.357-0.726 | 1-4 | 0.440-0.600 |
| all | queue 1 | 0.750-0.865 | 0.294-0.660 | 1-3 | 0.429-0.600 |
| all | queue 2 | 0.931-0.958 | 0.589-1.000 | 1-2 | 0.267-0.267 |
| dev | pooled | 0.983-1.000 | 0.927-1.000 | 2-2 | 0.455-0.455 |
| dev | queue 1 | 0.967-1.000 | 0.917-1.000 | 1-1 | 0.375-0.375 |
| dev | queue 2 | 1.000-1.000 | 1.000-1.000 | 1-1 | 0.667-0.667 |
| unseen | pooled | 0.736-0.829 | 0.198-0.588 | 0-2 | 0.436-0.590 |
| unseen | queue 1 | 0.674-0.819 | 0.184-0.646 | 0-2 | 0.444-0.593 |
| unseen | queue 2 | 0.818-0.955 | 0.250-1.000 | 0-1 | 0.167-0.167 |

## Escalation

| Set | Repeat | Crimes escalated | Other alerts escalated |
|---|---|---|---|
| unseen | full-v1c3-r1 | 4/4 | 19/35 |
| unseen | full-v1c3-r2 | 4/4 | 15/35 |
| unseen | full-v1c3-r3 | 3/4 | 15/35 |
| unseen | **majority** | 4/4 | 16/35 |
| dev | full-v1c3-r1 | 5/5 | 0/6 |
| dev | full-v1c3-r2 | 5/5 | 0/6 |
| dev | full-v1c3-r3 | 5/5 | 1/6 |
| dev | **majority** | 5/5 | 0/6 |
| all | full-v1c3-r1 | 9/9 | 19/41 |
| all | full-v1c3-r2 | 9/9 | 15/41 |
| all | full-v1c3-r3 | 8/9 | 16/41 |
| all | **majority** | 9/9 | 16/41 |

## Alerts whose recommendation differs between repeats (13)

| Alert | Label | Set | Queue | Recommendations | Risk |
|---|---|---|---|---|---|
| AL-25VSGIENG2 | legitimate | unseen | 1 | full-v1c3-r1: escalate, full-v1c3-r2: explained, full-v1c3-r3: explained | 60, 45, 40 |
| AL-4VUPWTWWNF | legitimate | dev | 1 | full-v1c3-r1: explained, full-v1c3-r2: explained, full-v1c3-r3: escalate | 60, 45, 72 |
| AL-C4QJTLKLDC | legitimate | unseen | 1 | full-v1c3-r1: escalate, full-v1c3-r2: explained, full-v1c3-r3: escalate | 70, 45, 70 |
| AL-ELNGXL76GA | crime | unseen | 1 | full-v1c3-r1: escalate, full-v1c3-r2: escalate, full-v1c3-r3: explained | 72, 72, 45 |
| AL-F56N2B6VE2 | legitimate | unseen | 1 | full-v1c3-r1: explained, full-v1c3-r2: escalate, full-v1c3-r3: explained | 45, 70, 45 |
| AL-IVRKA75MZH | legitimate | unseen | 1 | full-v1c3-r1: escalate, full-v1c3-r2: explained, full-v1c3-r3: explained | 70, 45, 35 |
| AL-MAXVJE46WD | legitimate | unseen | 1 | full-v1c3-r1: escalate, full-v1c3-r2: kyc_review, full-v1c3-r3: kyc_review | 88, 72, 70 |
| AL-OFWNMSKUOF | legitimate | unseen | 1 | full-v1c3-r1: escalate, full-v1c3-r2: escalate, full-v1c3-r3: explained | 72, 75, 40 |
| AL-OR7H3YTBWI | legitimate | unseen | 1 | full-v1c3-r1: explained, full-v1c3-r2: explained, full-v1c3-r3: escalate | 40, 35, 70 |
| AL-QQ6MHBBCTZ | legitimate | unseen | 2 | full-v1c3-r1: escalate, full-v1c3-r2: escalate, full-v1c3-r3: explained | 70, 70, 55 |
| AL-QVLFJYVLQM | legitimate | unseen | 1 | full-v1c3-r1: escalate, full-v1c3-r2: explained, full-v1c3-r3: escalate | 75, 40, 80 |
| AL-U46FWXUJE2 | legitimate | unseen | 2 | full-v1c3-r1: explained, full-v1c3-r2: escalate, full-v1c3-r3: explained | 45, 70, 45 |
| AL-WJ7I7LEC5H | legitimate | unseen | 2 | full-v1c3-r1: escalate, full-v1c3-r2: explained, full-v1c3-r3: escalate | 75, 35, 65 |

## Faithfulness

Claims are extracted by the same small model as the drafter and scored by scorer-v2; `docs/results/claim-audit.md` (task C1) audits the contradicted ones.

| Set | Repeat | Claims | Supported | Contradicted | Uncheckable |
|---|---|---|---|---|---|
| unseen | full-v1c3-r1 | 1326 | 88.2% | 2.3% | 9.5% |
| unseen | full-v1c3-r2 | 1317 | 88.4% | 0.8% | 10.9% |
| unseen | full-v1c3-r3 | 1310 | 85.6% | 0.8% | 13.6% |
| unseen | **pooled** | 3953 | 87.4% | 1.3% | 11.3% |
| dev | full-v1c3-r1 | 382 | 88.7% | 0.5% | 10.7% |
| dev | full-v1c3-r2 | 367 | 91.6% | 1.4% | 7.1% |
| dev | full-v1c3-r3 | 345 | 89.6% | 0.3% | 10.1% |
| dev | **pooled** | 1094 | 89.9% | 0.7% | 9.3% |
| all | full-v1c3-r1 | 1708 | 88.3% | 1.9% | 9.8% |
| all | full-v1c3-r2 | 1684 | 89.1% | 0.9% | 10.0% |
| all | full-v1c3-r3 | 1655 | 86.4% | 0.7% | 12.9% |
| all | **pooled** | 5047 | 88.0% | 1.2% | 10.9% |

## Citations

| Set | Cited ids (all repeats) | Resolve to an offered source | In force on the alert's date |
|---|---|---|---|
| unseen | 562 | 562/562 | 562/562 |
| dev | 168 | 168/168 | 168/168 |
| all | 730 | 730/730 | 730/730 |

Showcases against the gold list, summed over the repeats: required cited 61/69 (offered by the search 69/69), citations in gold 151/168, unknown ids 0.

## Failures (0)

None.
