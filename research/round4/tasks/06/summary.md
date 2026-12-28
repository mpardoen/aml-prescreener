# Task 06 summary (status: budget_exhausted, ~30 calls)

Versions/licences (GitHub API, read 2026-10-14): sqlite-vec v0.1.9 (2026-03-31, Apache-2.0; v0.1.10-alpha.4 pre-release 2026-05-18); LanceDB v0.40.0 (2026-10-07, Apache-2.0); Qdrant v1.19.2 (2026-10-05, Apache-2.0); DuckDB v1.5.6 (2026-09-28, MIT); Tantivy 0.26.1 (2026-05-10, MIT); pgvector newest tag v0.8.7 (PostgreSQL-style licence); pg_textsearch v1.5.1 (PostgreSQL licence); ParadeDB v0.26.1 (AGPL-3.0).

Filter + keyword + vector in one query:
- Qdrant: Query API prefetch + RRF/weighted RRF/DBSF fusion; native RFC 3339 datetime range filters; formula queries can add recency decay; multivector rescoring. Keyword side is BM25 sparse vectors (v1.19.x notes) or `text` match filter. Per-prefetch filter semantics not confirmed.
- LanceDB: hybrid with default RRFReranker, plug-in rerankers (Cohere, CrossEncoder); `where` is prefilter by default for both sub-queries, postfilter optional. Native BM25 FTS (not Tantivy); no AND/OR in query strings; phrase needs positions; new rows unindexed until optimize().
- SQLite: FTS5 (bm25, rank, phrase/NEAR; no Swedish stemmer, porter English-only) + sqlite-vec vec0 metadata columns (=, !=, <, <=, >, >=; max 16; LIKE/IS NULL unsafe). Fusion done in your own SQL. sqlite-vec is pre-1.0, brute-force KNN (ANN only in alpha).
- DuckDB: FTS ext has swedish stemmer, match_bm25, must be rebuilt manually; vss HNSW persistence experimental, "do not use in production", index must fit RAM. Brute-force array distance works.
- pgvector + Postgres FTS: filters are applied after ANN scan (fewer rows; iterative scan since 0.8.0); RRF/cross-encoder in user code. pg_textsearch adds BM25 but Boolean filter + BM25 not yet one optimised scan.
- Tantivy: MIT library, BM25, phrases, ranges, facets; no vector search stated.

Independent measurements: none found.

## Not found
Resource figures (RAM/disk) for any tool; Qdrant filterable-HNSW text and per-prefetch filter semantics; Swedish stemmer in Tantivy/pg_textsearch; ParadeDB docs; operational issue lists for Qdrant, DuckDB, pgvector; sqlite-vec maintainer activity; independent benchmarks.

## Open questions
Do two-sided validity ranges (valid_from <= d AND valid_to >= d) stay efficient in each engine? Most fetches were summarised by a small model (confidence medium).
