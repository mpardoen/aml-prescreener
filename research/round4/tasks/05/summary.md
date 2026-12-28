# Task 05: verifying a citation after generation

Written by the orchestrator from the agent's final report; the agent's own file write was refused.
Status: budget_exhausted (25 of 25 calls). 20 findings in `findings.jsonl`.

## Main result

No source opened measures how often a post-hoc check catches a citation that is real but wrong for
the date asked about. Existence and support checks against the current text would pass such
answers. Two 2026 preprints show the failure on generation, neither replicated:

- French tax law (Talia/Databricks workshop paper): static RAG over the current text retrieved the
  date-applicable article version 0% of the time.
- German statutes (ICAIL 2026): vanilla Claude Sonnet 3.7 scored 24.35% outcome correctness,
  against 86.96% with version-filtered RAG.

## By method

**Quote matching and rule-based checks**
- Normalise quote and source text, test for a substring; check that the cited article, page or
  marker exists in the index. Runs locally.
- Measured rate: none found. Only description is a vendor blog (Vaquill, low confidence).
- Misses: "may" rendered as "must", 12 million written as 1.2 million (same blog). By construction
  also a real but wrong provision, and a wrong date.

**Provider span features (Anthropic Citations)**
- Returns character, page or block ranges plus `cited_text`.
- Docs: "citations are guaranteed to contain valid pointers to the provided documents". Pointer
  validity, not support.
- No independent measurement found. Cannot be combined with structured outputs (HTTP 400).
  Documents go to the API, so not local.

**Entailment and judge models**
- ALCE (English QA, T5-11B NLI model): agreement with human labels 85.1% for citation recall,
  77.6% for citation precision. Irrelevant-citation detection recall 75.6%, precision 66.1%; high
  false positives on partial support.
- AttributionBench: fine-tuned GPT-3.5 about 80% macro-F1; over 66% of errors are missed
  fine-grained details (numbers, dates, names). Agent's inference: article numbers are the same
  kind of detail.
- MiniCheck-FT5 (770M, Apache-2.0, repo last pushed 2025-08-27): about GPT-4 accuracy on
  LLM-AggreFact at roughly 1/400 of the cost. English-only, no legal data, binary label, no span.
  The 74.7 vs 75.3 averages are the agent's reading of interleaved table columns; verify in the PDF.
- Granite hallucination LoRA (local via vLLM): F1 68.6 on RAGTruth, measured by IBM, not replicated.
- Swedish: scandi-nli-large (Apache-2.0) 84.38% on machine-translated MultiNLI; model card says no
  gold Swedish NLI set is known. No Swedish or EU-legal evaluation exists.

**Whole systems**
- Commercial legal RAG with linked citations (human-graded, US law): 17-33% hallucinated,
  including "misgrounded" citations.
- Generative search engines (open web): 74.5% of citations support their sentence.
- German study: the LLM judge agreed least with the human expert on legal-basis correctness
  (kappa 0.549 against 0.860 for outcome).

## Not found

- A measured detection rate for substring quote matching on legal text.
- An independent evaluation of Anthropic Citations ("15% higher recall" and a customer anecdote
  appeared only in search summaries; low confidence).
- Any entailment or fact-check model evaluated on Swedish or EU legal text.
- Any measured checker for "in force on date X".
- OpenAI, Google and Cohere citation features (not searched).

## Open questions

- Does MiniCheck or scandi-nli work when the claim paraphrases an article?
- The 2026 preprints are unreplicated.

The Vaquill and CourtListener-scope items are secondary or search-summary only, flagged low
confidence in `findings.jsonl`.
