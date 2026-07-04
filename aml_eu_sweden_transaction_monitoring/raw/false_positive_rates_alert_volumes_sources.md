# Raw Sources — False-positive rates, alert volumes, analyst time per alert

Research date: 2026-07-03. Category: Industry Practice.

## 1. FATF (June 2025) — Guidance on Financial Inclusion and AML/CFT Measures
- Landing: https://www.fatf-gafi.org/en/publications/Financialinclusionandnpoissues/guidance-financial-inclusion-aml-tf-measures.html (HTTP 403 to WebFetch; content confirmed via search + Ripjar summary)
- PDF: https://www.fatf-gafi.org/content/dam/fatf-gafi/guidance/Guidance-Financial-Inclusion%20-Anti-Money-Laundering-Terrorist-Financing-Measures.pdf.coredownload.pdf
- Feb 2025 standards update: https://www.fatf-gafi.org/en/publications/Fatfrecommendations/update-standards-promote-financial-conclusion-feb-2025.html

Notes / excerpts (via Ripjar key-takeaways + FATF search snippet):
- Publication date: June 2025 guidance; underlying amendments adopted Feb 2025 plenary.
- Changes to Recommendation 1 and its Interpretive Note; corresponding amendments to INR.10 (CDD) and INR.15 (new technologies) and Glossary definitions.
- "commensurate" replaced with "proportionate" — a measure that "appropriately corresponds to the level of identified risk and effectively mitigates the risks."
- Countries "required to allow and encourage simplified measures in lower risk scenarios."
- FATF "long recognised the harmful impact" of de-risking; warns against "wholesale cutting loose of entire classes of customers."
- Legitimises "digital and non-face-to-face onboarding" with safeguards.
- NRAs to consider financial exclusion as a possible systemic risk; exclusion "can actually increase the risk of financial crime" by pushing to "unregulated alternatives" and "black markets."
- ~1.4 billion adults unbanked worldwide (World Bank Findex, cited by FATF).
SUPPORTS: key_facts (FATF/de-risking/proportionality), regulatory_status_and_dates, quantitative_benchmarks (1.4bn), summary.

## 2. LexisNexis Risk Solutions — True Cost of Financial Crime Compliance (2023 cycle)
- EMEA press release ($85bn): https://risk.lexisnexis.com/global/en/about-us/press-room/press-release/20240306-true-cost-of-compliance-emea
- US & Canada ($61bn): https://risk.lexisnexis.com/about-us/press-room/press-release/20240221-true-cost-of-compliance-us-ca
- APAC ($45bn): https://risk.lexisnexis.com/global/en/about-us/press-room/press-release/20240306-true-cost-of-compliance
- Entity-resolution / false-positive article: https://risk.lexisnexis.com/insights-resources/article/entity-resolution-redefining-false-positive-problem

Excerpts (via WebSearch of LexisNexis):
- "Personnel costs are driven up by false positive rates that run 90 to 95 percent at many banks."
- "when 93 percent of alerts close as non-suspicious, every one still requires a human to review and document it."
- Worked example: "$10 billion bank generating 10,000 monthly alerts ... burns roughly 8,400 analyst-hours per month ... At $75 per hour fully loaded, that's $7.5 million per year in wasted review time before any actual investigation work begins."
- Total compliance cost: EMEA $85bn; US & Canada $61bn; APAC $45bn.
- Cost rose for ~98% (EMEA) / 99% (US & Canada) of institutions.
- Methodology: Forrester online survey, 1,181 senior FI decision-makers, fieldwork May-June 2023.
SUPPORTS: false-positive rate 90-95%, cost figures, analyst-hours/cost example (key_facts, quantitative_benchmarks, summary).

## 3. Facctum — AML False Positive Rates 2026 Report
- https://www.facctum.com/blog/aml-false-positive-report

Excerpts (via WebFetch):
- "AML false positive rates typically range between 85% and 95%."
- "Daily Alerts (Large Institutions): 10,000+."
- "Average Investigation Time Per Alert: 20 – 60 minutes."
- "9,000 false positive alerts per day" / "4,500 analyst hours"; "over 500 full time analysts annually" (worked example).
- "Alerts Resulting In SARs: 1% – 5%."
- "compliance teams spend up to 90% of their time investigating alerts" with no action.
- Cites FATF, FCA, BIS, IMF as bodies; no PwC/LexisNexis third-party citations; no cost-per-alert figure.
SUPPORTS: FP range 85-95%, alert volume, time-per-alert, SAR conversion (key_facts, quantitative_benchmarks, red_flags KPIs).

## 4. FluxForce — False Positive Rates in Transaction Monitoring
- https://www.fluxforce.ai/statistics/false-positive-rates-transaction-monitoring
- https://www.fluxforce.ai/blog/aml-transaction-monitoring-how-ai-cuts-false-positives-by-60

Notes (via WebSearch):
- 90-95% of alerts are false positives per "PwC analysis cited across industry research since 2018."
- Some cite 95-99% for rule-based systems.
- ML models "reduce false positive rates from 95-99% down to 40-50% in production" (vendor claim — treat as marketing).
- Also relayed a vendor claim: "FATF ... global cost of AML compliance now exceeds $180 billion annually" [UNCERTAIN — not traced to primary FATF doc].
SUPPORTS: PwC 90-95% anchor, 95-99% range, ML reduction claim, $180bn caveat (key_facts, quantitative_benchmarks, prototype_risk_flags).

## 5. Vendor commentary on per-alert time (Tookitaki / Flagright)
- https://www.tookitaki.com/compliance-hub/aml-transaction-monitoring
- https://www.flagright.com/post/how-ai-forensics-fixes-alert-overload-for-aml-compliance-analysts

Notes (via WebSearch):
- "20 minutes per alert if the review is thorough"; L1 "five to fifteen minutes"; mid-to-large banks "30 to 90 minutes per alert manually gathering data and writing disposition narratives"; "30 minutes" common assumption.
SUPPORTS: time-per-alert range (key_facts, quantitative_benchmarks).

## 6. Europol — AML framework effectiveness
- https://www.europol.europa.eu/media-press/newsroom/news/global-anti-money-laundering-framework-%E2%80%93-europol-report-reveals-poor-success-rate-and-offers-ways-to-improve

Notes (via WebSearch):
- "only 1% of criminal proceeds being confiscated" (2016 report); later framings "below 2%"; "98.9% of estimated criminal proceeds remain unrecovered."
- ~70% of EU criminal networks use money laundering.
SUPPORTS: system-level ineffectiveness framing (key_facts, quantitative_benchmarks).

## 7. Ronald F. Pol (2020) — "Anti-money laundering: The world's least effective policy experiment?"
- Policy Design and Practice, Vol 3. Cited via search.
- "<0.1% of criminal proceeds are seized while AML costs vastly exceed assets recovered."
SUPPORTS: academic critique (key_facts, quantitative_benchmarks, source_authority_tier).

## 8. De-risking / financial inclusion background
- FATF action to tackle de-risking: https://www.fatf-gafi.org/en/publications/fatfrecommendations/documents/fatf-action-to-tackle-de-risking.html
- FSB correspondent banking: https://www.fsb.org/2016/10/guidance-on-correspondent-banking-services/
- ACAMS de-risking & financial inclusion: https://www.acams.org/en/opinion/de-risking-and-financial-inclusion

Notes (via WebSearch):
- De-risking terminates relationships with entire regions/classes; hits MSBs, charities in high-risk regions, correspondent banks.
- "De-risking can result in financial exclusion, less transparency and greater exposure to money laundering ... risks."
- "not in line with the FATF Recommendations"; exclusion should be "the exception, not the rule."
- Drivers: profitability, reputational risk, low risk appetite, regulatory burden, sanctions.
SUPPORTS: de-risking harm content (key_facts, prototype_risk_flags, summary).

## Claim-to-source map (summary)
- 90-95% FP -> LexisNexis (#2), FluxForce/PwC (#4); 85-95% -> Facctum (#3); 95-99% -> FluxForce (#4).
- 10,000+ daily / 10,000 monthly alerts -> Facctum (#3) / LexisNexis (#2).
- 20-60 / 30-90 min per alert -> Facctum (#3) / Tookitaki-Flagright (#5).
- 1-5% SAR conversion -> Facctum (#3).
- Compliance cost $85/61/45bn -> LexisNexis (#2). $180bn [uncertain] -> FluxForce (#4).
- ~$7.5m/yr, 8,400 hrs example -> LexisNexis (#2).
- ~1% proceeds confiscated / <0.1% seized -> Europol (#6) / Pol 2020 (#7).
- FATF proportionate/simplified/de-risking/1.4bn unbanked -> FATF 2025 (#1), de-risking bg (#8).
