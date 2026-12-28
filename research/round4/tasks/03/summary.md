# Task 03: document-structure retrieval (summary)

**Methods and tools.** PageIndex (VectifyAI, MIT, v0.4.0 of 2026-10-12): tree from the PDF's own layout, LLM walks the tree; local mode needs an LLM key (OpenAI, Anthropic, OpenRouter or any OpenAI-compatible endpoint), text-layer PDFs only, page-level citations. Maker figures: about $0.001/page to index; 13 s to 4.5 min per 9-1,098-page PDF; 85.5-100% on 62 running-text questions at $0.003-0.08/question; 98.7% FinanceBench. No independent confirmation found. RAPTOR (MIT, last push 2024-09) builds its tree by clustering, not from headings. Docling (MIT, v2.138.0) and LlamaIndex (MIT, v0.14.25) are structure parsers/chunkers.

**Independent or third-party measurements.**
- PwC, SEC filings (1,200 filings, 150 questions): hierarchical ToC-node system lost to vector agentic RAG, 68% win rate; bottleneck was the LLM picking sections from the ToC; tree build $0.97-6.12 (and a $30.62 figure) per 10-K.
- Nuclear regulatory (200 questions): authors' PageIndex-style ablation 43.5%; RAPTOR 75.5%; their planning agent 81.5% but 93 s and 86K tokens per query vs RAPTOR 1.8 s.
- German BGB: section-aligned chunks with embeddings Recall@10 0.46; RAPTOR middle tier, 3-6 h build; summaries cross structural boundaries.
- Korean fire law: citation-graph reranking +~1 point over best dense (Recall@10 54.7).
- Syntheia (vendor, 20 questions): index navigation tied with full injection on 18/18.

**Dates.** Tree tools do not address validity dates. Separate work: static RAG retrieved the date-applicable version 0% of the time (FiscalQA Pro); versioned indexes reach 98.3%; SAT-Graph RAG proposes per-article versions but only qualitative evaluation.

**Failure modes documented.** ToC selection errors; over-selection by titles-only scans; index must be read by LLM each query (about 98.6K tokens for 15 documents); multi-hop cross-chapter questions; wrong validity metadata propagates; local models untested.

## Not found
- Any evaluation of PageIndex or tree navigation on Swedish text, EU regulations, or statute article retrieval with a stated date.
- Any test of PageIndex with a local open-weights model.
- Full text of the Vietnamese SAGE paper (publisher blocked); its "RAPTOR 41.0%" figure is unverified.
- PageIndex File System mechanics (searched once, nothing primary).

## Open questions
- PwC (tree loses) vs vendor FinanceBench (tree wins): which tree builder and model did PwC use?
- v0.4.0 release vs pyproject 0.2.10 discrepancy.
