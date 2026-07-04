# Raw Sources — Rule-based Transaction Monitoring Design and Nordic Vendor Landscape

Research date: 2026-07-03
Item: "Rule-based transaction monitoring design and Nordic vendor landscape" (Industry Practice)

---

## S1. Sumsub — AML Transaction Monitoring Rules & Scenarios (2025)
URL: https://sumsub.com/blog/aml-transaction-monitoring-rules-scenarios/
Authority tier: vendor/blog (secondary)

Excerpts / notes:
- Rule categories enumerated: geographical risk (high-risk jurisdictions, offshore, poor AML/CFT regimes), transaction behaviour (structuring = "a series of transactions just below reporting thresholds to evade detection"; rapid movement = "deposits followed by immediate withdrawals or transfers"; frequency contrasting with expected business), threshold-based (US $10,000 in 24h triggers reporting), customer profile (inconsistent source of funds, shared contact details across accounts, virtual office registrations), emerging tech (unjustified crypto platform transfers, excessive stored-value cards), account security (logins from unusual devices, multiple failed logins, frequent address changes).
- Layering detection example: monitoring if withdrawal amounts are ~10% less than original deposits.
Supports JSON claims: rule categories list, structuring/velocity/rapid-movement/geographic definitions, red_flags_indicators, threshold examples.

## S2. Deloitte Switzerland — Calibration of rule-based Transaction Monitoring vendor systems
URL: https://www.deloitte.com/ch/en/Industries/financial-services/blogs/calibration-of-rule-based-transaction-monitoring-vendor-systems.html
Authority tier: professional-services/industry (secondary)

Excerpts / notes:
- Statistical sampling establishes thresholds using historical data spanning 18+ months; balances sensitivity and specificity.
- BTL (Below-The-Line) testing: sample transactions just below alert thresholds to verify acceptable number of missed alerts vs risk tolerance.
- ATL (Above-The-Line) testing: review flagged transactions for true vs false positives; if true-positive rate too low, raise thresholds.
- Each scenario has configurable parameters (mainly minimum amount thresholds); institutions build simulation environments on historical data to test parameter effects before live deployment.
- Client segmentation: business-driven (top-down) and data-driven (bottom-up) segmentation.
- Quantified: "a data-driven calibration of an AML TM system leads typically to a reduction in alert volumes by 30%."
Supports JSON claims: calibration practices (ATL/BTL, statistical sampling, segmentation, simulation), quantitative_benchmarks (30% alert reduction; 18-month lookback).

## S3. Trapets — company & InstantWatch (multiple pages)
URLs:
- https://www.trapets.com/solutions/transaction-monitoring
- https://www.trapets.com/solutions/screening/pep-edge
- https://www.trapets.com/newsroom/press-releases/forex-bank-ab-changes-anti-money-laundering-system-to-trapets-instantwatch-aml/
- https://www.crunchbase.com/organization/trapets
Authority tier: vendor (secondary)

Excerpts / notes:
- Trapets: Swedish RegTech founded 2000; products for AML, KYC, market surveillance; trusted by 200+ companies; recognised among top-100 RegTech companies globally.
- InstantWatch platform: modular — InstantWatch Market (market surveillance), InstantWatch AML, InstantWatch KYC; also fraud/BI modules. AI-enhanced detection of unusual transaction patterns; risk-based approach.
- FOREX Bank AB migrated its transaction monitoring to Trapets InstantWatch AML.
- PEP Edge: PEP screening across Sweden, Norway, Finland, Denmark, Iceland and select EU institutions (Nordic focus).
Supports JSON claims: Trapets vendor profile, Nordic-market positioning, InstantWatch modules, Forex Bank reference client.

## S4. Alessa / SymphonyAI / ComplyAdvantage — vendor landscape roundups (2026)
URLs:
- https://alessa.com/blog/top-10-transaction-monitoring-software-solutions/
- https://www.symphonyai.com/resources/blog/financial-services/top-10-aml-software-banks-2026/
- https://complyadvantage.com/vendor/best-transaction-monitoring-software/
Authority tier: vendor/blog (secondary)

Excerpts / notes:
- NICE Actimize: AI-driven suite (transaction monitoring, CDD, sanctions screening); Suspicious Activity Monitoring (SAM) offers entity-centric models, machine learning, context-driven analytics; favoured by large, high-volume banks.
- SAS: mature AML analytics engine; transaction monitoring integrates with SAS Viya; supports behavioural analysis, scenario tuning, model customization.
- Napier AI: UK-based next-gen AML; AI/ML anomaly detection reducing false alerts; configurable platform with sandbox testing to refine rules without affecting live environment; adoption concentrated UK/Europe; supports mid-sized firms.
- ComplyAdvantage: real-time alerts, API-first for digital-first firms.
Supports JSON claims: vendor profiles (NICE Actimize, SAS, Napier), positioning by institution size.

## S5. Napier AI — Network analytics / graph databases in AML
URL: https://www.napier.ai/post/network-analytics-aml
Authority tier: vendor (secondary)

Excerpts / notes:
- Entity resolution: resolving multiple disparate records referencing the same real-world entity despite inconsistencies; maps identities sharing addresses/emails, companies sharing directors.
- Community detection: identifies networks of coordinated actors (mule operations); move from individual to group behaviour.
- Centrality: highlights important nodes/relationships (key players).
- Graph traversal: uncovers hidden connection chains relational DBs cannot efficiently process.
- Schemes: circular transactions, smurfing, money mule networks.
- Graph algorithms + unsupervised ML (DBScan) filter false positives.
Supports JSON claims: graph/network analytics techniques, entity resolution, mule/layering detection.

## S6. TigerGraph / Neo4j / Lucinity — graph analytics for ML detection
URLs:
- https://www.tigergraph.com/blog/money-laundering-detection-with-aml-graph-analytics-structuring-and-layering/
- https://neo4j.com/blog/fraud-detection/combating-money-laundering-aml-graph-algorithms/
- https://lucinity.com/blog/leveraging-graph-networks-in-fincrime-investigations
Authority tier: vendor/blog (secondary)

Excerpts / notes:
- Graph maps accounts/entities/transactions as a network vs isolated records; detects layering rings, mule chains, shell-company webs that standard TM misses.
- Techniques: community detection, centrality, path analysis, subgraph matching against typologies; multi-hop fund-flow tracing, circular movement, reconvergence points.
- Mule detection: controller at centre of many mule accounts; dormant accounts suddenly linked to high-velocity transactions.
Supports JSON claims: graph techniques, layering multi-hop, mule ring detection, dormancy+velocity mule pattern.

## S7. FluxForce — False positive rate statistics (2024)
URL: https://www.fluxforce.ai/statistics/false-positive-rates-transaction-monitoring
Authority tier: vendor/blog citing PwC (secondary, but PwC figure is widely reproduced)

Excerpts / notes:
- 90–95% of alerts from traditional rule-based TM are false positives (PwC analysis, cited since ~2017–2018).
- FP = share of alerts analysts close as non-suspicious, no SAR filed, no escalation.
- Well-calibrated institutions can reach <60% FP within 18–24 months of structured calibration.
Supports JSON claims: quantitative_benchmarks (90-95% FP; <60% achievable), rationale for calibration/graph adoption.

## S8. Wolfsberg Group — Statement on Effective Monitoring for Suspicious Activity (2024)
URLs:
- https://wolfsberg-group.org/resources/202/
- https://www.moneylaunderingnews.com/wp-content/uploads/sites/12/2024/07/Wolfsberg-Group-MSA-Statement-for-publication.pdf
Authority tier: industry body (Wolfsberg Group) — stronger secondary/quasi-standard

Excerpts / notes:
- 2024 Statement on Effective Monitoring; Part II "Transitioning to Innovation".
- Emphasises effectiveness/precision metrics; precision = proportion of alerts that are true positives.
- Frames move beyond pure automated transaction monitoring toward customer behaviour + attributes + transactions.
Supports JSON claims: calibration/effectiveness governance framing, cross-reference to SAR quality item, precision metric.

## S9. arXiv / ACM — academic mule detection on transaction graphs
URLs:
- https://dl.acm.org/doi/10.1145/3766918.3766933 (Enhancing AML by Money Mules Detection on Transaction Graphs, 2025)
Authority tier: academic (peer-reviewed conference)

Notes: confirms academic direction — graph neural / transaction-graph methods for mule detection; supports "modern techniques" claim.
