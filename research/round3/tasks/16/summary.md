# Task 16 summary: published evidence on LLMs for AML alert triage, evidence summaries, narratives

Evidence is thin, mostly small, synthetic or in-house, and nearly all from vendors or bank authors.

**Peer-reviewed:** Only SARSum (Feedzai, ECAI 2025). It is a benchmark of 2,000 synthetic sets of analyst SAR-preparation notes with key-fact annotations. It reports no LLM summariser results and no analyst outcomes.

**Preprints / workshop (authors from banks or fintechs):**
- Co-Investigator AI (PayPal, arXiv 2509.08380): six in-house investigators rated agentic SAR drafts 1-5; completeness 3.52 (70%), efficiency 3.06 (61%). Draft count, baseline and inter-rater agreement are not stated. The authors' own direct-prompting tests (GPT-4, Claude 3) fabricated interactions and transaction events, and review cost cancelled time savings. No numbers given for that test.
- OCBC money-mule paper (KDD'26 workshop, arXiv 2607.17586): three open-weight LLMs narrate SHAP outputs on 20 confirmed alerts, blinded 1-5 scoring; factual accuracy 4.20 / 3.65 / 2.55. Failure modes: 10x magnitude errors, fabricated SHAP values, misread ratio semantics. The 89% yield figure belongs to the classifier; the LLM effect is qualitative only.
- Torres et al. (arXiv 2604.19755): synthetic benchmarks only. LLM-only triage PR-AUC 0.52 vs GNN 0.69; with retrieval 0.71; policy-hallucination rate 0.14 for LLM-only, 0.02 for the full method.
- Adverse-media agent (Luxembourg, arXiv 2602.23373): adjacent KYC task; not read in depth.

**Supervisor / central bank:** Only the Federal Reserve Board staff paper FEDS 2025-092 (sanctions-screening name matching, GPT-4o-generated test data): false positives -92%, detection +11%, but about 10^4 times slower. No supervisor publication was found that measures LLM alert triage or narrative drafting. HKMA's Sept 2024 circular on AI in monitoring was seen only via a law-firm summary.

**Vendor / company claims:** Hawk-Alviere (98% of false positives closed, retrospective, no n), Hummingbird (ChatGPT fabricated facts; no metrics), SumUp (LLM judge, no human-agreement figure), AML Intelligence hearsay about regulators.

# Not found
- Any peer-reviewed controlled study of analysts using LLM drafts, with time or error measured.
- Any EU/Swedish supervisor (FI, EBA, AMLA, Europol, FATF) publication evaluating LLM triage or narratives. Searches tried: FI Swedish query, FATF 2025, EBA/Europol/BoE/DNB, BIS/IMF/ECB; only the FATF AI/deepfake horizon scan (not opened) surfaced.
- Primary HKMA circular text, EY discussion paper (">2h saved per case" seen only in snippet), Nordic adoption survey.

# Open questions
- Whether the Co-Investigator test set was real SAR cases and how many.
- Whether the KDD workshop is peer-reviewed in a meaningful sense.
- What the FATF horizon scan says on AI in reporting-entity monitoring.
