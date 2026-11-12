# Task 02 summary: graph plus embedding search for cross-referenced legal text

**Answer (from 11 sources opened; see findings.jsonl).**

- **Controlled comparisons favour plain or hybrid retrieval on simple lookups.** Han et al. (preprint, v3 2026-03) and GraphRAG-Bench (ICLR 2026) find vanilla RAG equal or better on single-hop fact retrieval. LLM-extracted graphs help mainly on multi-hop and temporal-comparison categories. None of these use legal text.
- **Legal-text LLM-graph results are weak evidence.** The EU Directives benchmark (CEUR, Nov 2025) gives average accuracy: naive dense RAG 0.82, LightRAG Mix 0.86, KG-only 0.57-0.65. Query time was 1.76 s for naive RAG and 3-9 s for graph systems (remote GPT-4o). The Indian-law hybrid (70% vs 37.5%, 40 synthetic questions) and LightRAG's "Legal" win rates (84.8%) are LLM-judged and come from the authors, not independent measurements.
- **Graphs built from document structure and citations** raised recall modestly: SearchFireSafety Recall@10 53.77 to 54.70 (BGE-M3), 48.70 to 53.26 (smaller model); BSARD R@100 79.9 to 82.3 (trained graph encoder). All of these compared against BM25 or dense retrieval only; none against a tuned BM25-plus-dense hybrid with parent-article expansion.
- **Dates.** FiscalQA Pro (preprint, 2026-08): static RAG found the date-applicable version 0% of the time; a graph-free, version-indexed dense+BM25 (RRF) retriever with a date-resolution step reached 98.3%. SAT-Graph RAG models versions as graph nodes but is evaluated qualitatively only.
- **Cost.** Indexing 56k tokens took 475k-655k LLM tokens for LightRAG and MS-GraphRAG (GraphRAG-Bench Table 15); extrapolation to 2M tokens is mine, not measured. Microsoft claims LazyGraphRAG indexing equals vector RAG cost; GraphRAG-Bench lists it at 591k tokens (conflict, both recorded). BNP/Neo4j authors say LLM graph building is error-prone and their prompts were English-only.
- **Stores.** SAT-Graph RAG says relational tables plus a vector column suffice. Kuzu is archived (final 0.11.3). Others read 2026-10-14: LightRAG MIT v1.5.7, Apache AGE v1.8.0-rc0, sqlite-vec v0.1.9, duckpgq v0.10.1.

## Not found
- Any measured latency or cost for local-only graph plus vector stores on a legal corpus.
- Any Swedish or Swedish/EU mixed-language evaluation of graph retrieval.
- Independent benchmark of Postgres AGE, DuckPGQ or SQLite recursive CTEs vs Neo4j (only a self-published AGE SDK result seen in a search snippet, not opened).
- A head-to-head of explicit cross-reference edges against tuned hybrid search at article-citation level.
- Table 4 timing in Han et al. could not be aligned to methods.

## Open questions
- Whether the 0.04 accuracy gain (LightRAG Mix vs naive) survives with a local model and a BM25 arm.
- Windows support and maintenance status of AGE/DuckPGQ.
- Legal RAG Bench and Neo4j documentation were not read in full text (low confidence).
