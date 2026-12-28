# Task 07 summary: embedding and reranking models, Swedish and legal measurements

**Answer.** No benchmark found measures any model on Swedish legal retrieval. Swedish and legal evidence exist separately.

- **Swedish retrieval (non-legal)**: SEB / MTEB tasks SweFAQ and Swednretrieval (NDCG@10, x100, from the MTEB results repo, cloned 2026-10-14; SweFAQ / Swedn): Gemini-embedding-001 84.8/85.8; voyage-multilingual-2 83.8/81.6; OpenAI 3-large 81.6/82.2; multilingual-e5-large 80.0/79.2; bge-m3 76.6/81.0; snowflake-arctic-l-v2.0 78.8/80.4; jina-v3 78.3/79.8; Qwen3-Emb 0.6B 67.7/71.2, 4B 72.7/80.3, 8B 78.1/-; KBLab sentence-bert-swedish: no entry; Scandi EmbeddingGemma 54.4/55.4.
- **Legal retrieval**: MLEB (Isaacus, vendor-run, English-heavy, EU = GDPR only), NDCG@10 task avg: Kanon 2 Embedder 86.03 (API only, $0.35/1M), Voyage 3 Large 85.71, Qwen3-Emb-8B 82.96 (Apache-2.0, local), 4B 81.96, 0.6B 77.13, EmbeddingGemma 75.16, Arctic-L-v2 74.08, bge-m3 69.44, e5-large-instruct 68.11. MTEB legal tasks are German, English, Indian; none Swedish.
- **Both Swedish and legal**: only LEMUR (EU environmental law, 25 languages, Swedish included, document-level, Acc@k, fine-tuned models; which base model unclear; low confidence). Swedish Top-5 original 95.3 test-only, 85.9 full corpus.
- **Rerankers**: no Swedish measurement found for any. Legal: only Jina self-reported (jina-reranker-v3.5, CC-BY-NC) on AILA/LegalQuAD/LegalSum. No numbers found for bge-reranker-v2-m3 or Qwen3-Reranker on legal.
- Local, permissive licence (MIT/Apache): bge-m3 (8192 tok), e5 (512 tok), Qwen3-Embedding (32k+), Arctic-L-v2 (8192). Non-commercial: Jina v3/v5/reranker. Specs in findings.jsonl.

## Not found
- Any Swedish legal retrieval benchmark; Swedish statute/government bill/supervisory decision retrieval scores.
- Any Swedish reranker measurement (bge-reranker-v2-m3, Qwen3-Reranker, Jina, Cohere, Voyage).
- Kanon 2 Embedder max input length and open weights; Swedish results for Kanon 2/MLEB.
- Prices not read: OpenAI, Cohere, Jina API (OpenAI page did not render).
- SweFAQ/Swedn for voyage-3-large, voyage-4, jina-v5, embeddinggemma-300m, jina-reranker-v3.
- Independent (non-maker) replication of MLEB.

## Open questions
- Which base model do LEMUR App. H tables 4/5 report?
- Are MTEB results-repo scores self-submitted per model?
- Kanon 2 context length; confirm Isaacus per-text token overhead (13/12 vs 1313/1212 from a snippet).
- bge-m3 exact parameter count not read.
