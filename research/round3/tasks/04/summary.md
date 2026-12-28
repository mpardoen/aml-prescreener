# Task 04 summary (resumed; 37 findings; ~47 calls used of 55 cap)

**Answer.** No primary EU or Swedish supervisory text found that expressly permits or forbids ML-based scoring, suppression or automatic closure of transaction-monitoring alerts, apart from the EBA/AMLA draft guidelines under Art. 26(5) (AMLD6-era mandate) and the Czech CNB benchmark.
- **EBA/AMLA draft (already recorded):** automated closure only where automated analysis shows no suspicious/unusual activity or other material risk indicators (draft para 78); decision logic understood and documented, with human oversight incl. periodic sampling for missed cases (para 79); deployment of AI is not itself evidence of effectiveness (paras 87-88); entity must be able to explain tool to authorities (para 90); no reliance on opaque third-party tools for material functions (para 91). Draft status, not final.
- **FI (Sweden):** Länsförsäkringar Bank 2022 treats the monitoring system as a "model" needing validation before use and after material change; SEK 90m. FI's 2024 AI survey is general. No FI guidance on alert closure found.
- **CNB (Czech):** technology-neutral; closing an alert without reconstructable reason is imprudent.
- **FATF 2021:** keep a human-analysis element for alerts/higher-risk areas; explainability; "alert scoring" listed as use; nothing on auto-closure.
- **Wolfsberg:** 2022 AI/ML Principles (responsibility stays with FI, validate regularly, margin for error weighed against risk severity) and 2025 MSA Part II (explainability of alerts, risk appetite for missed activity, guardrails reviewed); neither addresses auto-closure explicitly.
- **FCA:** FCG 3.2 names ML/AI "to triage existing alerts" as sophisticated tech; asks firms to justify automated triage; new system may flag different events if better-quality alerts overall; flags ML explainability/audit challenge. Guidance only.
- **MAS:** Dec 2024 AI MRM information paper: AML ML use noted; human-in-the-loop as a risk mitigant in materiality assessment. Not AML-specific.
- **Enforcement:** FinCEN v U.S. Bank (2018): fixed alert caps suppressed alerts; below-threshold testing showed ~50% SAR rate; bank stopped testing. US, non-ML; the nearest enforcement analogue found. Länsförsäkringar turned on validation, not alert handling.

## Not found
- Any EU/Swedish enforcement decision turning on ML or automatic closure of alerts.
- FI guidance on AI in AML monitoring; BaFin, DNB, ACPR texts (searches returned only vendor/secondary material).
- Final (adopted) EBA/AMLA guideline text.
- Final MAS AI Risk Management Guidelines text (PDF blocked to curl; not opened).
- FINTRAC Dec 2024, ACPR Crédit Agricole 2022 primary texts (not retrieved).
- FCA statements beyond FCG (AI Update, speeches) not opened.

## Open questions
- Is the EBA/AMLA draft para 78-79 wording unchanged in the final version?
- Do BaFin/DNB/ACPR have published expectations on auto-closure?
- Secondary source (Medium) cites a BaFin decision on automated false-positive filtering; unverified.
