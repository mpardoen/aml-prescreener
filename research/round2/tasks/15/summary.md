# Task 15: measuring correctness and citations for legal/regulatory QA

**Answer (about 290 words)**

*Metrics in use.* (1) Retrieval: Precision@k/Recall@k against gold character spans (LegalBench-RAG; one source document per query, US contracts, English). (2) Answer correctness plus citation support graded together: Magesh et al. (Stanford/Yale, 2024) label each answer correct / incomplete / hallucinated, where hallucinated = incorrect OR misgrounded (cited source does not support the claim or is inapplicable); Vals VLAIR (2025) weights accuracy 50%, authoritativeness 40% (cited sources exist and remain good law), appropriateness 10%. (3) Deterministic nugget scoring: required article (regex) + required value (numeric tolerance), no LLM judge (French tax benchmark, 2026). (4) LLM-as-judge validated on a human-scored subset (German statutory benchmark: kappa 0.751 overall, but only 0.549 on the cited-legal-basis criterion versus 0.860 on outcome).

*Published error rates.* Lexis+ AI, Westlaw AI-Assisted Research, Ask Practical Law AI each hallucinate 17%-33% (US case law, 202 queries; incomplete 18%/25%/62%). Closed-book LLMs: 58%-88% on US federal case facts (Dahl et al.). VLAIR: AI products 74-78% weighted vs lawyer baseline 69% (vendor-run, US). No figure found for Swedish or EU-regulatory text.

*Date-dependent questions.* Two 2026 preprints build them from versioned statute corpora: pick articles with a substantive change between versions, embed a fact date inside one version's validity period, gold answer requires that version; also score "date-applicable version retrieved" separately (provenance). Static RAG over current text: 2.7% strict accuracy, 0% correct-version retrieval; versioned retriever: 98.3%. Exclude questions whose answer is identical across versions.

*Small set.* Examples: 100 hand-crafted questions (Legal RAG Bench), 50 log-derived (Practical RAG Evaluation, bootstrap CIs over queries), 209 (French tax). Include false-premise and refusal cases (Magesh). Report retrieval and generation errors separately (retrieval was the main driver in Legal RAG Bench).

## Not found
- Any Swedish-language or Swedish-law QA/retrieval benchmark (2 searches; only French, German, Greek, Chinese, Australian, Swiss/EU exam sets surfaced).
- Verbatim definition of ALCE citation recall/precision (page opened gave abstract only).
- Statistically derived sample-size guidance for legal eval sets (only practitioner rules of thumb, unopened).
- Published error rates for EU/regulatory-text QA tools.

## Open questions
- Magesh per-tool hallucination split (17/33 mapping) needs a figure read.
- French benchmark question count differs between arXiv (209) and ICML listing (35); unresolved.
- VLAIR lawyer baseline: 69% (Vals page) vs 71% (vendor release snippet).
- Several 2026 preprints are not peer-reviewed; German paper reported as ICAIL 2026 accepted.
