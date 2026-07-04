# Raw Sources — GenAI/LLM assurance layer for AML alert triage

Research date: 2026-07-04

## 1. Explainable AML Triage with LLMs (arXiv 2604.19755)
URL: https://arxiv.org/abs/2604.19755
- Authors: Dorothy Torres, Wei Cheng, Ke Hu. Submitted 2026-03-22, revised 2026-06-06.
- Framework: triage as evidence-constrained decision process. Three parts:
  (i) retrieval-augmented evidence bundling from policy/typology guidance, customer context, alert triggers, transaction subgraphs;
  (ii) structured LLM output contract requiring explicit citations, separating supporting vs contradicting vs missing evidence;
  (iii) counterfactual checks — minimal plausible perturbations should produce coherent changes in recommendation + rationale.
- Results: PR-AUC 0.75; Escalate F1 0.62; citation validity 0.98; evidence support 0.88; counterfactual faithfulness 0.76.
- Finding: LLM-only generation less accurate + less reliable; retrieval grounding improves auditability, reduces hallucination-like errors; counterfactual checks improve decision-linked explainability/robustness.
- Warns: unconstrained generation risky in regulated workflows (hallucinations, weak provenance, unfaithful explanations).
- Supports: key_facts core pattern, quantitative_benchmarks, red_flags_indicators, prototype_risk_flags.

## 2. Rethinking LLMOps for Fraud and AML (arXiv 2605.11232)
URL: https://arxiv.org/html/2605.11232v1
- Authors: Prathamesh Vasudeo Naik, Naresh Dintakurthi, Yue Wang. 2026-05-11.
- Thesis: fraud/AML LLM workloads are "prefix-heavy, schema-constrained, evidence-rich"; deterministic validation over raw throughput.
- Success = satisfies target schema + passes task-specific post-checks (valid JSON, non-empty risk labels, no duplicate risk-factor rows).
- Provenance: each stage logs dataset, prompt, model, adapter, decoding config, judge version, policy version -> auditable.
- Validation = hybrid: pre-deployment multi-layered LLM-as-judge (deterministic checks, reference metrics, expert-adjudicated calibration) + post-deployment shadow/canary drift monitoring + human-in-the-loop when judges disagree, adjudicated case appended to next golden-data refresh.
- Hallucination controls: deterministic compliance checks, evidence-citation validation, multi-judge panels with confidence/abstention, reference metrics (cosine, BLEU, ROUGE).
- Judge bias safeguards: position bias, verbosity bias, self-preference -> answer-order swaps, heterogeneous judge panels.
- Infra metrics: throughput 612-650 -> 3,600 req/hr (5.5-5.9x); P99 latency 31-38s -> 6.4-8.7s; GPU util 12% -> 78%; multi-adapter batching 3.90x.
- Caveat: "serving-stack and workload-shape evidence on public synthetic data, not disclosure of any proprietary FI system."
- Supports: key_facts (LLMOps, provenance, validation shift, hallucination controls), quantitative_benchmarks (infra), prototype design fields.

## 3. Continuous Monitoring of Large-Scale GenAI via Deterministic KG (arXiv 2509.03857)
URL: https://arxiv.org/html/2509.03857
- Contrast LLM-generated KG vs deterministic baseline KG over continuous input stream; avoids static contamination-prone benchmarks.
- Supports: continuous-monitoring claim in key_facts.

## 4. AI Application in Anti-Money Laundering (arXiv 2512.06240, 2025)
URL: https://arxiv.org/pdf/2512.06240
- Broader context: AI in AML for transparent financial systems. Supports context framing.

## 5. AI-Augmented SOC survey (MDPI, 2025)
URL: https://www.mdpi.com/2624-800X/5/4/95
- Survey of LLMs/agents for security automation; evidence-grounded, auditable, human-supervised automation. Context.

## 6. Hallucination to truth (Springer AI Review, 2025)
URL: https://link.springer.com/article/10.1007/s10462-025-11454-w
- GPT-4/LLaMA-2 produce inaccurate factual statements ~5-10% of general-knowledge responses; hallucinations cause misclassification in fact-checking.
- Supports: baseline factual-error benchmark, why grounding mandatory.

## 7. LLMAuditor (arXiv 2402.09346, 2024)
URL: https://arxiv.org/html/2402.09346v3
- Framework for auditing LLMs using human-in-the-loop. Supports human oversight / audit theme.

## 8. Regulatory Graphs and GenAI for Real-Time TM (arXiv 2506.01093, 2025)
URL: https://cdn.arenafi.org/papers/arxiv/2506.01093.pdf
- GenAI + regulatory graphs for real-time transaction monitoring and compliance explanation. Cross-links to explainability.

## Notes on uncertainty
- Several arXiv IDs carry 2026 numbering; metrics are from synthetic/public data, single-paper — flagged uncertain. Qualitative design pattern is corroborated across multiple independent papers, so treated as robust.
- No supervisory-decision-tier source yet speaks directly to LLM assurance in AML; emerging area.
