# Inputs for building and evaluating (round 3, gaps G9-G11)

Built from tasks 14-17. Quotes and locators are in each `tasks/<id>/findings.jsonl`. Most sources are preprints or authors' own claims; tier is given where a number appears.

## 1. Synthetic and open data (task 14)

| Dataset or generator | Licence | Content | Customer attributes | Alerts | Label |
|---|---|---|---|---|---|
| IBM AMLworld (NeurIPS 2023 datasets track) | CDLA-Sharing-1.0 | Up to 180m transactions; 8 patterns; laundering rate 1/807 to 1/1,750 | No | No | Per transaction, complete by construction |
| SAML-D (IEEE ICEBE 2023) | CC BY-NC-SA 4.0 | About 9.5m transactions; 28 typologies (17 suspicious); about 0.1% suspicious; UK-centred | No | No | Per transaction, with typology |
| SynthAML (Sci. Data 2023, Spar Nord) | Paper CC BY 4.0; data licence not verified | Synthetic copy of 20,000 real Danish alerts and over 16m transactions | Alerted clients only | Yes | Alert outcome (reported or dismissed), about 17% reported; not confirmed laundering |
| AMLSim (IBM) | Apache-2.0, last push 2025-09-17 | Parameter-driven simulator; "alert" means an injected typology | Limited | Typology flags and SAR output | Injected |
| PaySim (BTH, Sweden) | GPL-3.0, last push 2021 | Mobile-money fraud simulator | No | No | Fraud |
| AMLNet (preprint 2025) | CC BY-NC 4.0 | 1.09m transactions, AUSTRAC rules | Yes | Yes | Not validated on real data |
| TransXion (KDD 2026) | Not recorded | About 3m transactions, 50,000 entities with profiles | Yes | Not recorded | Injected |

- Realism claims come from each generator's authors. Exceptions: SynthAML's test (models trained on synthetic data kept their ranking on real data but scored lower) and TransXion's critique of earlier benchmarks as "edge-only and template-driven", made by a competitor.
- Not found: any independent audit against real bank data; whether the AMLworld generator code is public.

**Consequence (orchestrator's):** nothing off the shelf combines Swedish payment channels, customer profiles, rule alerts and ground truth. The one-pager's spike question ("custom script or existing generator") points to a custom generator. AMLSim (Apache-2.0) is the reusable option if a base is wanted; SAML-D and AMLNet are non-commercial; PaySim is GPL. The AMLA draft's para 82 supports testing on synthetic data.

## 2. Evaluating the ranking (task 15; partial coverage, six papers)

- **Ground truth in real-bank studies is a proxy.** Jullum et al. 2020 (DNB): label is "reported to the authority"; "a financial institution rarely finds out if a money laundering suspect is actually guilty". Eddin et al. 2022 (Feedzai, preprint): "part of a SAR", with label delays of 1 to 30 days. Halford et al. 2025: "analysts' historical decisions", which "may have introduced potential bias" (quotes from a fetch summary, low confidence).
- **Selection by the rule engine** is addressed only by Jullum, who add a random sample of un-alerted transactions. No study corrects for laundering that never produced an alert.
- **Baselines** are the bank's own rules or review-everything.
- **Metrics:** share of cases to review to reach a given true-positive rate (Jullum: 36% fewer at 0.95, 51% fewer at 0.8); recall at a 20% false-positive rate (Eddin); true-positive rate by top percentile, plus a six-month pilot (Halford); minority-class F1 instead of accuracy (AMLworld).
- **Synthetic data:** labels are complete (AMLworld's argument). AMLGentex can inject missing and wrong labels; performance falls as label availability falls.
- Not found: any study of agreement between investigators or of label quality in alert decisions.

**Consequence (orchestrator's):** the demo proposal compares the model "against the actual inspector decision". The literature treats that decision as a noisy proxy. With synthetic data the project has two labels and should report both: injected truth (does the crime land in the top decile) and the simulated analyst decision. The one-pager's "top decile" metric corresponds to Halford's top-percentile rate; Jullum's review-share measure is the alternative.

## 3. Language models in alert investigation (task 16)

| Tier | Study | Result |
|---|---|---|
| Peer-reviewed | SARSum (Feedzai, ECAI 2025) | Benchmark of 2,000 synthetic note sets; no model or analyst results |
| Preprint | Co-Investigator AI (PayPal, arXiv 2509.08380) | Six in-house raters: completeness 3.52 of 5, efficiency 3.06. Direct prompting fabricated interactions and transaction events; review cost cancelled time savings (no numbers) |
| Workshop preprint | OCBC mule narratives (arXiv 2607.17586) | Three open-weight models on 20 confirmed alerts: factual accuracy 4.20, 3.65, 2.55 of 5. Errors: tenfold magnitude errors, fabricated values, misread ratios |
| Preprint, synthetic | Torres et al. (arXiv 2604.19755) | Model-only triage PR-AUC 0.52 against 0.69 for a graph neural network; 0.71 with retrieval. Policy-hallucination rate 0.14 model-only, 0.02 full method |
| Central bank | Federal Reserve staff paper FEDS 2025-092 (sanctions name matching) | False positives down 92%, detection up 11%, about 10^4 times slower |
| Vendor | Hawk, Hummingbird, SumUp | No method; low confidence, from fetch summaries |

Not found: any controlled study of analysts using model drafts with time or errors measured; any EU, Swedish or FATF evaluation.

**Consequence (orchestrator's):** on the only comparison found, a language model alone ranks worse than a conventional model, and retrieval closes the gap. That argues for the model explaining and drafting on top of computed features, not ranking unaided. The documented narrative errors (magnitudes, invented events) are exactly what a deterministic check against the transaction data catches. Round 1's citation of arXiv 2604.19755 (PR-AUC 0.75, citation validity 0.98) does not match what task 16 read (0.71); check before reuse.

## 4. Measuring narrative faithfulness (task 17)

- **Error rate to expect:** RAGTruth data-to-text (Yelp JSON records): 68.6% of responses had at least one hallucination; 17.7% of flagged spans came from null values. Older data-to-text sets: 12-37% inconsistent outputs.
- **Extraction-and-compare** (RotoWire style): extract entity, value, relation tuples from the text and compare with the records. Extractor 92% precise; a rule template reached 99% precision.
- **Model judges:** response-level detection F1 72-78 prompted, 88.1 fine-tuned; span-level only 14.6-28.2. A few-shot judge with annotated examples: balanced accuracy 85.1% against 75.1% zero-shot. Human agreement in RAGTruth: 91.8% at response level, 78.8% at span level.
- **n-gram overlap** (BLEU, ROUGE): weak or negative correlation with humans when references diverge from the table.
- Not found: judge-against-human agreement on transaction-like records; anything on financial data; peer-reviewed guidance for small hand-built sets.

**Consequence (orchestrator's):** define faithfulness as the share of checkable claims in a narrative (amounts, dates, counts, counterparties, customer attributes) that match the alert's data, checked by extraction and comparison. This is the same choice round 2 made for legal citations (deterministic nuggets over a model judge). Test empty fields explicitly. Task 21 notes that "inflated by the high base rate" in one finding is the agent's inference, not the paper's.

## 5. The three headline numbers, restated with sources

| One-pager number | Definition supported by this round | Source |
|---|---|---|
| Ranking quality | Share of injected cases in the top decile, and share of alerts to review to reach a set true-positive rate; reported against injected truth and against the simulated analyst decision | Task 15 |
| Narrative faithfulness | Share of extracted claims matching the transaction and customer data; null-field cases reported separately | Task 17 |
| Citation accuracy | Cited provision exists, is the version in force on the alert's date, and supports the claim; deterministic scoring | Round 2 task 15; `alert-handling-requirements.md` section 1 for the date split |
