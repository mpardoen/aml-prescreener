# Knowledge-base options for the regulatory corpus

Based on tasks 10-15. Evidence is thin and mostly secondary or preprint; source tier is given where a number appears. Requirements: one developer, a few hundred EN/SV documents, self-hosted Linux, article-level citations, correct as of a stated (possibly past) date.

## What the evidence says

1. **Date correctness is the decisive requirement and the weakest point of every design** (tasks 11, 12, 14, 15). Static current-version retrieval returned the date-applicable article 0% of the time, versus 98.3% with a version index plus date filter (French tax, workshop paper; question count disputed, 209 vs 35). A German statute study (ICAIL 2026) lifted correct outcome from 24% to 87% with a hard as-of filter. All preprint or abstract level.
2. **Retrieval method has no stable winner** (task 12). BM25 beats dense retrieval on some legal sets; hybrid is best on ObliQA (R@10 0.833 vs 0.761); citation-graph expansion adds a modest +2.7 R@10; LLM-extracted graphs did not beat plain retrieval. No source compares them on one statute corpus, and there is no Swedish benchmark.
3. **Sources supply versions for EU law, not for Swedish law** (task 10). EUR-Lex Cellar needs no key and gives each dated consolidated version its own CELEX id (e.g. `02015L0849-20180709`) via SPARQL, with XHTML/Formex through content negotiation. Riksdagen open data gives current consolidated text only; dated Swedish history was not found. FI offers PDFs, no API and no FFFS consolidation feed. AMLA reuse is non-commercial with attribution.
4. **Data models for time exist** (task 11): Akoma Ntoso temporal groups, legislation.gov.uk dated URIs with per-provision status, ELI `date_applicability` (distinct from entry into force). Nobody documents QA built on them.
5. **A vault is undocumented territory for this use** (task 13). No source reports multiple dated versions of one text in a vault, nor embedding plus graph retrieval at tens of thousands of machine-generated notes (largest about 3,300). Folder-reading tools (ObsiRag, omega-obsidian, a SQLite/sqlite-vec graph) seem not to need the app, but none says so. Reported problems: re-embedding on restart, YAML parse failures, hub-note blowup, UI lag at 40-50k notes.
6. **The case for doing less is real but unproven for law** (task 14). Grep-style agentic search beat vector retrieval on one non-legal memory benchmark; Anthropic advises skipping RAG below about 200k tokens, and a few hundred full acts probably exceed 1M tokens. Embedded stores are cheap (sqlite-vec is pre-v1). Commercial legal AI tools hallucinate 17-33% (Stanford, US case law).
7. **An evaluation set can be built small** (task 15). 50-200 questions. For date-dependent ones, pick articles with a real change between versions, embed a fact date, require the right version, and score "date-applicable version retrieved" separately from answer correctness. Deterministic nugget scoring (required article plus value) avoids an LLM judge, whose agreement on cited legal basis was weak (kappa 0.549).

## Options

| Option | Fits | Against | Evidence gap |
|---|---|---|---|
| A. Versioned file tree (one file per article per version, front matter with valid_from / valid_to and CELEX id), agent with grep/read, no index | Smallest build; as-of date is a file filter; easy to inspect and diff | Token and latency cost; cross-document questions rely on agent navigation | No legal-text comparison with indexes |
| B. A plus SQLite (FTS5, optional sqlite-vec) over the same files, date filter in the query | Hybrid retrieval with a hard as-of filter; files remain the store of record; cheap | Index to build and maintain; Swedish embedding quality unknown | Hybrid gains not tested together with date filters on EU/SE text |
| C. Obsidian vault with embeddings and link graph | Human-browsable; link graph for cross-references | No documented dated-version handling; scale and app dependence unverified | Largest gap of all options |
| D. Dedicated vector or graph database, LLM-extracted graph | Scales | Graphs did not beat plain retrieval; heavy LLM indexing; overkill at this size | No legal evidence of benefit |
| E. Commercial product (Karnov, Notisum etc.) | Maintained content | Price and version coverage not found; EN/SV regulatory scope unknown | Not assessed |

## Recommendation

Start with **A**, built on the version-aware structure in items 3 and 4, and add **B**'s SQLite index only if the evaluation set (item 7) shows the agent search missing articles. Treat the vault as a reading layer if wanted, not the retrieval substrate, until someone shows it handles dated versions. Whatever is chosen, build the evaluation set first, with date-dependent questions, because the published results do not transfer to Swedish text.

## Open before deciding

- Does Riksdagen or Regeringskansliet expose prior versions of an SFS text, or must they be rebuilt from the SFSR amendment chain? (tasks 10, 11)
- Corpus size in tokens (task 14 assumed above 1M).
- Karnov and Notisum price and coverage.
- Whether the repos (not the listings) of ObsiRag, omega-obsidian and freshvault confirm no app dependency.
