# Task 14: alternatives to vault-plus-embeddings

## Answer (about 300 words)
No source found compares these designs on a few-hundred-document English/Swedish legal corpus with article citations and as-of dates. The evidence is indirect.

**No-index agent over a file tree.** Claude Code's lead engineer says it replaced a RAG index with agentic search, judged mostly by "vibes", and that it avoids index drift "at the cost of latency and tokens" (secondary transcript). A May 2026 study (arXiv 2605.15184) found grep beat vector retrieval on LongMemEval, with the harness explaining much of the gap. Cursor's own measurement goes the other way: adding semantic search gave +12.5% accuracy on average. All of this is code or chat memory, not law.

**Long-context loading.** Anthropic advises skipping RAG under about 200k tokens. Current pricing: Sonnet 5.5 is $2/MTok input ($0.10 cached) with the 1M window at standard rate. Chroma reports uneven performance as input grows; LegalBench-RAG authors say long contexts cost more and invite hallucination, but neither measured legal long-context directly.

**Vector/graph DB.** Embedded stores are cheap but sqlite-vec is "pre-v1". LegalBench-RAG shows snippet-level retrieval precision is low (6.4% at k=1) and a reranker did not help. Anthropic's contextual retrieval cut top-20 failures from 5.7% to 1.9% at $1.02/M document tokens (vendor data, non-legal). Graph indexing is LLM-heavy; a survey (de Martim 2026) warns graphs do not by themselves supply legal validity structure.

**Date correctness** is the weak point of all designs: ICAIL 2026 shows plain LLMs fail on amended statutes and retrieval helps; TimelyRAG reports +28.6% nDCG@10 from temporal ranking (abstracts only). Snapshot versioning gives point-in-time retrieval but not event-grounded reconstruction.

**Commercial products.** Stanford's study: Lexis+ AI 65% accurate, Westlaw AI 42%, hallucination 17-33% (US case law, 2024 versions). EUR-Lex Cellar has a keyless SPARQL/REST interface (snippet only).

## Not found
- Any head-to-head of the four designs on legal text.
- Prices or Swedish coverage for Karnov/Notisum, Lexnova, regulatory-intelligence vendors.
- Official Riksdagen/EUR-Lex documentation on historical versions (only snippets).
- Measured developer-maintenance effort for any design.
- pgvector or Qdrant operating-cost data.

## Open questions
- Corpus token size (my assumption only: likely above 1M tokens if hundreds of full acts).
- Does the German benchmark's RAG advantage hold against an agent with structured version-aware file layout?
- Do Swedish-language embeddings perform comparably?
