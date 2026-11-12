# Task 12 summary

**Legal QA with citations (closest measured):** bLLeQA (Belgian law, French/Dutch, article citations, LLM-judge 1-5 correctness; aclanthology 2026.knowfm-1.4, pp. 38-41). Best hosted model: mean correctness 4.2 (~20% flawed outputs). Best open models (GLM-5, Qwen3.5-397B-A17B, Kimi-K2-Thinking, all far too large for one machine): at most 3.9 FR / 3.7 NL (~35% flawed). Gap about 0.3-0.5 points. Qwen3.5 family from 27B up reaches ~3.7 with high faithfulness and high citation recall, i.e. a 27B model sits near the best open result. Open models match or beat GPT-5-mini and Claude-Haiku-4.5. All models weak at refusing on incomplete context (best refusal F1 56 hosted, 52 open). Models were called through OpenRouter; no hardware, licence or context data in paper. Retrieval: hosted voyage-3-large R@100 81.8/79.6 vs open BGE-Multilingual-Gemma2 9B 79.9/74.7.

**Swedish (EuroEval Swedish generative, data updated 2026-10-10, rank score lower=better):** best hosted gpt-6.1-sol 1.20; claude-sonnet-4-6 1.63; best open Qwen3.6-27B-FP8 1.54 (Apache-2.0, 262k native context, rank 4); gemma-4-31B-it 1.60 (Apache-2.0, 256k); Mistral-Small-3.2-24B 1.80 (Apache-2.0, ~55 GB bf16). Reading comprehension (multi_wiki_qa_sv F1): Mistral-Small-3.2 81.7, gemma-3-27b-it 77.6, Qwen3.6-27B 74.6 vs claude-sonnet-4-6 72.2, gpt-5-mini 71.5. Swedish facts: open 23-37 F1 vs hosted 57-95.

**Serving:** vLLM Apache-2.0 v0.31.0 (5 Oct); llama.cpp MIT b11609 (14 Oct, pre-release label); Ollama MIT v0.40.3 (11 Oct 2026).

## Not found
- Any Swedish legal or regulatory QA-with-citation benchmark.
- Any benchmark with date-conditioned (as-of) legal answers.
- Per-model bLLeQA numbers for 27B-class models (Table 9 garbled in PDF extraction).
- Measured single-GPU hardware for Qwen3.6-27B / gemma-4-31B (cards give none); gemma-3-27b licence.
- EU regulation English QA with open models (LegalBench-RAG gave retrieval only, no open vs hosted generation).

## Open questions
- Does bLLeQA's French/Dutch result transfer to Swedish statutes?
- EuroEval lists context 8192 for open models (eval setting), not native.
