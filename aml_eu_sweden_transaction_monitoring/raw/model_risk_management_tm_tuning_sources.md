# Raw Sources — Model risk management and TM system tuning/validation

Research date: 2026-07-04

## 1. Finansinspektionen — Klarna decision (2024-12-11)
URL: https://www.fi.se/en/published/sanctions/financial-firms/2024/klarna-receives-a-remark-and-an-administrative-fine/
- Decision date: 11 December 2024. Fine: SEK 500 million (remark + administrative fine, ~USD 45-46m).
- Investigation/review period: 1 April 2021 – 31 March 2022.
- FI findings: general risk assessment "has not contained any assessments of how the bank's products and services could be used for money laundering or terrorist financing"; lacked "procedures and guidelines that capture all situations for when due diligence measures should be taken for customers that use Klarna's invoice product."
- KEY for this item: FI found Klarna "did not have procedures for model risk management." (Supports the claim that documented MRM procedures are an explicit FI supervisory expectation.)
- Klarna response: violations concerned regulatory interpretation; no actual money laundering identified.
- Corroborating secondary coverage (fine amount, ~$46m): FintechFutures, Fortune, OCCRP, amlwatcher.
- NOTE: task brief said "2022" but the FI decision is dated Dec 2024; the *review period* ends March 2022. Supports key_facts and regulatory_status_and_dates.

## 2. Abrigo — ATL/BTL testing
URL: https://www.abrigo.com/blog/optimizing-your-aml-program-with-above-the-line-below-the-line-testing/
- ATL/BTL = statistical method to tune TM thresholds around a baseline; balance false positives vs missed suspicious activity.
- BTL: examine transactions NOT flagged; sample just "below the line" to see if too many suspicious cases missed -> lower threshold.
- ATL: review transactions that WOULD be flagged; analyse true vs false positives.
- Adjust thresholds in test environment, re-generate alerts over a look-back (e.g., previous 6 months).
- Should be periodic, not one-time; regulators expect thorough process documentation.
- Supports key_facts (ATL/BTL definitions), quantitative_benchmarks (6-month look-back), red_flags_indicators.

## 3. ACAMS — Introduction to Best Practices (MRM & validation)
URL: https://www.acams.org/en/opinion/introduction-to-best-practices
- Model validations verify TM system accurately detects suspicious activity, thresholds calibrated to risk profile, models conceptually sound, data inputs complete/accurate.
- (403 on direct fetch; content drawn from search summary.) Supports key_facts validation objectives.

## 4. ACAMS — AML Rule Tuning (2020, PDF)
URL: https://www.acams.org/sites/default/files/2020-08/AML%20Rule%20Tuning-%20Applying%20Statistical%20and%20Risk-Based%20Approach%20to%20Achieve%20Higher%20Alert%20Efficiency.pdf
- Statistical + risk-based approach to rule tuning for higher alert efficiency. Supports tuning methodology.

## 5. Stout — Modernizing AML TM Model Risk Management
URL: https://www.stout.com/en/insights/article/modernizing-aml-transaction-monitoring-model-risk-management
- MRM modernization for TM. Supports key_facts (scope of MRM).

## 6. Deloitte Switzerland — Calibration of rule-based TM vendor systems
URL: https://www.deloitte.com/ch/en/Industries/financial-services/blogs/calibration-of-rule-based-transaction-monitoring-vendor-systems.html
- Vendor systems ship with default scenarios needing calibration; documented rationale, peer-group segmentation, periodic re-tuning. Supports governance/vendor-calibration claims.

## 7. Protiviti — Tuning Suspicious Transaction Monitoring Scenarios
URL: https://www.protiviti.com/sg-en/whitepaper/tuning-suspicious-transaction-monitoring-scenarios-combining-aml-expertise-and-data
- Combining AML expertise + data analytics for scenario tuning. Supports tuning practice.

## 8. Evalueserve — SR 21-8 / SR 11-7
URL: https://www.evalueserve.com/blog/sr-21-8-rationalizing-risk-management-for-bsa-aml-models-and-systems/
- SR 11-7 validation three pillars: conceptual soundness, ongoing monitoring, outcomes analysis; systematic performance evaluation over time; performance changes trigger re-validation.
- SR 21-8 (2021) rationalizes application of SR 11-7 principles to BSA/AML models/systems while giving primacy to existing BSA/AML regulation.
- Supports key_facts (SR 11-7/SR 21-8), quantitative_benchmarks (3 pillars, 2021).

## 9. Wolfsberg Group — Statement on Effective Monitoring for Suspicious Activity, Part I (2024)
URL: https://wolfsberg-group.org/resources/202/168
- Move beyond purely automated TM to broader "Monitoring for Suspicious Activity" (MSA) combining customer attributes/behaviour with transactions.
- Measure effectiveness by quality/usefulness of intelligence, not raw SAR/alert volume; seek feedback from authorities on report utility.
- Supports key_facts (Wolfsberg), prototype_risk_flags (volume-only metrics caution).

## 10. K2 Integrity — AML Model Validation
URL: https://www.k2integrity.com/en/aml-model-validation-transaction-monitoring-and-banking-compliance-risk-assessment/
- Validation services aligned to OCC 2011-12 / FRB SR 11-7 model risk governance. Supports validation framework claim.

## Additional context noted (not primary)
- arXiv 2605.04076 — Regulatory Governance Framework for AI-Driven Financial Fraud Detection (OCC, SR 11-7, CFPB, FinCEN). Academic, cross-ref to GenAI item.
