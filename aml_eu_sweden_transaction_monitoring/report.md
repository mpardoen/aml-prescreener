# AML Transaction Monitoring in the EU/Sweden — Domain Briefing

*Prepared for an LLM-assisted AML alert-triage prototype (synthetic data, portfolio project). Sources are cited inline; `[uncertain]` marks facts flagged as contested, unverified, or resting on secondary/vendor sources rather than primary law or regulator decisions. Research current as of 2026-07-04.*

---

## 1. Regulatory Framework (EU + Sweden)

### 1.1 The EU AML legal transition: AMLD4/5/6 → AMLR/AMLD6/AMLA

**In force today:** Directive (EU) 2015/849 (AMLD4) as amended by Directive (EU) 2018/843 (AMLD5), transposed into Swedish law as Penningtvättslagen (2017:630). This remains the live legal basis for Swedish banks' AML programmes right now.

**What's coming and when:**
- **Regulation (EU) 2024/1624 ("AMLR")** — the new directly-applicable single rulebook — entered into force 9 July 2024 and **applies from 10 July 2027** (2029 for the football sector). [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1624/oj/eng)
- **Directive (EU) 2024/1640 ("AMLD6")** — must be transposed by Member States largely by **10 July 2027** (phased provisions to 2029).
- **AMLA** (Regulation (EU) 2024/1620, the new EU AML Authority) became **operational 1 July 2025** in Frankfurt and is drafting ~23 Level-2/3 technical standards and guidelines, most due to the Commission by **10 July 2026** — including a guideline on "ongoing monitoring of a business relationship" under AMLR Art. 26(5). [AMLA Regulatory Instruments](https://www.amla.europa.eu/policy/regulatory-instruments_en)

**What changes for TM and SAR obligations specifically:**
- **AMLR Art. 26(1)** makes ongoing monitoring *relationship-centric*: banks must aggregate all of a customer's products/transactions into one risk-integrated view rather than monitoring per-transaction or per-product.
- **AMLR Art. 69(2)** introduces a new **intermediate scrutiny tier** — a "more thorough assessment" — sitting below the suspicious-transaction-report threshold. This gives triage systems a natural three-state output (clear / escalate for deeper review / file STR) rather than a binary one.
- **AMLR Art. 69** requires prompt reporting (before transaction execution where feasible), makes attempted transactions and CDD-failure cases explicitly reportable, and sets a **5-working-day FIU response deadline** (shortenable to <24h in urgent cases).
- **AMLR Art. 75** creates, for the first time, an EU-wide legal basis for **cross-institution information-sharing partnerships** (modelled on the Dutch TMNL), with mandatory pseudonymisation and supervisor notification — a structural basis for future collaborative/network monitoring. [AMLR Art. 75](https://amlr.eu/article-75-exchange-of-information-in-the-framework-of-partnerships-for-information-sharing/)

> **Implications for the prototype:** Design the monitoring layer as relationship-centric (aggregate a customer's full product/transaction history), not transaction-by-transaction. Model an explicit two-tier escalation state (intermediate review vs. reportable suspicion) mirroring Art. 69(2) — this maps naturally onto an LLM triage funnel with visible escalation reasoning. Tag synthetic data/rules by regime (pre- vs. post-10 July 2027) to show awareness that the framework is mid-transition, and do not assert unfinalized AMLA guideline content as settled law.

### 1.2 Swedish implementation: Penningtvättslagen, FFFS 2017:11, Finanspolisen

Sweden's regime rests on **Lag (2017:630) om åtgärder mot penningtvätt och finansiering av terrorism** ("Penningtvättslagen"), in force since 1 August 2017, transposing AMLD4/5 and mandating risk assessment, CDD, ongoing monitoring, record-keeping, and reporting "without delay." Criminalization of laundering itself sits separately in the Money Laundering Offences Act (2014:307). [Riksdagen](https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/lag-2017630-om-atgarder-mot-penningtvatt-och_sfs-2017-630/)

**Finansinspektionen (FI)** issues binding rules via **FFFS 2017:11** (in force since 1 August 2017, amended 2019 and 2021, extended to crowdfunding providers), tightening risk-assessment methodology and compliance/internal-control/whistleblowing requirements. [FFFS 2017:11 (English)](https://www.fi.se/contentassets/423320243f35401f97aa85d5562df59c/fs1711_engn.pdf)

Supervision is **split across four bodies**: FI (banks/financial firms), County Administrative Boards — Länsstyrelserna (non-financial obliged entities), the Swedish Bar Association — Advokatsamfundet (lawyers), and Spelinspektionen (gaming).

**Finanspolisen**, Sweden's Financial Intelligence Unit, sits inside the National Operations Department of the Police Authority. It receives STRs (transaction-linked) and SARs (behaviour-linked) through the UN-provided **goAML** e-service and disseminates intelligence; note neither an STR nor a SAR is a crime report, and the suspicion threshold is lower than for reporting a crime. Its 2024 Annual Report recorded 61,340 total reports (52,831 STRs, +4.3%; 8,509 SARs, +54%) from 496 reporting entities, banks contributing roughly 70% `[uncertain — entity count possibly mis-parsed from source layout]`. [Finanspolisen Annual Report 2024](https://polisen.se/siteassets/dokument/finanspolisen/arsrapporter/financial-intelligence-unit-annual-report-2024.pdf)

> **Implications for the prototype:** Treat the Swedish rulebook as versioned/configurable (2017:630 + FFFS 2017:11 today, AMLR from July 2027) rather than hard-coded — this is both legally accurate and a good design story. Reflect the STR-vs-SAR distinction explicitly in triage output labels.

### 1.3 Alert-handling, SAR documentation, and record-keeping requirements

There is no fixed statutory *template* for closing an alert as non-suspicious, but Swedish law and FI's rules together require a **reconstructable, reasoned decision record**: the CDD/monitoring rules and record-keeping obligations mean any disposition must be auditable after the fact. When suspicion is confirmed, the report goes to Finanspolisen **"utan dröjsmål" (without delay)** via goAML, describing the event, customer details, and the grounds for suspicion; attempted and refused transactions are also reportable. Entities must **refrain from executing** a suspicious transaction where feasible, and are barred from **tipping off** the customer or third parties about the report or the underlying assessment.

**Record retention: 5 years** from the transaction date or end of the business relationship, **extendable to a maximum of 10 years** by supervisory order (this becomes the harmonized EU standard under AMLR Art. 77 from 10 July 2027, which additionally prohibits redaction of retained records).

Sweden's 2023 SAR volume is cited at **~56,136 reports (+24% YoY)** `[uncertain — figure from a secondary summary of the Finanspolisen 2023 report, not the primary PDF]`. [Finanspolisen goAML portal](https://fipogoaml.polisen.se/Home)

> **Implications for the prototype:** The audit trail is the deliverable, not just a suspicious/non-suspicious label. For every alert, output a structured, provenance-linked disposition record (grounds for suspicion or for closure, facts relied on, timestamp) — mirroring a goAML STR narrative or a defensible closure memo. Model the "without delay" clock and the 5/10-year retention lifecycle as first-class metadata. Never surface report/investigation status on any customer-facing surface (tipping-off).

### 1.4 EU AI Act intersection with AML transaction monitoring

This is the most **genuinely contested** area in the whole brief. The AI Act's Annex III does **not** explicitly name AML transaction monitoring or alert triage as high-risk — the only finance-specific entry is **Annex III point 5(b)**, covering creditworthiness/credit-scoring. **Recital 58** carves out AI used for **fraud detection** from the high-risk regime.

The critical, easy-to-miss point: the **European Commission's draft high-risk-classification guidelines (published 19 May 2026)** explicitly state that the Recital 58 fraud carve-out **does not extend to AML/CFT systems**, because AML/CFT is governed by separate EU legislation and treated as distinct from "fraud." Some vendor sources (Unit21, sanctions.io) overstate the opposite — that AML monitoring is "explicitly" high-risk — which is also not accurate; the honest position is that an AML triage system can fall into Annex III(5) scope only where it drives an "access to essential services" outcome (e.g., automated account closure/de-risking) affecting a natural person, and is otherwise generally outside the explicit list.

**Deadlines:** Annex III obligations, originally due 2 August 2026, were **deferred to 2 December 2027** by the Digital Omnibus (political agreement 7 May 2026; Council green light 29 June 2026). The **EBA's November 2025 factsheet** found the AI Act complementary to existing banking rules (CRR/CCD/MCD/PSD2), with no significant contradictions, but its focus was credit scoring, not AML TM specifically — and it signals a common EU supervisory approach is still being developed for 2026–2027. [EBA factsheet](https://www.eba.europa.eu/sites/default/files/2025-11/d8b999ce-a1d9-4964-9606-971bbc2aaf89/AI%20Act%20implications%20for%20the%20EU%20banking%20sector.pdf)

> **Implications for the prototype:** Deliberately position the tool as a **human-in-the-loop triage assistant** — the LLM ranks and explains alerts and drafts narratives, but a human makes every customer-impacting decision. This keeps the design defensibly outside Annex III's explicit high-risk list while still demonstrating the audit-trail, explainability, and override controls that would satisfy high-risk obligations if classification tightens. **Do not claim exemption via the "fraud" carve-out** — that argument is specifically foreclosed by the Commission's own draft guidance for AML/CFT.

### 1.5 GDPR constraints on AML processing

**Legal basis:** AML processing rests on **Art. 6(1)(c) GDPR** (compliance with a legal obligation) — not consent — with **Art. 6(1)(e)** (public interest) supporting FIU/authority processing. Where special-category (Art. 9) or criminal-offence (Art. 10) data surfaces (a suspicion of laundering is quasi-criminal data), **AMLR Art. 55** gates it to what is "strictly necessary."

**Art. 22 — the central tension:** Art. 22(1) restricts decisions based **solely** on automated processing that produce legal or similarly significant effects. Merely rubber-stamping a model's score still counts as "solely automated" if there is no genuinely meaningful human review. **Recital 71** contemplates fraud-monitoring automation under the "authorised by law with safeguards" gateway, but requires at minimum a right to human intervention, to express a view, and to contest the decision. The practical consequence for a triage system: **automated alert scoring/flagging is generally fine; automated *disposition* with a significant customer effect (account freeze, de-risking, SAR referral) needs a real human decision-maker with override authority.**

**Retention:** AMLR Art. 77 harmonizes retention at 5 years (extendable to 10), and data-subject erasure rights under Art. 17 do **not** override this legal-obligation retention; Art. 23 GDPR and AML tipping-off rules also curtail transparency rights.

**Swedish IMY guidance:** In a **6 October 2022 supervisory decision**, IMY held that a bank may process Art. 10 criminal-offence data for AML purposes as a "special, explicit, legitimate purpose," conditioned on: limiting it to terminated customer relationships, sharing only within the corporate group, purpose-limiting it to preventing re-onboarding of flagged customers, and making the authorization revocable. In September 2024, IMY launched a **regulatory sandbox** with SEB, Nordea, Swedbank and Handelsbanken specifically on AML/fraud information-sharing "grey zones," with a public report due `spring 2025 [uncertain — status of publication not confirmed]`. **EDPB and AMLA are jointly drafting guidelines** on AMLR Art. 75 information-sharing, with public consultation expected in the first half of 2027. [IMY decision](https://imy.se/nyheter/bank-far-behandla-uppgifter-om-lagovertradelser)

> **Implications for the prototype:** Build an explicit legal-basis / data-category tagging layer and a retention clock into the schema. Position the LLM output as decision-**support** (score + narrative + recommendation), never as the sole basis for a customer-affecting disposition — that satisfies the "meaningful human involvement" standard and is the single most important design constraint in this entire brief.

### 1.6 Governance and three-lines-of-defense

AMLR (Art. 9) sets out required internal policies/procedures/controls, and **Art. 11 "Compliance functions"** creates a two-role structure: a **compliance manager** at the management-body (board) level responsible for resourcing and oversight, and a **compliance officer** who owns day-to-day AML/CFT compliance and STR filing, must be protected from retaliation/commercial pressure, and reports to the board. The classic **three-lines-of-defense** model — 1st line (business ops/KYC/initial alert handling), 2nd line (MLRO/compliance, independent oversight and external reporting), 3rd line (internal audit) — is the operating pattern this codifies. Enforcement decisions repeatedly cite governance failures alongside tooling gaps: FI's 2020 Swedbank decision found the board "not sufficiently knowledgeable" about Baltic operations with unclear roles, and its 2024 Klarna decision faulted absent risk-assessment and model-risk-management procedures — second-line control gaps, not just a missing feature. [AMLR Art. 11](https://amlr.eu/article-11-compliance-functions/)

> **Implications for the prototype:** Present triage as one node inside a governed 1st/2nd-line workflow, not a standalone oracle — tag every AI-assisted disposition with its human owner and line, and route high-risk/PEP cases to a second-line/senior approval step. Automating both alert generation and its "independent" review in one opaque step would itself reproduce the governance deficiency FI has repeatedly sanctioned.

---

## 2. Typical Transaction Monitoring and Alert Triage Workflow

### 2.1 Rule-based TM design and the Nordic vendor landscape

Mid-size European banks run a configurable **scenario library**: amount/threshold rules, velocity rules (multiple sub-threshold transactions in a short window), **structuring/smurfing** (transactions deliberately kept just under a reporting threshold), **rapid pass-through/layering** (deposit followed by near-immediate withdrawal, sometimes flagged where the onward amount is ~10% below the inbound deposit), **dormancy reactivation** (a long-inactive account suddenly active), geographic risk (high-risk/offshore corridors), and counterparty risk (PEP/sanctions hits).

**Calibration** uses statistical sampling over 18+ months of historical data, plus **above-the-line/below-the-line (ATL/BTL) testing**: ATL reviews *alerted* transactions to check the true/false-positive split (raise thresholds if too few true positives); BTL samples transactions *just below* the current threshold to confirm the volume of missed suspicious activity is within risk tolerance. Deloitte reports data-driven calibration typically cuts alert volumes by **~30%** `[uncertain — vendor/professional-services estimate]`.

**Nordic vendor landscape:** **Trapets** (Swedish RegTech, founded 2000, 200+ clients) is the strongest local specialist, with a modular InstantWatch platform (AML/KYC/Market) and a Nordic PEP-screening product spanning Sweden, Norway, Finland, Denmark and Iceland; FOREX Bank is a named client. Global platforms **NICE Actimize** (entity-centric ML, favoured by large high-volume banks), **SAS** (Viya-based analytics), and **Napier AI** (UK, AI/ML-first, sandbox tuning) round out the market, alongside ComplyAdvantage, Hawk.ai, SymphonyAI, and Lucinity (Iceland-founded).

**Modern graph/network analytics** — entity resolution (linking records via shared address/email/phone/device), community detection, centrality analysis, and subgraph matching — increasingly supplement row-based rules to expose mule networks and layering rings invisible to single-transaction logic.

> **Implications for the prototype:** Implement a small, transparent scenario library as the alert generator (so triage inputs are realistic and explainable), position the LLM as the investigation/triage layer *on top of* deterministic rules (mirroring how banks actually layer ML onto a rule engine, not replace it), and add a lightweight graph/entity-resolution feature to demonstrate mule/layering context enrichment.

### 2.2 False-positive rates, alert volumes, and analyst time

Industry sources consistently cite **90–95% false-positive rates** for rule-based TM (PwC estimate, circulating since ~2017–2018, reproduced across LexisNexis, Facctum and other industry aggregators `[uncertain — vendor/consultancy tier, not peer-reviewed]`), large institutions processing **10,000+ alerts/day**, **20–60 minutes** of analyst time per alert, and only **1–5% of alerts converting to a filed SAR**. LexisNexis's *True Cost of Financial Crime Compliance* study put EMEA financial-crime compliance costs at roughly **$85bn (2023)**.

The flip side is **de-risking**: FATF's **June 2025 Guidance on Financial Inclusion and AML/CFT Measures** explicitly frames poor, disproportionate triage as a driver of wholesale exclusion of higher-risk-but-legitimate customer segments, and pushes a **proportionality** standard and simplified due diligence rather than blanket avoidance. [FATF Guidance, June 2025](https://www.fatf-gafi.org/en/publications/Financialinclusionandnpoissues/guidance-financial-inclusion-aml-tf-measures.html)

> **Implications for the prototype:** This is the prototype's core value proposition — a triage layer that scores/explains the ~90%+ non-suspicious majority targets the single largest cost pool in AML compliance. Design choices: report precision/recall (not just "fewer alerts"), generate synthetic data with a realistic ~90–95%/1–5% class imbalance, and track per-customer-segment alert/closure rates to visibly guard against de-risking rather than silently reproducing it.

### 2.3 Analyst workflow: intake through SAR/STR filing

The workflow runs: **alert intake/generation → triage (L1) → case investigation (L2, where warranted) → senior review/decision → SAR/STR filing → feedback.** L1 analysts triage the high-volume, mostly-false-positive flow and document a false-positive close, escalation, or expedited-review recommendation; L2/senior investigators handle deeper work (source-of-funds, adverse media, counterparty verification). Critically, **only the MLRO/nominated compliance officer** (or, from 10 July 2027, the AMLR Art. 69 "compliance officer") has legal authority to file the **external** SAR/STR — front-line staff raise an internal report, not the external filing. Regulators' most common documentation finding is that "case-handling documentation does not allow us to verify the quality of your decisions" — thin documentation draws findings even when the underlying disposition was correct.

> **Implications for the prototype:** Model the L1 → L2 → senior/MLRO handoff as explicit states so the human-in-the-loop boundary is visible, and make case-file completeness (KYC snapshot, external checks *including negative results*, rationale, approval chain) complete-by-construction rather than an afterthought — this is what actually distinguishes a defensible disposition from a sanctionable one.

### 2.4 SAR/narrative quality standards

The canonical rubric (FinCEN, 2003; FFIEC Appendix L) requires a narrative to cover the **five essential elements — who, what, when, where, why — plus how** (method of operation), with the **"why is this suspicious"** rationale treated as the single most important, and most often missing, element. FATF Recommendation 20 requires an STR to "set out clearly the basis for suspicion." Common deficiencies: no explanation of why the activity is unusual for *this* customer, missing identifiers, non-chronological narrative, boilerplate language, and opening with institutional history instead of the suspicious activity itself.

The **Wolfsberg Group's 2024/2025 Statement on Effective Monitoring** (Parts I and II) reframes the goal as "Monitoring for Suspicious Activity" (MSA) — combining customer behaviour + attributes + transactions rather than transactions alone — and explicitly argues that **quality-of-lead should replace alert/SAR volume** as the success metric, calling for "investigator-ready summaries" and model explainability as a first-class requirement. [Wolfsberg Part I](https://wolfsberg-group.org/resources/202/168) · [Wolfsberg Part II](https://wolfsberg-group.org/news/the-wolfsberg-group-publishes-its-second-statement-on-effective-monitoring-for-suspicious-activity)

> **Implications for the prototype:** This is the rubric for two headline features: (1) an LLM narrative **drafter** that hits all five-plus-one elements and articulates the customer-specific "why," and (2) an LLM narrative **critic** that scores existing narratives against this rubric and flags deficiencies. Enforce grounding/provenance rigorously — a fabricated fact in a generated SAR narrative is a serious, not cosmetic, defect.

### 2.5 AI/ML supervisory reception and model risk management

**FATF (2021)** is broadly encouraging: ML's "greatest advantage" is reducing false positives and surfacing complex cases, but "financial institutions should remain responsible for the technical details" — no outsourcing of accountability. The **EBA's July 2025 biennial Opinion** is more cautious: it names "**unthinking use of RegTech**" as itself a source of ML/TF risk — 55% of competent authorities see RegTech outsourcing as a significant risk, and **32% flag concentration risk** (many institutions relying on the same few vendor models). It also documents generative-AI/deepfake abuse of remote onboarding. EY's 2025 Nordic survey found **~30% of Nordic banks** have already implemented AI in transaction monitoring, with 75% planning further investment.

**Model risk management (MRM)** — ATL/BTL threshold testing, independent validation (conceptual soundness, ongoing monitoring, outcomes analysis, per the US SR 11-7/SR 21-8 framework), and documented tuning governance — moved from "best practice" to **explicit supervisory expectation** when FI fined **Klarna SEK 500 million (11 December 2024)**, citing among other things the **absence of documented model-risk-management procedures**. [FI Klarna decision](https://www.fi.se/en/published/sanctions/financial-firms/2024/klarna-receives-a-remark-and-an-administrative-fine/)

> **Implications for the prototype:** Treat the LLM itself as a model subject to the same validation expectations it's built to enforce on others — version prompts/models, log tuning changes, and expose a validation/effectiveness view. This directly rebuts the EBA's "unthinking RegTech" critique and shows the design has internalized the Klarna lesson rather than merely referencing it.

### 2.6 GenAI/LLM assurance layer for AML alert triage

An emerging (2025–2026, largely academic/preprint-tier) literature converges on a consistent pattern for making LLM-assisted AML triage safe: **evidence-constrained generation** (retrieval-bundled policy/typology/customer/transaction evidence), a **structured output contract** forcing citations and separating supporting/contradicting/missing evidence, **counterfactual checks** (does the recommendation change coherently when key facts are perturbed?), full **provenance logging** (model/prompt/policy version), and a shift from one-time pre-deployment sign-off to **continuous** shadow/canary monitoring with human-in-the-loop routing on judge disagreement. One representative preprint (arXiv:2604.19755) reports PR-AUC 0.75 and citation-validity 0.98 for a retrieval-grounded design vs. materially worse reliability for free-form generation — but these are synthetic-data preprint results, not industry benchmarks. `[uncertain — quantitative metrics]`

> **Implications for the prototype:** This is close to the prototype's own operating manual. Implement triage as retrieval-grounded generation with a validated output schema (whitelisted risk labels, per-claim evidence tags), log full generation provenance, and build a human-in-the-loop review/drift-monitoring loop — this differentiates the project from a naive "LLM writes the SAR" demo and directly answers the hallucination and explainability risks raised throughout this brief.

---

## 3. Enforcement Cases

### 3.1 Finansinspektionen v. Swedbank (SEK 4bn, 19 March 2020)

FI's largest-ever AML fine: a **warning plus SEK 4 billion** (~EUR 360m) for AML deficiencies in Baltic subsidiaries (Estonia, Latvia, Lithuania) over 2015–Q1 2019, plus a separate correction order for Swedish-operations transaction monitoring (examined April–November 2018).

**Core findings directly relevant to TM/alert triage:**
- **Monitoring calibration failure:** "monitoring of high-risk customers did not differ from monitoring of other customers" — the system captured "only a small part" of high-risk-customer transactions because thresholds/scenarios weren't tuned to elevated risk.
- **Non-validated risk model:** the customer risk-classification model had not been validated and had rated several high-risk customers as merely "moderate" risk; FI stated "a corporation as large as Swedbank cannot rely on manual updates of customer risk classifications."
- **Resourcing:** "insufficient resources and a lack of competence" in the Baltic subsidiaries' AML function.
- **Investigation quality:** the high-risk non-resident review committee approved customers without complete beneficial-owner documentation, source-of-funds proof, or business-purpose rationale, and did not resolve red flags.
- **Known, uncorrected deficiency:** FI found it "deeply concerning" that the bank had withheld information from FI that would have revealed the true scope of the problems, despite internal/external warnings.

**What FI said the bank should have done:** govern and control the Baltic subsidiaries properly; act decisively on warnings rather than reactively; **calibrate monitoring to customer risk** so high-risk customers get differentiated scrutiny based on their own data and history; validate the risk-classification model rather than relying on manual updates at that scale; and resource the AML function adequately. [FI decision](https://www.fi.se/en/published/sanctions/financial-firms/2020/swedbank-receives-a-warning-and-an-administrative-fine-of-sek-four-billion/)

### 3.2 Finansinspektionen v. SEB (SEK 1bn, 25 June 2020)

A **remark plus SEK 1 billion** fine (~EUR 95m), same investigation window (2015–Q1 2019), same underlying failure pattern: SEB had not sufficiently identified the elevated ML risk from non-resident customers (and residents with non-resident owners) in its Baltic subsidiaries, and its **"internal control functions and transaction monitoring have not had sufficient resources."** FI also issued a separate correction order requiring TM improvements in SEB's **Swedish** operations. Detailed operational metrics (alert backlog counts, analyst headcount) are **not disclosed** in FI's public materials `[uncertain — not verifiable beyond directional "insufficient resources" language]`. [FI decision](https://www.fi.se/en/published/sanctions/financial-firms/2020/seb-receives-remark-and-administrative-fine-of-sek-1-billion/)

### 3.3 Comparative cases: Danske Bank Estonia and the 2023–2026 Swedish enforcement wave

**Danske Bank Estonia** remains the sector's largest scandal: roughly **EUR 200bn (~USD 160bn)** in non-resident flows passed through its Estonian branch (2007–2016), including internal audit and whistleblower warnings that went unactioned. Danske **pleaded guilty to US bank fraud on 13 December 2022**, forfeiting **~USD 2.059 billion**, alongside an SEC settlement and a Danish penalty (coordinated total >$2bn). [DOJ press release](https://www.justice.gov/archives/opa/pr/danske-bank-pleads-guilty-fraud-us-banks-multi-billion-dollar-scheme-access-us-financial)

**Recent Swedish FI enforcement** shows supervisory focus has shifted from catastrophic cross-border flows toward **concrete, machine-relevant control-design gaps**:
- **Klarna Bank — SEK 500m (11 December 2024):** general risk assessment contained no product-level ML/TF assessment; CDD-procedure gaps on the invoice/BNPL product; **no model-risk-management procedures** (FI's own language covers risk-assessment/CDD gaps; the "no MRM procedures" framing is corroborated but partly interpretive commentary `[uncertain]`).
- **Ikano Bank — SEK 140m** (incomplete corporate-product risk assessment, weak EDD) and **Norion Bank — SEK 90m, 28 May 2026** (PEP/beneficial-owner screening and source-of-funds gaps).
- **JAK Medlemsbank — SEK 1.6m** (identity-verification and CDD-record gaps).
- A renewed **Swedbank CDD review** (scope 1 December 2023 – 30 November 2025) is ongoing, following the DOJ closing its parallel Swedbank probe in January 2026 `[uncertain — secondary-source scope]`.
- **Note:** Avida Finans's SEK 20m FI decision (~November 2025) is a **Consumer Credit Act** creditworthiness matter, **not an AML case** — flagged explicitly to avoid mischaracterizing it.

> **Implications for the prototype:** These decisions function as a regulator-derived checklist. Build features that surface *why* an alert fired against a named deficiency category (unassessed product, missing EDD field, PEP/UBO gap, non-resident corridor concentration) — mirroring the exact failure modes FI has penalised — and score CDD/EDD completeness per customer. Framing the prototype narrative around "these are the specific control gaps that produced SEK 500m/140m/90m/4bn/1bn fines" is a defensible, well-evidenced portfolio story, provided synthetic entities are used throughout and no claim is made about the actual named institutions' current state.

---

## 4. Money Laundering Typologies (for Synthetic Data Design)

### 4.1 Cash-intensive businesses (CIBs)

**Important correction:** there is **no single dedicated FATF report titled "Money Laundering Through Cash-Intensive Businesses."** The typology is synthesized across FATF's *Professional Money Laundering* (July 2018), the FFIEC BSA/AML Examination Manual's CIB section, the European Commission's Supra-National Risk Assessment, and national risk assessments including Sweden's.

**Core scheme:** "commingling" — mixing illicit cash with genuine takings and overstating revenue so deposits look normal for the business type (restaurants, bars, car washes, salons/barbershops, kiosks, laundromats, taxis, currency exchanges, independently-owned ATMs).

**Key red flags (machine-detectable):** cash deposits exceeding sector/peer benchmarks; currency deposits rising with **no** corresponding rise in card/electronic deposits (falling card ratio); deposits exceeding physical capacity (seats × hours × average ticket, etc.); repeated deposits just under reporting thresholds; round-amount deposits; non-cyclical cash flow ignoring normal seasonality; recent beneficial-ownership change on an existing CIB.

**False-positive archetype (the crucial design point):** the discriminator is **internal consistency, not cash volume** — a busy, genuinely cash-heavy restaurant or car wash is *legitimately* high-cash. A model that just flags "high cash" will drown in false positives on exactly the businesses it should clear quickly.

**Sweden-specific:** the National Risk Assessment names kiosks, beauty parlours, tobacconists, travel agencies, and currency-exchange/hawala-adjacent trades as CIB-relevant sectors. [Swedish NRA](https://polisen.se/siteassets/dokument/om-polisen/penningtvatt/national-risk-assessment-of-money-laundering-and-terrorist-financing-in-sweden_.pdf)

> **Implications for the prototype:** Build a peer-benchmark feature (cash z-score by business-type + geography) and a capacity-plausibility feature, feed both alongside raw transactions, and generate deliberately hard-to-distinguish "genuine high-cash CIB" synthetic cases so measured precision/recall is meaningful rather than trivial. Watch for demographic proxy risk: CIB sectors correlate with migrant-run small businesses, so an unmonitored model risks reproducing exactly the exclusionary harm FATF's 2025 financial-inclusion guidance warns against.

### 4.2 Structuring, layering, money mules, and dormant reactivation

- **Structuring/smurfing:** multiple deposits/transfers kept just under a reporting threshold (EU CDD trigger EUR 15,000; the future AMLR cash cap is EUR 10,000 from 10 July 2027; the oft-cited US CTR analogue is $10,000). Detectable via near-identical amounts clustered just under the threshold across linked accounts within a short window.
- **Layering:** funds passed through multiple newly-formed companies across several tiers before transfer abroad, with short "dwell time" (in and out within hours/days) and a high pass-through ratio.
- **Money mules:** inbound aggregation followed by rapid fan-out ("funnel accounts"), mules typically retaining a **~3–5% commission**, skewed toward account holders aged 18–24 or 65+ `[uncertain — illustrative/secondary typology figures, not EU-official]`.
- **Dormant-account reactivation:** a long-inactive account suddenly transacting at a volume/frequency inconsistent with its history.

**Finanspolisen-specific outputs** (Sweden): the **August 2024 Professional Money Launderers (PML) report** documents laundering "as a service" via enabler professions (bankers, real-estate agents fabricating contracts, lawyers' client-funds accounts, hawala); the **23 September 2024 crypto-exchange-providers report** documents cash-to-crypto conversion and Swish/instant-payment-based laundering with two cited convictions (~SEK 30.3M and ~SEK 74M). The **FIU Sweden Annual Report 2025** recorded **76,098 total reports (+24%)**, **66,341 STRs (+26%)**, **9,757 SARs (+15%)**, **11,632 rejected transactions (~+300%)**, and **SEK 200M frozen across 133 restraint orders**. [Finanspolisen crypto-PML report](https://polisen.se/siteassets/dokument/finanspolisen/rapporter/crypto-exchange-providers-open.pdf) · [FIU Annual Report 2025](https://polisen.se/siteassets/dokument/finanspolisen/arsrapporter/financial-intelligence-unit-annual-report-2025.pdf)

> **Implications for the prototype:** These four typologies are the natural backbone of a synthetic-scenario library — each becomes a labelled scenario with discrete, auditable features (near-threshold clustering, pass-through ratio, dormancy delta, funnel fan-in/out, mule commission %) that a triage LLM can recognize and *explain*, rather than an opaque score. Using Sweden-specific detail (Swish, hawala/crypto PML profiles, multi-tier company layering) grounds the project concretely in the EU/Sweden context rather than reading as generic. Treat age-band and demographic mule proxies as context for human review only — never as automated adverse-decision inputs.

---

## 5. Top 10 Primary Documents to Read in Full

Ranked by relevance to designing an EU/Sweden AML alert-triage prototype:

1. **Regulation (EU) 2024/1624 (AMLR)** — the future single rulebook governing monitoring, reporting, and data processing from 10 July 2027. Read Arts. 9, 11, 26, 55, 69, 75–78 specifically. [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1624/oj/eng)
2. **Lag (2017:630) om åtgärder mot penningtvätt och finansiering av terrorism** — the current binding Swedish AML statute. [Riksdagen](https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/lag-2017630-om-atgarder-mot-penningtvatt-och_sfs-2017-630/)
3. **FFFS 2017:11** — Finansinspektionen's binding AML regulations and guidance. [FI (English)](https://www.fi.se/contentassets/423320243f35401f97aa85d5562df59c/fs1711_engn.pdf)
4. **FI enforcement decision: Swedbank (19 March 2020, SEK 4bn)** — the single richest primary source on what "inadequate transaction monitoring" means in supervisory practice. [FI decision](https://www.fi.se/en/published/sanctions/financial-firms/2020/swedbank-receives-a-warning-and-an-administrative-fine-of-sek-four-billion/)
5. **FI enforcement decision: SEB (25 June 2020, SEK 1bn)**. [FI decision](https://www.fi.se/en/published/sanctions/financial-firms/2020/seb-receives-remark-and-administrative-fine-of-sek-1-billion/)
6. **FI enforcement decision: Klarna (11 December 2024, SEK 500m)** — the most current Swedish case and the one explicitly linking model-risk management to AML supervision. [FI decision](https://www.fi.se/en/published/sanctions/financial-firms/2024/klarna-receives-a-remark-and-an-administrative-fine/)
7. **GDPR (Regulation (EU) 2016/679), Art. 22 and Recital 71** — the binding constraint on how much of the triage-to-disposition pipeline can be automated. [gdpr-info.eu Art. 22](https://gdpr-info.eu/art-22-gdpr/)
8. **EU AI Act (Regulation (EU) 2024/1689), Annex III(5)(b) and Recital 58**, read alongside the **EBA's November 2025 factsheet** — the two documents needed to understand (and not overstate) the AI Act's reach into AML systems. [Annex III](https://artificialintelligenceact.eu/annex/3/) · [EBA factsheet](https://www.eba.europa.eu/sites/default/files/2025-11/d8b999ce-a1d9-4964-9606-971bbc2aaf89/AI%20Act%20implications%20for%20the%20EU%20banking%20sector.pdf)
9. **U.S. DOJ press release, Danske Bank guilty plea (13 December 2022)** — the primary account of the sector's largest enforcement action and its scale. [DOJ](https://www.justice.gov/archives/opa/pr/danske-bank-pleads-guilty-fraud-us-banks-multi-billion-dollar-scheme-access-us-financial)
10. **Wolfsberg Group, Statement on Effective Monitoring for Suspicious Activity, Parts I & II (2024/2025)** — the industry's own articulation of what "good" monitoring and narrative quality look like, and the clearest bridge between compliance obligations and a triage-system's design goals. [Part I](https://wolfsberg-group.org/resources/202/168) · [Part II](https://wolfsberg-group.org/news/the-wolfsberg-group-publishes-its-second-statement-on-effective-monitoring-for-suspicious-activity)

*Honorable mentions just outside the top 10: the FATF 40 Recommendations (2012, as amended, esp. Rec. 20/34) as the global standard-setter baseline; the Finanspolisen FIU Sweden Annual Report 2025 and Professional Money Launderers report for typology grounding; FinCEN's SAR Narrative Guidance (2003) as the still-canonical (if US-specific) narrative-quality rubric.*

---

## Notes on source reliability

Facts drawn from primary law (EUR-Lex, Riksdagen), regulator decisions (Finansinspektionen, IMY, EDPB, EBA), and official FIU/prosecutor documents (Finanspolisen, DOJ, SEC) are the strongest tier throughout this brief. Quantitative benchmarks (false-positive rates, alert volumes, per-alert handling time, mule commission percentages) are consistently weaker — mostly vendor/consultancy estimates (PwC, LexisNexis, Facctum) rather than peer-reviewed or regulator-published figures — and are flagged as such wherever they appear. The GenAI/LLM-assurance literature is academic-preprint tier (2025–2026 arXiv papers) and its qualitative design pattern is well-corroborated across independent sources, but its specific numeric results should be treated as illustrative, not benchmarked.
