# Task 11 summary (status: budget_exhausted, partial coverage)

All capability claims below come from fetch summaries of READMEs/docs (confidence low) and are maker claims; no independent measurement found.
- Licences/releases (read 2026-10-14): RAGFlow Apache-2.0 (v1.0.0-rc1, 2026-09-28); Dify modified Apache 2.0 (v1.17.1); Haystack Apache-2.0 (v3.3.0); LlamaIndex MIT (v0.14.25); Kotaemon Apache-2.0 (v0.12.0); AnythingLLM MIT (v1.18.0); PaperQA2 Apache-2.0 (v2026.08.12); txtai Apache-2.0. Open WebUI has a custom licence with a branding clause (50-user exception).
- Citation granularity: LlamaIndex CitationQueryEngine gives passage-level numbered citations (512-token citation chunks); page numbers only if node metadata carries them. PaperQA2 cites document plus page range. Kotaemon highlights in a PDF viewer. RAGFlow, AnythingLLM, PrivateGPT, LightRAG, txtai claim citations; granularity unverified.
- Metadata filtering: Haystack documents comparison operators (>=, <=) with AND/OR/NOT; its example filters dates as numbers; support depends on the document store. Dify has a Time metadata type. RAGFlow has metadata management (since v0.23.0 per an unopened search snippet); retrieval-side filtering unverified. PaperQA2 has no documented metadata filter.
- Multilingual: SEB (2024) found multilingual-e5-large the best open embedding model on its Swedish/Scandinavian tasks (none legal); bge-m3 not covered.
- Local running: PaperQA2 (ollama, llama.cpp, sentence-transformers), AnythingLLM, RAGFlow (4 cores/16 GB/50 GB recommended, Docker).

## Not found
Chunking/indexing internals for RAGFlow, Dify, AnythingLLM, Kotaemon; LlamaIndex FilterOperator date filters; RAGFlow/Dify retrieval-time filter syntax (ragflow.io/docs/manage_metadata and v0.27.0 variant returned 404); R2R (README fetch returned only a path); Verba; licences for LightRAG, PrivateGPT, and Kotaemon text in README; issue trackers and maintenance burden for all; any "valid at date" semantics; independent evaluations on Swedish legal text.

## Open questions
Is RAGFlow v1.0.0-rc1 or an earlier tag the stable release? Do any of these tools store article/section locators in citations rather than chunk numbers?
