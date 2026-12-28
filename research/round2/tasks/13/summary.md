# Task 13 summary: Obsidian-style vault as machine-queried KB (graph + embeddings)

All sources are secondary (blogs, READMEs, forum threads, registry listings); quotes passed through a fetch summariser and should be re-checked before citation. Only two academic items (arXiv abstracts) touch versioned legal text, and neither involves Obsidian.

**Tools.** Several MCP servers/scripts read a vault folder and combine embeddings with wikilink graphs: ObsiRag (hybrid dense+BM25, depth-1 link/backlink expansion, cross-encoder rerank), omega-obsidian (wikilinks/tags/backlinks tool, bge-small ONNX or TF-IDF), freshvault (bge-m3 via Ollama, dense only; link tools unconfirmed), and a self-built SQLite/sqlite-vec/FTS5 graph over ~3,300 notes. Smart Connections and obsidian-local-rest-api are plugins that run inside the app; the REST plugin has no embeddings. Obsidian's official headless client only syncs (needs paid Sync).

**Without the desktop app.** Folder-reading servers (ObsiRag, omega-obsidian, fsck's tool, dotzlaw's pipeline) do not appear to need the app; none of the pages states it explicitly.

**Scale.** No source reports machine-generated notes at tens of thousands with an embedding+graph tool. Largest reports: ~3,300 notes (SQLite graph), 20k notes (2022 Smart Connections user, memory concern), 40-50k notes causing UI lag in the app (forum, 2024).

**Versions.** No Obsidian-specific documentation of dated versions of the same text. Literature: static current-version RAG got 0% date-applicable retrieval on French tax law; a multi-version retriever got 98.3% (arXiv abstract).

**Problems.** Re-embedding on restart, YAML parse failures, PageRank non-convergence, hub-note blowup, one-way links, vector search failing on synthesis/temporal questions, abandoned/inactive listings.

## Not found
- Any report of an Obsidian vault holding multiple dated versions of the same statute with query-by-date.
- Any benchmark at 10k+ machine-generated notes for embedding+graph retrieval.
- Explicit statements that the folder-based tools run without Obsidian installed.
- Swedish/multilingual retrieval quality in vault tools (only bge-m3 mentioned for multilingual).

## Open questions
- Do the repos (not listing pages) of ObsiRag, omega-obsidian, freshvault confirm no app dependency and what link tools exist?
- Which FiscalQA Pro figures are right (listings disagreed on question counts)?
