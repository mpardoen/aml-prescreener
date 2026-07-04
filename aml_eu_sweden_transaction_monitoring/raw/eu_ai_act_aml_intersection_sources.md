# Raw Sources — EU AI Act intersection with AML transaction monitoring / alert triage

Research date: 2026-07-03

---

## S1. Annex III (primary law) — artificialintelligenceact.eu/annex/3/
URL: https://artificialintelligenceact.eu/annex/3/

Quoted verbatim, point 5(b):
> "AI systems intended to be used to evaluate the creditworthiness of natural persons or establish their credit score, with the exception of AI systems used for the purpose of detecting financial fraud"

The eight Annex III high-risk domains: (1) Biometrics; (2) Critical infrastructure; (3) Education & vocational training; (4) Employment/worker management; (5) Access to essential private & public services and benefits (incl. creditworthiness/credit scoring, life/health insurance risk & pricing, emergency dispatch); (6) Law enforcement; (7) Migration/asylum/border control; (8) Administration of justice & democratic processes.

KEY FINDING: **AML / anti-money-laundering / transaction monitoring is NOT explicitly listed anywhere in Annex III.** The only finance-specific high-risk entry is point 5(b) (creditworthiness/credit scoring). Financial-fraud detection is carved OUT of that entry.

Supports JSON claims: key_facts (AML TM not named in Annex III; only 5(b) credit); the ambiguity thesis.

---

## S2. Recital 58 (primary law) — artificialintelligenceact.eu/recital/58/
URL: https://artificialintelligenceact.eu/recital/58/

Quoted verbatim:
> "AI systems provided for by Union law for the purpose of detecting fraud in the offering of financial services and for prudential purposes to calculate credit institutions' and insurance undertakings' capital requirements should not be considered to be high-risk under this Regulation."

Two carve-outs: (a) fraud detection in the offering of financial services; (b) prudential capital-requirement calculation. Credit scoring/creditworthiness remains high-risk.

Supports: key_facts (Recital 58 text and scope of the carve-out); regulatory_status.

---

## S3. Commission draft guidelines on high-risk classification (regulator guidance)
URLs:
- https://www.dlapiper.com/en/insights/publications/2026/06/eu-commission-draft-guidelines-on-classification-of-high-risk-ai-systems-key-points (403 on direct fetch)
- https://www.globalpolicywatch.com/2026/06/eu-ai-act-update-the-european-commission-publishes-draft-guidelines-on-hrais/ (403 on direct fetch)
- Content obtained via DLA Piper fetch (partial): draft guidelines published 19 May 2026, stakeholder consultation closing ~23 July 2026.

Notes from DLA Piper coverage:
- The fraud-detection exception under Annex III point 5(b) must be interpreted NARROWLY: "fraud detection must be the main intended purpose of the AI system."
- "The exception does not extend to AI systems used for AML/CFT checks." AML/CFT systems are regulated by separate EU legislation (AMLR/AMLD) and are not related to financial fraud.
- Commission illustration: a system mainly used "for pattern recognition and anomaly detection" for fraud may benefit from the exception even if output feeds creditworthiness/credit-scoring.
- AML/CFT systems are often out of scope of point 5(b) in any event since they are not typically intended to assess creditworthiness.

From first WebSearch synthesis (globalpolicywatch/dlapiper):
> "The Guidelines distinguish AI systems intended to be used for detecting financial fraud from those used for anti-money laundering and countering the financing of terrorism (AML/CFT), noting that the latter are not covered by the financial fraud detection exception under point 5(b) because they are regulated by separate EU legislation and are not related to financial fraud."

Supports: key_facts (Recital 58 carve-out does NOT cover AML/CFT; ambiguity); prototype_risk_flags (classification uncertainty).

---

## S4. EBA factsheet "AI Act: implications for the EU banking and payments sector" (industry/regulator body)
URLs:
- PDF: https://www.eba.europa.eu/sites/default/files/2025-11/d8b999ce-a1d9-4964-9606-971bbc2aaf89/AI%20Act%20implications%20for%20the%20EU%20banking%20sector.pdf
- A&O Shearman: https://finreg.aoshearman.com/eba-factsheet-on-implications-of-eu-ai-act-for-banking-and-payments-sector
- Regulation Tomorrow: https://www.regulationtomorrow.com/2025/11/eba-factsheet-ai-act-implications-for-the-eu-banking-and-payments-sector/ (403)

Notes:
- Published 21 November 2025.
- EBA established a dedicated workstream mapping high-risk AI requirements under the AI Act against EU banking/payments law, focused on AI for creditworthiness and credit scoring.
- Legislation mapped: Capital Requirements Regulation (575/2013), Consumer Credit Directive (2008/48/EC), Mortgage Credit Directive (2014/17/EU), Payment Services Directive (EU) 2015/2366 (PSD2).
- Key findings: (i) no significant contradictions between AI Act and EU banking/payment legislation; (ii) AI Act is complementary to existing sectoral framework which already provides comprehensive risk management.
- In banking/payments, AI used to evaluate creditworthiness or establish credit score of natural persons is high-risk; AI Act adds safeguards.
- No immediate changes to EBA guidelines and no new EBA guidelines planned. EBA to undertake 2026-2027 activities to promote common supervisory approaches and cooperation among NCAs and market surveillance authorities; work with AI Office and AI Board Subgroup on Financial Services.
- The factsheet's mapping centered on credit scoring; it did not center on fraud/AML transaction monitoring.

Supports: key_facts (EBA Nov 2025 findings); regulatory_status_and_dates; quantitative_benchmarks (legislation refs); source_authority_tier.

---

## S5. Digital Omnibus / deadline postponement (law firm coverage of amending act)
URLs:
- Gibson Dunn: https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes/
- Hogan Lovells: https://www.hoganlovells.com/en/publications/eu-legislators-agree-to-delay-for-highrisk-ai-rules
- aiactblog: https://www.aiactblog.nl/en/posts/digital-omnibus-high-risk-postponement-december-2027
- AI Act Service Desk timeline: https://ai-act-service-desk.ec.europa.eu/en/ai-act/timeline/timeline-implementation-eu-ai-act

Notes:
- Digital Omnibus on AI postpones stand-alone Annex III (use-based) high-risk obligations from 2 August 2026 to **2 December 2027** (~16-month deferral). AI embedded in Annex I regulated products deferred to 2 August 2028.
- Provisional political agreement reached 7 May 2026 (Council, Parliament, Commission). Parliament formal endorsement 16 June 2026; Council final green light 29 June 2026. Publication in Official Journal expected shortly (before 2 Aug 2026 target).
- Changes take legal effect only on formal adoption/publication in the Official Journal.

Supports: regulatory_status_and_dates (2 Dec 2027 Annex III deadline; provenance of that date).

---

## S6. Unit21 blog "EU AI Act 2026 FAQs: What Fraud and AML Teams Need to Know" (vendor)
URL: https://www.unit21.ai/blog/eu-ai-act-2026-faqs-what-fraud-and-aml-teams-need-to-know

Notes:
- Claims "Fraud detection, AML transaction monitoring, and credit scoring are explicitly classified as high-risk AI under Annex III." (NOTE: this is a vendor overstatement — Annex III does not name AML TM; see S1/S3. Treat as vendor interpretation, not primary law.)
- Applies whether built in-house or bought from vendors.
- Core obligations: traceability/explainability with audit trails; meaningful human oversight with real authority to override; data governance (relevant/representative/error-free data); ongoing monitoring & incident documentation.
- Penalties cited: up to €35 million or 7% of global annual turnover.
- Deadline cited: Aug 2, 2026 (pre-Omnibus figure).

Supports: key_facts (deployer obligations), prototype_risk_flags (human oversight, explainability), quantitative_benchmarks (penalties). Flag as vendor tier.

---

## S7. sanctions.io "What the EU AI Act Means for AML Compliance" (vendor/blog)
URL: https://www.sanctions.io/blog/what-the-eu-ai-act-means-for-aml-compliance

Notes:
- TM systems using ML "likely to be classified as high-risk," esp. those that generate alerts or close alerts without human review.
- Human-oversight framing: systems cannot close alerts, file SARs, terminate customer relationships, or freeze accounts without human approval or retrospective human review depending on risk level.
- Deadlines cited: 2 December 2027 (Annex III); 2 August 2028 (Annex I embedded).
- Suggests monitoring false-positive and false-negative rates within acceptable bounds (no numeric thresholds given).
- Penalties: €15 million or 3% of global turnover for high-risk violations; €35 million or 7% for prohibited practices.

Supports: key_facts (alert-triage actions requiring human oversight), quantitative_benchmarks (tiered penalties), red_flags/data_requirements (account closure/SAR/freeze events).

---

## S8. financialcrime.lu / CETL.lu — EC clarification on fraud/AML exemption (industry/regulator commentary)
URLs:
- https://financialcrime.lu/2025/05/26/EC-AI-Act-Exemption-Fraud-AML/
- https://cetl.lu/en/2025/05/26/AI-Act-Exemption-Fraud-AML.html

Notes (26 May 2025):
- Discusses CSSF (Luxembourg regulator) observation that AML/Fraud detection, initially surveyed as high-risk, is "actually excluded from the list of high-risk systems" per Annex III — i.e., practitioners themselves treat AML TM as generally outside Annex III's explicit list, reinforcing the ambiguity.
- Emphasises importance of not hindering legitimate AI uses for financial integrity.

Supports: key_facts (real-world regulator/practitioner reading that AML TM is generally outside Annex III's explicit list; ambiguity).
