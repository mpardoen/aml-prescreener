# Task 14 summary: open synthetic/anonymised AML transaction datasets and generators

Findings are in findings.jsonl (about 25 lines). About 21 calls used of 30.

**Datasets found and checked**
- **IBM AMLworld** (Altman et al., NeurIPS 2023 D&B; arXiv 2306.16424 v3). Six Kaggle datasets (HI/LI x Small/Medium/Large), CDLA-Sharing-1.0 data licence, Kaggle page modified 2025-07-08.
  - Multi-agent "virtual world" of persons, companies and banks. Placement, layering and integration are modelled.
  - 8 named patterns plus laundering disguised as normal activity.
  - Per-transaction binary label, transitive through fund tracking.
  - Scale: up to 180M transactions; laundering rates 1/807 to 1/1,750 (Large).
  - No customer attributes and no alerts.
  - Authors' own realism checks: Federal Reserve distributions and an Italian bank's pattern rate. Stated limitation: parameter instability. The generator code appears unpublished.
- **SAML-D** (Oztas et al., Bournemouth with a Danske Bank co-author, IEEE ICEBE 2023). Kaggle licence CC BY-NC-SA 4.0, modified 2024-01-12.
  - 12 features, 28 typologies (11 normal, 17 suspicious), about 9.5M transactions, about 0.1% suspicious.
  - UK-centred, with high-risk countries and payment types; typology label present.
  - Typologies come from literature plus 8 expert interviews. No customer attributes or alerts.
  - Authors concede it is synthetic and its parameters are estimates. Models scored worse on it than on AMLSim, which the authors read as greater realism.
- **SynthAML** (Jensen et al., Aarhus/Spar Nord, Sci. Data 2023). Synthetic copy of 20,000 real Danish alerts and over 16M transactions, made with SDV Gaussian copulas. Paper is CC BY 4.0; the data licence was not verified.
  - Label is alert outcome (reported vs dismissed), not confirmed laundering.
  - Limitations: only alerted clients, about 17% reported, dates accurate only to the quarter.
  - Models trained on synthetic data kept their ranking on real test data but scored lower.
- **AMLSim** (IBM, Apache-2.0, last push 2025-09-17). Parameter-driven simulator with alert and SAR outputs.
- **PaySim** (Lopez-Rojas, BTH Sweden, GPL-3.0, last push 2021). Mobile-money fraud simulator; money-laundering cases added in 2019.
- **AMLNet** (Griffith, preprint 2025). 1.09M transactions, CC BY-NC 4.0, customer profiles, alerts, AUSTRAC rules. Not validated on real bank data.
- **TransXion** (KDD 2026). About 3M transactions, 50K entities with profiles. Its authors criticise all earlier benchmarks as edge-only and template-driven.

**Realism evidence:** all realism claims come from the generator authors, except SynthAML's real-versus-synthetic test and the TransXion critique (by a competing benchmark's authors).

## Not found
- Independent audit comparing any of these datasets with real bank data. OpenReview reviews of the AMLworld paper. Published studies that test for leakage in the IBM data.
- Verified Kaggle field lists for AMLworld and SAML-D. Dataset licences for SynthAML, PaySim and AMLSim output.
- Separate studies of BankSim, Elliptic, Elliptic2, DGraph. Elliptic is Bitcoin data rather than bank data and was not checked.

## Open questions
- Is the AMLworld generator code public?
- What is the SynthAML data licence on figshare?
