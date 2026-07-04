# Raw Sources — Analyst workflow: intake through SAR/STR filing

Research date: 2026-07-03

## S1 — One Constellation, "Alert Triage Workflows: SLA Benchmarks & Case Standards"
URL: https://one-constellation.com/blog/alert-triage-workflows/
Tier: vendor/industry blog

Notes / excerpts:
- Three risk-based priority tiers with SLAs:
  - P1 (Immediate Risk): sanctions matches, TF suspected, high-risk customers, large transactions. SLA: "same-day initial review, typically within 4 hours of generation during business hours; 24-hour maximum to initial disposition."
  - P2 (Material Suspicion): standard-risk customers with typology patterns, PEPs. SLA: initial review within 5–10 business days; full disposition within 30 days.
  - P3 (Baseline Review): low-risk customers with marginal triggers, repeat benign patterns. SLA: review within 30 days; full disposition within 60 days.
- Four-level review structure / escalation path:
  1. L1 Analyst: initial examination of alert, transactions, customer KYC, supporting data
  2. L2 Investigation: deeper analysis — counterparty verification, source-of-funds review, adverse media checks
  3. Senior Compliance: pattern assessment across customer history; SAR recommendation decision
  4. MLRO Sign-off: final approval for SAR filings and material relationship actions
- Documentation requirements: every case file must include alert rule and trigger attributes, complete transaction details, customer KYC snapshot, external data reviewed (explicitly documenting negative results), customer engagement summaries, substantive reasoning for disposition, and approval chain with timestamps.
- Key inspection finding quote: "your case-handling documentation does not allow us to verify the quality of your decisions" — thin documentation creates findings regardless of correct dispositions.
Supports: key_facts (tiered SLAs, L1/L2/senior/MLRO roles, documentation), red_flags_indicators (process signals), quantitative_benchmarks (4hr/24hr/30/60 day SLAs).

## S2 — FluxForce / Facctum / Flagright, false-positive & productivity statistics
URLs:
- https://www.fluxforce.ai/statistics/false-positive-rates-transaction-monitoring
- https://www.facctum.com/blog/aml-false-positive-report
- https://www.flagright.com/post/understanding-false-positives-in-transaction-monitoring
Tier: vendor/industry blog (90-95% figure originally PwC ~2017-2018)

Notes / excerpts:
- 90–95% of AML transaction monitoring alerts are false positives (benchmark originates from PwC analysis ~2017–2018, reproduced in later surveys). Measures share of TM alerts analysts close as non-suspicious after manual review, no SAR filed, no escalation.
- Rule-based AML TM systems: 95–99% false positive rates in most production deployments; AI-powered systems reduce to 40–55%.
- Compliance teams spend up to 90% of their time investigating alerts that do not result in action.
- "a healthy timeframe for SARs management is 20 minutes per SAR."
- Cost: $25–$50 per alert.
- Global AML compliance spend estimated $274 billion annually (Lucinity).
Supports: quantitative_benchmarks, summary, implications_for_prototype.

## S3 — Multiple (ComplyAdvantage, Tamr, SRA, Skillcast) — Three Lines of Defence & MLRO
URLs:
- https://complyadvantage.com/insights/what-are-the-compliance-teams-three-lines-of-defense/
- https://www.tamr.com/blog/winning-the-aml-war-the-three-lines-of-defense-for-financial-institutions
- https://www.sra.org.uk/solicitors/resources/money-laundering/guidance-new-money-laundering-compliance-officers/
- https://www.skillcast.com/blog/money-laundering-reporting-officer-responsibilities
Tier: industry body / regulator guidance (SRA)

Notes / excerpts:
- First line of defence: customer-facing / business operations; front-line staff who capture information and raise internal reports.
- Second line: AML compliance function — MLRO / compliance officer; policies, monitoring, reporting, controlling; the AML officer is the contact point for internal and external authorities and is responsible for reporting suspicious transactions.
- "Nominated Officer" (UK POCA 2002 / Terrorism Act 2000) legal designation for the person tasked to review SARs and file to the FIU.
- Internal reports must be assessed against a documented methodology, with decisions recorded in structured logs capturing timing, rationale, and any DAML (Defence Against Money Laundering) requests.
- Third line: internal audit — evaluates efficiency of AML/CFT policies, controls, procedures.
Supports: key_facts (three lines of defence, internal SAR vs external filing, MLRO/nominated officer distinction).

## S4 — Lucinity, "Demystifying the AML Investigation Process"
URL: https://lucinity.com/blog/demystifying-the-aml-investigation-process-a-complete-guide-to-anti-money-laundering-workflows-for-compliance-teams
Tier: vendor blog

Notes / excerpts:
- Six sequential phases: (1) Alert Generation (TM, CDD, third-party reports, law enforcement); (2) Alert Triage — "preliminary analysis of alerts to determine their validity and the necessity of further investigation"; (3) Case Investigation — transaction histories and customer profiles; (4) Review and Decision Making — "assessment by experienced investigators or compliance specialists"; (5) Reporting — filing with FIU when suspicious activity confirmed; (6) Feedback and Learning.
- Global AML compliance spend estimated $274 billion annually.
Supports: key_facts (workflow phases), summary.

## S5 — Central Bank UAE Rulebook 4.1 (search snippet only; page 403 on direct fetch)
URL: https://rulebook.centralbank.ae/en/rulebook/41-alert-review-case-investigation-and-str-or-sar-decision-making
Tier: regulator guidance

Notes (from search result snippet):
- Where facts at alert-review stage may be sufficient to warrant an STR/SAR without further investigation, employees should immediately escalate to the designated STR/SAR decision authority for expedited review.
- For activity requiring further investigation, employees conduct and complete (at least preliminarily) an investigation, document the results of research/analysis, and make a recommendation whether an STR/SAR should be filed.
Supports: key_facts (escalation to STR decision authority, recommendation documentation).

## S6 — Prior item (Sweden-specific), from alert_handling_sar_documentation_requirements.json
Cross-reference within this outline.
Key reused facts (already sourced there to Lag 2017:630, AMLR, Finanspolisen goAML):
- Sweden: obliged entity reports to Finanspolisen (FIU within Polismyndigheten) "utan dröjsmål"/without delay, filed via goAML e-service (fipogoaml.polisen.se).
- AMLR (Reg (EU) 2024/1624) Art. 69: reports transmitted by the compliance officer; reply to FIU requests within 5 working days (down to <24h urgent). Applies from 10 July 2027.
- Finanspolisen received ~56,136 SARs in 2023 (+~24% YoY).
- Tipping-off prohibition (meddelandeförbud); 5-year (max 10-year) record retention.
Supports: summary, key_facts (Sweden channel), quantitative_benchmarks, cross_references.
