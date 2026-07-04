# Raw Sources: SAR / Narrative Quality Standards

Research date: 2026-07-03
Category: Industry Practice
Scope: What constitutes high-quality vs. deficient investigator narrative / SAR, drawing on FinCEN, EBA, FATF guidance and the Wolfsberg Group's Statements on Effective Monitoring for Suspicious Activity (2024 Part I; 2025 Part II).

---

## Source 1 — Wolfsberg Group, Statement on Effective Monitoring for Suspicious Activity, Part I: "Moving Beyond Automated Transaction Monitoring" (July 2024)

URLs:
- https://wolfsberg-group.org/resources/202/168 (landing/resource)
- https://www.moneylaunderingnews.com/wp-content/uploads/sites/12/2024/07/Wolfsberg-Group-MSA-Statement-for-publication.pdf (full PDF — 403 to WebFetch, but landing page content retrieved)
- https://wolfsberg-group.org/news/the-wolfsberg-group-publishes-its-second-statement-on-effective-monitoring-for-suspicious-activity (context)

Quoted / paraphrased excerpts:
- Defines **Monitoring for Suspicious Activity (MSA)**: "customer behaviour and customer attributes, when combined with the consideration of transactions, can provide a broader insight into potentially suspicious activity." Transaction Monitoring (TM) is positioned as **a subset** of the wider MSA approach; MSA may also include ongoing Customer Due Diligence (CDD).
- "FIs monitor for suspicious activity by collecting and analysing information from customers and their transactions to identify what may be suspicious."
- Quality-over-volume pivot: "the value being derived from the (constantly increasing) volume of SARs/STRs is not contributing proportionately to effective outcomes in the fight against financial crime."
- Criticizes practice of ensuring "no historical SAR/STR is 'left behind,'" which "results in ineffective and over-alerting monitoring programmes." Institutions should prioritize "high-value, quality outputs" and understand "the value (or otherwise) of the SARs/STRs which they have reported" via direct feedback from authorities.
- Success = producing "highly useful information to relevant government agencies in defined priority areas," not alert quantity.
- Risk-based monitoring "focused on material typologies and observed risks"; focus "detection on crystallised risk" rather than theoretical patterns.
- Technology: ML "booster models to augment a rules-based system" or as "primary detection tool"; open-source applications; entity resolution ("Linking internal customer, account, transaction and external data to provide a network-based contextual view"); graph/network analytics; "visual data discovery tools to highlight connections, patterns of money transfers"; dynamic segmentation to reduce false positives.

Supports JSON claims: summary, key_facts (MSA framing, behaviour+attributes+transactions, quality-over-volume), red_flags_indicators (crystallised risk, material typologies), quantitative_benchmarks (SAR volume growth critique — qualitative), implications_for_prototype, cross_references.

---

## Source 2 — Wolfsberg Group, Statement on Effective Monitoring for Suspicious Activity, Part II: "Transitioning to Innovation" (27 August 2025)

URLs:
- https://wolfsberg-group.org/news/the-wolfsberg-group-publishes-its-second-statement-on-effective-monitoring-for-suspicious-activity
- https://financialcrime.lu/assets/pdfs/articles/2025/08/20250827%20EN%20Statement%20on%20Effective%20Monitoring%20for%20Suspicious%20Activity%20%C2%A6%20Part%20II%20-%20Transitioning%20to%20Innovation.pdf (full PDF)
- https://hawk.ai/news-press/5-takeaways-wolfsberg-statement-monitoring-suspicious-activity-part-ii
- https://www.plenitudeconsulting.com/news-insights/wolfsberg-group-releases-part-ii-on-suspicious-activity-monitoring

Quoted / paraphrased excerpts:
- Three core pillars for responsible innovation: (1) **transition and validation**; (2) **balancing model risk with financial crime risk**; (3) **explainability** to demonstrate transparency in coverage and effectiveness.
- Redefine success criteria "focusing on quality outcomes" and integrating "data analytics and **investigator-ready summaries**." (Directly relevant to LLM-assisted narrative generation.)
- Shift "from legacy, rules-based transaction monitoring to monitoring strategies that prioritise measurable outcomes, quality of leads to law enforcement, and the use of advanced analytics."
- Model risk: treating financial-crime models the same as financial-risk models is "inappropriate and can lead to poorer outcomes because institutions can't keep pace with the latest financial crime priorities, trends and typologies." Tailor model risk governance to the unique nature of financial-crime models.
- Explainability: "Models must be interpretable to regulators and internal stakeholders"; transparency in decision-making essential for trust and compliance.
- "Many older systems produce high volumes of low-value alerts"; new approaches should identify "higher-quality suspicious activity even if they do not replicate every output of legacy systems."

Supports JSON claims: key_facts (Part II pillars, investigator-ready summaries, explainability), implications_for_prototype (LLM summaries, explainability), prototype_risk_flags (model risk, explainability), regulatory_status_and_dates.

---

## Source 3 — FinCEN, SAR Narrative Guidance ("Guidance on Preparing a Complete & Sufficient Suspicious Activity Report Narrative", Nov 2003) and SAR Narrative Guidance Package

URLs:
- https://www.fincen.gov/system/files/shared/sarnarrcompletguidfinal_112003.pdf (primary PDF; WebFetch timed out but content is widely quoted)
- https://www.fincen.gov/resources/statutes-regulations/guidance/sar-narrative-guidance-package
- https://www.fincen.gov/resources/statutes-regulations/guidance/suggestions-addressing-common-errors-noted-suspicious

Quoted / paraphrased excerpts (from FinCEN guidance, widely reproduced):
- A SAR narrative should identify the **five essential elements of information — who? what? when? where? and why?** — for the suspicious activity being reported, plus **the method of operation (how?)**.
- "The care with which the narrative is written may make the difference in whether or not the described conduct and its possible criminal nature are clearly understood by law enforcement."
- Narrative is "the only free text area for summarizing suspicious activity" — critical.
- Describe "as fully as possible why the activity or transaction is unusual for the customer," considering products/services and typical activities of similar customers. **Explaining why the transaction is suspicious is critical.**
- Common problem: SARs with incomplete, incorrect, or disorganized narratives make further analysis "difficult, if not impossible." SARs must be complete, sufficient, and timely.

Supports JSON claims: summary, key_facts (5+1 essential elements), red_flags_indicators, implications_for_prototype, prototype_risk_flags.

---

## Source 4 — FFIEC BSA/AML Examination Manual, Appendix L: SAR Quality Guidance

URLs:
- https://bsaaml.ffiec.gov/manual/Appendices/13 (403 to WebFetch; content cross-referenced via Abrigo and general search)

Key points (from FFIEC Appendix L, cross-referenced):
- SARs "form the cornerstone of the BSA reporting system."
- A quality SAR narrative should be complete, sufficient, and timely; contain the five essential elements (who/what/when/where/why) plus how.
- Deficiencies commonly cited: lack of specificity in the description; failure to explain WHY the activity is suspicious; disorganized/chronologically confusing narratives; missing identifying data.
- Guidance on structure: put suspicious activity up front; do not open with institutional history or alert numbers; summarize in narrative, provide detail in supporting documentation retained (not attached).

Supports JSON claims: key_facts (deficiency taxonomy, complete/sufficient/timely), red_flags_indicators (process signals).

---

## Source 5 — FATF Recommendation 20 (Reporting of suspicious transactions) & 40 Recommendations (2012, updated)

URLs:
- https://www.fatf-gafi.org/content/dam/fatf-gafi/recommendations/FATF%20Recommendations%202012.pdf.coredownload.inline.pdf
- Rec 20 + Rec 34 (guidelines & feedback)

Key points:
- **Recommendation 20**: if a financial institution suspects or has reasonable grounds to suspect that funds are the proceeds of criminal activity or are related to terrorist financing, it should be required to report **promptly** to the financial intelligence unit (FIU).
- The value of an STR depends on the quality of information it contains; an STR must **set out in a clear manner the basis for the knowledge or suspicion** of money laundering.
- **Recommendation 34** (Guidance and feedback): competent authorities, supervisors and SRBs should establish guidelines and provide feedback to assist in detecting and reporting suspicious transactions — the feedback loop underpinning quality.

Supports JSON claims: key_facts (FATF standard, "clear basis for suspicion," promptness, feedback), summary, regulatory_status_and_dates.

---

## Source 6 — EBA Guidelines on ML/TF risk factors & EBA supervisory findings on TM/STR quality

URLs:
- https://www.eba.europa.eu/publications-and-media/press-releases/eba-publishes-final-revised-guidelines-money-laundering-and
- https://www.eba.europa.eu/legacy/regulation-and-policy/regulatory-activities/anti-money-laundering-and-countering-financing-1

Key points:
- EBA Guidelines on ML/TF risk factors (revised, applied from ~2024) set factors firms should consider when assessing ML/TF risk of a business relationship or occasional transaction — feeds the customer-attributes/behaviour context an STR narrative must reflect.
- EBA assessment finding: institutions' AML/CFT systems and controls "are not always effective, with significant challenges in institutions' approaches to **transaction monitoring and reporting of suspicious transactions** in particular." — supervisory evidence of the quality gap.

Supports JSON claims: key_facts (EU/EBA supervisory perspective, quality gap), source_authority_tier, cross_references (EBA/EU framework).

---

## Supporting industry commentary (secondary, corroborating best-practice detail)

- Abrigo — "SAR narrative writing best practices" — who/what/when/where/why/how framework; three info types (identifying details, background/context, transaction details); structure guidance; https://www.abrigo.com/blog/sar-narrative-writing-best-practices-for-a-strong-aml-cft-program/
- AMLwatcher — "How to Write a SAR Narrative That Satisfies FinCEN Examiners in 2026" — https://amlwatcher.com/blog/how-to-write-sar-narrative/
- Hawk.ai / Plenitude / Silent Eight / Comsure — Wolfsberg Part II takeaways.

---

## Notes on uncertainty
- FinCEN/FFIEC are US frameworks; used as the canonical articulation of narrative quality (the five essential elements). EU/Sweden has no equally prescriptive public "narrative template," so FinCEN's schema is applied as a transferable best-practice standard, not EU law — flagged in JSON.
- Exact quantitative SAR-volume figures inside Wolfsberg statements are qualitative ("constantly increasing volume"); no single hard percentage is asserted — quantitative_benchmarks marked accordingly.
- Full-text PDFs of FinCEN 2003 guidance and FFIEC Appendix L returned 403/timeout to automated fetch; their content is quoted from the retrieved landing/summary pages and well-established reproductions — core five-element claim is stable and non-controversial.
