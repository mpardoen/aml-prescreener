# Task 15 summary (written by orchestrator from the agent's final report; agent's Write was refused)

Status done, partial coverage: 17 findings, about 24 of 30 calls. Not exhaustive: 3 real-bank alert-scoring studies and 3 synthetic-data papers.

## Real bank data (all train on rule-generated alerts)
Studies: Jullum et al. 2020 (DNB, Norway; JMLC 23(1)); Eddin et al. 2022 (Feedzai, arXiv 2112.07508); Halford et al. 2025 (one major bank, 3 years of alerts; JMLC 28(7)).

- **Labels.** Jullum: "reported to the authority", stated as a proxy ("a financial institution rarely finds out if a money laundering suspect is actually guilty"). Eddin: "part of a SAR"; handles label delay with pseudo-labels and delays of 1 to 30 days. Halford: "analysts' historical decisions", SAR alerts oversampled 3x, target not defined explicitly; says reliance on analyst decisions "may have introduced potential bias".
- **Selection effect.** Only Jullum address it: they add a random sample of un-alerted transactions and investigated-but-unreported alerts; omitting either gave sub-optimal results; the gain from un-alerted transactions shows only when the test set includes them. None of the three models corrects for laundering that never produced an alert or SAR.
- **Baselines and metrics.** Baseline is the bank's own rule system or review-everything, not a competing model. Jullum: AUC, Brier, and PPP (share of transactions to review to reach a given true-positive rate): 36% fewer reviews at TPR 0.95, 51% at TPR 0.8. Eddin: recall at 20% false-positive rate, LightGBM baseline. Halford: ROC AUC, L2/SAR TPR and false-negative rate by top percentile, six-month pilot with no SARs missed.
- **Imbalance.** Jullum's test set is rebalanced (147 reported vs 4,820 non-reported), not production prevalence. Eddin: under 3% of alerted accounts suspicious.

## Synthetic data
- Altman et al. 2023 (AMLworld, arXiv 2306.16424): "the ground truth labels are complete, whilst many laundering transactions in real data are never detected"; reject accuracy, report minority-class F1.
- AMLGentex (arXiv 2506.13989): "the noisy nature of SARs, which often contain unverified or subjective suspicions"; can inject incomplete and inaccurate label noise; performance falls as label availability falls.
- Counterfactual-fairness paper (arXiv 2607.05101): annotations "may be noisy or incomplete, particularly for transactions labelled as negative".
- These do transaction- or account-level detection, not scoring of rule alerts. In the AMLSim family "alert pattern" means an injected typology, not a rule alert.

## Confidence
Medium for Eddin (two-column PDF extract, minor reflow). Low for Halford and the fairness paper (quotes from fetch summaries).

## Not found
- Any AML study that formally corrects for selection by the rule engine (reject inference or similar).
- Any analysis of inter-investigator agreement or label quality in alert decisions.
- Springer paper on automatic suppression of false-positive alerts (paywalled).
- Reite et al. 2025 (JMLC) and Bergquist 2024 (Chalmers thesis): abstracts only.
- Jensen et al. 2023 (SynthAML): known only from AMLGentex's description.

## Open questions
- Halford's quotes need checking against the full text.
- Whether Eddin exclude un-alerted accounts entirely (seems so, not stated).
