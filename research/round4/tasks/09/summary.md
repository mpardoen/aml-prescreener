# Task 09 summary (status: budget_exhausted; about 26 network requests counting each curl, slightly over 25)

Measured results on versioned legal text exist, but only for plain retrieval over a versioned index, not for bitemporal databases or temporal knowledge graphs.

- FiscalQA Pro (French tax code, 32,436 article-versions, 209 questions, 11 models; arXiv 2608.09393): static current-version RAG retrieves the date-applicable version 0% of the time (2.7% strict); a dense+BM25 retriever over a multi-version index conditioned on query date reaches 98.3% strict. Caveats: article number is in 83.7% of questions; the best retriever is proprietary; the index keeps 3 versions per article.
- German statutes (arXiv 2605.23497, 312 synthetic QA, LLM judge): Claude Sonnet 3.7 vanilla 24.35% vs 86.96% with RAG using date extraction and version filtering.
- TimelyRAG (arXiv 2609.11572): up to +28.6% nDCG@10 on its own benchmark; maker claim; repo licence not checked.
- Graphiti: Apache-2.0; main pyproject 0.32.0, latest release tag v0.30.2 (2026-09-08). Needs structured-output LLMs; small models may fail; local LLMs supported. Only benchmark is the maker's (conversational memory). Independent run (arXiv 2604.01707) could not index LongMemEval in 2 days.
- XTDB: MPL-2.0, bitemporal SQL; v2.1.0 (2026-08-06), 2.2.0 betas after. No legal QA or cost data.

## Not found
- Any QA measurement of Graphiti, XTDB, TerminusDB, Dolt or git stores on legal text.
- Dollar/token ingestion cost for Graphiti on documents (a mirror site 6-10 LLM calls per episode estimate came from a search snippet only; not used).
- Swedish or EU as-of-date benchmark; Swedish SFS consolidated-version access.
- Dolt, TerminusDB, lakeFS, git-based stores: not searched.

## Open questions
- Does Graphiti set valid_at from legal effective dates or from LLM reading? Not verified.
- A search summary reported an ICML version of FiscalQA with 35 questions and about 83%; not opened, so unresolved.
- TimelyRAG licence; NeurIPS ANEEL paper unopened.
