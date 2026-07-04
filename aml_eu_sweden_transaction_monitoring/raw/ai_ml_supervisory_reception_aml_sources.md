# Raw Sources — AI/ML Supervisory Reception in AML

Research date: 2026-07-03
Topic: Published supervisory positions (EBA, FATF, national regulators) on ML for alert scoring/triage; documented bank deployments in Nordics/EU; EBA Guidelines on ML/TF risk factors (EBA/GL/2024/01); RegTech concentration risk and remote-onboarding/deepfake concerns.

---

## 1. EBA Opinion and Report on ML/TF risks (biennial), July 2025 — PRIMARY (industry body / EU supervisory)
URL: https://www.eba.europa.eu/sites/default/files/2025-07/13ae2f94-dc04-4a50-9f24-af2808e78944/Opinion%20and%20Report%20on%20ML%20TF%20risks.pdf
Commentary: https://financialcrime.lu/2025/07/28/EBA-Opinion-AML-CFT/

Extracted text (pdftotext, section 3.4 "The unthinking use of RegTech creates ML/TF risks"):
- "RegTech: poor implementation hampers potential for better controls" (para 8).
- Para 42: "RegTech, i.e. any range of applications of technology-enabled innovation for regulatory..." purposes.
- "...the use of RegTech solutions by obliged entities, and 15% consider that the risk has increased."
- "More than half of all CAs (55%) consider that outsourcing of RegTech poses a [significant risk]."
- "Relatedly, one third of CAs point to significant risks associated with institutions implementing RegTech solutions without adequate testing, failing to ensure the transparency and explainability of RegTech systems, and being unable to demonstrate the effectiveness of RegTech systems and tools."
- Para 45: "Thirty-two percent of CAs view concentration risks as significant, as relying heavily on a small number of RegTech solutions across many supervised entities can create systemic [risk]." — CONCENTRATION RISK
- Para 46: "Failure to ensure that RegTech solutions are fit for purpose can be serious: more than one third of CAs point to significant or very significant risks linked to the unthinking use of onboarding and CDD, transaction monitoring and screening RegTech solutions. Data from EuReCA suggest [weaknesses]..."
- Box 1 "Use of Artificial Intelligence": "Artificial Intelligence (GPAI) in the EU banking sector is still at an early stage, with banks mostly [experimenting/attempting] to integrate AI and machine learning into AML/CFT processes."
- Box 7 "Case study on misuse of AI during remote onboarding": criminal networks exploiting "generative artificial intelligence technologies – such as deepfakes – to bypass standard remote [identity verification]." Perpetrators "create convincing fraudulent narratives, generate fake documents through deepfake technologies, and automate laundering processes that evade detection systems."
- "One third of all CAs were concerned that TF risks were insufficiently managed."
- Crypto: "2.5-fold increase in authorized crypto asset service providers (CASPs)" 2022–2024 → concentration risk in fast-growing sector.
- Reporting period: January 2022 to December 2024.

Supports JSON claims: RegTech concentration risk (32%), outsourcing risk (55%), testing/explainability/effectiveness (one third), deepfake/remote onboarding, AI at early stage, quantitative benchmarks.

NOTE: These RegTech-concentration/deepfake findings come from the 2025 biennial EBA Opinion on ML/TF risks — NOT literally from EBA/GL/2024/01. The task description conflates the two; JSON clarifies.

---

## 2. EBA/GL/2024/01 — Guidelines amending ML/TF Risk Factors Guidelines (EBA/GL/2021/02) — PRIMARY (regulator guidance)
Final Report URL: https://www.eba.europa.eu/sites/default/files/2024-01/a3e89f4f-fbf3-4bd6-9e07-35f3243555b3/Final%20Amending%20%20Guidelines%20on%20MLTF%20Risk%20Factors.pdf
FIN-FSA release: https://www.finanssivalvonta.fi/en/publications-and-press-releases/supervision-releases/2024/amendment-to-european-banking-authoritys-mltf-risk-factors-guideline-applicable-as-of-30-december-2024/
CMS: https://cms-lawnow.com/en/ealerts/2024/01/new-eba-guidelines-to-manage-aml-risks-as-part-of-the-activities-of-crypto-asset-service-providers

- Issued 16 January 2024; applies from 30 December 2024.
- Extends the ML/TF Risk Factors Guidelines to Crypto-Asset Service Providers (CASPs); adds crypto-specific risk factors and CDD instructions; instructs credit/financial institutions on assessing risks from crypto customers.
- CASP-specific risk drivers: instant global transfer of crypto-assets, cross-jurisdiction onboarding, anonymity-favouring products.

Supports JSON claims: EBA/GL/2024/01 scope, dates, in-force status.

---

## 3. FATF (2021) Opportunities and Challenges of New Technologies for AML/CFT — PRIMARY (standard-setter)
URL: https://www.fatf-gafi.org/en/publications/Digitaltransformation/Opportunities-challenges-new-technologies-for-aml-cft.html
PDF (403 on direct fetch): https://www.fatf-gafi.org/content/dam/fatf-gafi/guidance/Opportunities-Challenges-of-New-Technologies-for-AML-CFT.pdf.coredownload.pdf
Napier summary: https://www.napier.ai/post/fatf-new-aml-technologies-report

- Published 1 July 2021.
- ML's greatest advantage: "learn from existing systems, reducing the need for manual input into monitoring, reducing false positives and identifying complex cases, as well as facilitating risk management."
- AI/ML can counter "defensive compliance" via "real-time, quick and more accurate data analysis."
- Supervisory position: "supervisors should be expected to understand the models used in AI tools" while "financial institutions should remain responsible for the technical details of the technologies, prior to their deployment."
- Challenges: adapting processes to not-fully-tested systems, cost, staff training, legacy replacement.

Companion: FATF (2021) "Digital Transformation of AML/CFT" (April 2021). https://www.fatf-gafi.org/en/publications/Digitaltransformation/Digital-transformation.html

Supports JSON claims: FATF supervisory position on ML for TM/alert triage, false-positive reduction, explainability, responsibility allocation.

---

## 4. EY Nordic Transaction Monitoring Survey 2025 / "How AI is reshaping transaction monitoring" — INDUSTRY (advisory)
URL: https://www.ey.com/en_se/insights/financial-services/how-ai-is-reshaping-the-future-of-transaction-monitoring
Nordic survey: https://www.ey.com/en_no/insights/financial-services/nordic-aml-transaction-monitoring-survey

- 30% of Nordic banks have already implemented AI in transaction monitoring.
- 75% plan to further invest in AI for TM.
- 67% plan to increase investment in staff training on AML detection.
- EY Nordic Banking Fraud Survey 2024: 43% believe AI will significantly enhance fraud detection/prevention/AML.
- Four AI use cases cited: rule tuning, case-narrative generation, SAR generation, customer clustering (aspirational, not measured).
- High false-positive rates remain a challenge; banks anticipate rising alert volumes over next two years.

Supports JSON claims: Nordic adoption rates, deployment posture, use cases, quantitative benchmarks.

---

## 5. Danske Bank ML fraud-detection deployment — INDUSTRY / vendor case study
URLs:
- https://www.bestpractice.ai/ai-case-study-best-practice/danish_danske_bank_increases_payment_fraud_detection_by_60%25_and_reduces_false_positives_by_50%25_with_machine_learning
- https://ai.business/case-studies/enhancing-fraud-detection-through-ai-a-danske-bank-journey/

- Legacy hand-crafted rules: false-positive rate ~99.5% of flagged transactions.
- With ML: +60% real-time fraud detection, -50% false positives.
- Champion/challenger anomaly-detection architecture; scores transactions in <300 ms.
- Covers online transactions, credit cards, mobile payments.

CAVEAT: This is fraud detection (payment fraud), not strictly AML/CFT transaction monitoring. Used as a Nordic ML-deployment benchmark and analogue; flagged in JSON.

Also: "A Nordic Financial Group achieved 84% false positive alert reduction with 24,000 alerts eliminated" (SymphonyAI vendor claim, unnamed group).

---

## 6. Finansinspektionen (Sweden) — regulator supervisory posture
URLs:
- https://www.fi.se/en/bank/money-laundering/news-money-laundering/
- https://fincrimecentral.com/sweden-compliance-risks-2026-aml-report/
- https://www.napier.ai/post/sweden-aml-compliance

- FI published "Prioritised risks related to money laundering and terrorist financing" (March 2025); flags digital banking, small/mid-size banks, crypto actors, client fund accounts.
- AML/CFT a key FI supervisory priority for 2026.
- FI position (per commentary): AI adoption is becoming widespread while risk management and governance often lag — expects governance/model-risk frameworks to accompany AI/ML use.

Supports JSON claims: national-regulator (Swedish) reception; governance-lag concern.

CAVEAT: FI's specific written stance on ML for alert scoring is largely paraphrased via secondary commentary; direct FI publication text not fully quoted → marked uncertain.

---

## Authority tiering
- Primary/standard-setter & regulator guidance: FATF 2021 report; EBA/GL/2024/01; EBA 2025 biennial Opinion on ML/TF risks (industry body / EU supervisory).
- Regulator: Finansinspektionen (partly via secondary commentary).
- Industry/advisory & vendor: EY Nordic survey; Danske Bank case study; SymphonyAI/Napier.
