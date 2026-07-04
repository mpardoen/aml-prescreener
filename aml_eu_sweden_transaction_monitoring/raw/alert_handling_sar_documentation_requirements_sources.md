# Raw Sources — Alert handling and SAR/STR documentation, timelines, and record-keeping (Sweden / EU)

Research date: 2026-07-03

## S1 — Lag (2017:630) om åtgärder mot penningtvätt och finansiering av terrorism (Swedish AML Act), via lagen.nu
URL: https://lagen.nu/2017:630
Also official consolidated text: https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/lag-2017630-om-atgarder-mot-penningtvatt-och_sfs-2017-630/

Notes / excerpts (English gloss from fetch, exact section numbers approximate and flagged uncertain):
- Monitoring: obliged entities must continuously monitor/assess customer activities and transactions to detect potential ML/TF (Ch. 3 "Kundkännedom" includes övervakning; commonly 3 kap. 4 §).
- Reporting: report "without delay" ("utan dröjsmål") to the Police Authority (Finanspolisen) when there is reasonable suspicion a transaction/activity involves ML/TF — 4 kap. 3 §.
- Refrain from executing: operators must refrain from executing a suspicious transaction, unless not possible or refraining would obstruct investigation; report instead.
- Tipping-off / confidentiality ("tystnadsplikt", meddelandeförbud): may not disclose to the customer or third party that an assessment/report is being, has been, or will be made — 4 kap. 9 §. Exceptions allow sharing with supervisory/law-enforcement authorities.
- Record retention: documents and information (CDD and transactions) kept five years, counted from when the transaction/measure was carried out or, for a business relationship, from when the relationship ended; supervisory authority may extend to a maximum of ten years — commonly 5 kap. 3 §.

Supports: key_facts (reporting without delay, refrain, tipping-off, 5-year retention extendable to 10), regulatory_status_and_dates, red_flags_indicators (N/A), quantitative_benchmarks (5/10 years).

## S2 — Polismyndigheten / Finanspolisen goAML portal + reporting guidance
URLs:
- goAML portal: https://fipogoaml.polisen.se/Home
- Reporting guidance (PDF, "Report suspected money laundering and terrorist financing"): https://polisen.se/siteassets/dokument/om-polisen/penningtvatt/bq_pol030_vagledning_fipo_uk_ta_pf.pdf
- Finanspolisen page: https://polisen.se/om-polisen/polisens-arbete/finanspolisen/
Note: PDF fetched as binary and not machine-readable in this session; cited from title/context only.

Supports: key_facts (goAML operated by Finanspolisen/Polismyndigheten as the filing channel), summary.

## S3 — Morlings (AML law firm) glossary: goAML, FIU, SAR, STR, AML Act
URLs:
- goAML: https://morlings.se/en/glossary/goaml/
- FIU/FIPO: https://morlings.se/en/glossary/financial-intelligence-unit-fiu-fipo/
- SAR: https://morlings.se/en/glossary/sar-suspicious-activity-report/
- STR: https://morlings.se/en/glossary/suspicious-transaction-report-str/
- AML Act: https://morlings.se/en/glossary/anti-money-laundering-act/

Excerpts:
- "In Sweden, the system is administered by the Swedish Financial Intelligence Unit (Finanspolisen) within the Swedish Police Authority (Polismyndigheten)."
- Filing methods: "logging into the system and filing a report, or by submitting structured data" (web form OR structured/XML data upload).
- Report content: "describing the event, providing customer details and explaining the grounds for suspicion."
- Scope: "The reporting obligation applies even if the transaction is refused and therefore not carried out."
- Obliged entities: banks, law firms, insurers, estate agents, accounting consultants.
- Retention: "keep documents and information for five years... calculated from when the action or transaction was performed, or... from when the [business] relationship ended."
- Confidentiality: Ch. 4 §9 tipping-off prohibition; exception for supervisory/crime-prevention authorities.

Supports: key_facts (goAML content, two filing modes, attempted/refused transactions still reportable), data_requirements_synthetic_mapping, source_authority_tier (industry/legal commentary).

## S4 — EU AMLR, Regulation (EU) 2024/1624 — Article 69 (Reporting of suspicions) and record-keeping
URLs:
- amlr.eu Art. 69: https://amlr.eu/article-69-reporting-of-suspicions/
- EUR-Lex full text: https://eur-lex.europa.eu/eli/reg/2024/1624/oj/eng
- New reporting obligations overview: https://anti-money-laundering.eu/new-reporting-obligations-under-chapter-v-amlr/

Excerpts:
- Art. 69: "All suspicious transactions, including attempted transactions and suspicions arising from the inability to conduct customer due diligence shall be reported" to the FIU of the Member State where the obliged entity is established; report when the entity "knows, suspects or has reasonable grounds to suspect" funds are proceeds of crime or linked to terrorist financing.
- FIU information requests: obliged entities "shall reply to requests for information by the FIU within 5 working days"; in justified/urgent cases FIUs may shorten to "less than 24 hours" or extend beyond 5 working days.
- Compliance officer transmits reports (Art. 69(6)); good-faith disclosure does not breach confidentiality and protects the discloser from liability/retaliation.
- Refraining from transactions is in Art. 71 (postponement); tipping-off prohibition is in Art. 73 (per fetch note).
- Record retention of STR copies under Art. 77.

Supports: key_facts (EU AMLR future framework: attempted transactions, 5-working-day FIU response, compliance officer, Art. 71/73/77), regulatory_status_and_dates (AMLR applies 10 July 2027).

## S5 — Finanspolisen 2023 annual report coverage (quantitative benchmarks)
URLs:
- Verified.eu: https://www.verified.eu/articles/key-findings-from-finanspolisens-2023-annual-report---suspicious-activity-reports-on-the-rise
- Pliance: https://pliance.io/insights/key-takeaways-from-finanspolisens-2023-report

Figures:
- 2023: Finanspolisen received 56,136 suspicious activity reports (per search summary of the report), +24% vs 2022. [absolute figure uncertain — flag]
- Accounting/auditing firms more than doubled their submissions in 2023.
- Growth attributed to better detection, expanded reporting population, and new information-sharing chapter (2023).

Supports: quantitative_benchmarks (SAR volume/trend), summary.

## S6 — Zigram Sweden AML guidance 2025 / FI coordinating body
URLs:
- https://www.zigram.tech/resources/sweden-aml-guidance-2025/
- https://www.fi.se/en/bank/money-laundering/coordinating-body-of-the-swedish-police/
Supports: context on Swedish Police expectations, FI supervision role.

## Uncertainty log
- Exact Swedish AML Act section numbers (3 kap. 4 §, 4 kap. 3 §, 4 kap. 9 §, 5 kap. 3 §) inferred from commentary + model extraction; the substantive rules are well established but precise numbering flagged uncertain.
- Absolute 2023 SAR count (56,136) is from a search summary of the Finanspolisen annual report, not directly verified against the primary PDF.
