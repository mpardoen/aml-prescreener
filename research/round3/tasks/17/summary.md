# Task 17 summary

**Scope**: factual consistency of generated text against structured data (tables, records, JSON).

**Metric families (all from opened papers)**
- Reference-based n-gram (BLEU/ROUGE/METEOR/CIDEr): weak or negative correlation with humans when references diverge from the table (PARENT paper; only 38% of WikiBio references were entailed by their table).
- Table-aware n-gram (PARENT): entailment against table plus reference; WikiBio system-level correlation about 0.91 (PARENT-W), 0.76 on hyperparameter comparisons; instance-level pairwise accuracy only ~0.60 (Table 3).
- Information-extraction check (RotoWire RG/CS): extract (entity, value, relation) tuples from text and compare to records; extractor 92% precise on gold; 2017 neural systems 47-71% RG precision; a rule template got 99% RG precision but poor BLEU.
- NLI/QA/alignment metrics (SummaC-Conv, AlignScore, QAFactEval, NEOverlap, TRUE-style ANLI): used on E2E/DART/WikiTableText (2411.19203) but that paper reports no metric-human correlation coefficients, only ranking agreement.
- LLM judges: CoT GPT-4 system-level r=0.816 on LogicNLG vs NLI 0.526; Llama 3.3 70B judge r=0.53 on FreshTab; Sonnet-3.7 judge with ground truth 92.67% accuracy on table referencing errors; FaithJudge (few-shot with annotated examples) balanced accuracy 85.1% on RAGTruth data-to-text vs 75.1% zero-shot.
- Cell-level NLI (STAF, TabFaith abstract): r=0.94 vs humans, authors' own claim.

**Published error rates**
- RAGTruth data-to-text (Yelp JSON): 68.6% of responses had at least one hallucination; GPT-4-0613 lowest span density (0.27/response), Llama-2 1.15-1.53; 17.7% of spans tied to null values.
- Data-to-text human eval (2411.19203): inconsistent outputs 12-23% E2E, 15-32% DART, 14-37% WikiTableText (n=20 per cell, alpha 0.76).

**Detection quality**: RAGTruth data-to-text response-level F1 72-78 for prompted/SelfCheck/LMvLM, 88.1 fine-tuned; span-level F1 only 14.6-28.2 prompted. Human agreement in RAGTruth: 91.8% response, 78.8% span.

## Not found
- Judge-vs-human agreement (kappa) on instance level for tables with transaction-like records.
- Published methods specific to small hand-built sets: only practitioner blog/skill snippets (about 100 labels, CIs wide below about 60, bootstrap kappa) seen in search results, not opened; not recorded as findings.
- Any evaluation on financial or AML data.

## Open questions
- Deterministic extraction-and-compare checks have no published human-agreement figure on LLM-era outputs.
- Several tables' column order was recovered from garbled PDF text (flagged medium confidence).
