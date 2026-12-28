# Task 12: Retrieval approaches for QA over statutes and regulations

## Answer (about 300 words)

All numbers below are from sources I opened; most are 2025-2026 preprints or workshop papers, so treat them as indicative.

**Keyword vs embeddings.** No stable winner. BM25 beat a dense retriever (E5-Mistral) on GDPR (EN) and a French civil code (ClaimRAG-LAW, preprint, 2 documents). On BSARD (ACL 2022) BM25 R@100 was 51.3 and zero-shot CamemBERT 4.2, but fine-tuned bi-encoders reached 74.8. On ObliQA (financial regulation) RIRAG found MS-MARCO-only neural retrievers on par or worse than BM25 and larger embedders up to 3.4 points better. In RegOps-Bench (Korean regulations) dense Recall@10 was 55.9 vs BM25 34.8.

**Hybrid.** Best on ObliQA in one workshop paper: Recall@10 0.833 vs BM25 0.761 and fine-tuned semantic 0.810. Not tested against cross-references.

**Citation / cross-reference following.** Modest gains: +2.7 Recall@10 over dense+rerank from expanding over the explicit citation graph (RegOps-Bench, authors' own benchmark); small, mostly reordering gains from a GNN over references (JuriFindIT, EACL 2026 Findings). Multi-hop questions stay hard: dense Recall@10 about 35 at L3/L4, full gold-set coverage 5-10%. Implicit (unmarked) references were 68% of missed edges in one preprint.

**LLM-extracted knowledge graphs.** Did not beat plain retrieval on single-document QA: naive RAG 0.82 vs LightRAG Mix 0.86, graph-only 0.57-0.65 (RAGE-KG 2025); LightRAG and HippoRAG-2 below dense in RegOps-Bench. Vendor accuracy claims (Graphwise) have no method.

**Date-correct answers.** Strongest evidence: static RAG retrieved the date-applicable version 0% of the time; version index plus date filter 98.3% (French tax, workshop). German statutes (ICAIL 2026): hard as-of filter lifted correct outcome from 24% to 87%; embeddings vs LLM table-of-contents selection did not differ.

## Not found
- Any Swedish-language statute retrieval benchmark.
- A controlled ablation of keyword vs embedding vs hybrid vs citation-graph on the same statute corpus with article-level citation accuracy.
- Primary text for SAT-Graph RAG, CanLegalRAGBench, Han et al. 2025 (only snippets/second-hand).

## Open questions
- Does LegalGraphRAG have a peer-reviewed ACL 2026 version (listing seen, not opened)?
- Do ObliQA hybrid gains hold when questions are not generated from the target passages?
- Gold-article-level evaluation under as-of dates for multilingual (EN/SV) corpora.
