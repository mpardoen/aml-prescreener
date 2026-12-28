# Solutions for the legal knowledge base (round 4 synthesis)

Built from tasks 01-13 (274 findings) and the sample re-check in task 14. Quotes and locators are
in each `tasks/<id>/findings.jsonl`; this file gives the task number for every claim. Statements
marked "orchestrator's" are my reasoning, not a finding.

## 1. What the round established

1. **The date is the hard part, and a versioned index solves it where it has been measured.**
   On the French tax code, retrieval over the current text only found the version applicable on
   the question's date 0% of the time; a keyword-plus-embedding retriever over an index holding
   several versions per article, conditioned on the date, reached 98.3% (FiscalQA Pro, arXiv
   2608.09393; tasks 01, 02, 05, 09). On German statutes, a model without retrieval scored 24.35%
   and 86.96% with date extraction and version filtering (arXiv 2605.23497; tasks 05, 09).
   Caveats: both are 2026 preprints or proceedings papers, not replicated; the article number
   appears in 83.7% of the French questions; the best French retriever is proprietary.
2. **No graph was needed for that result.** The 98.3% system has no graph (task 02).
3. **Nothing measures any design on Swedish legal text.** Not retrieval, not embeddings, not
   re-rankers, not answering models, not citation checkers (tasks 01, 03, 05, 07, 10, 12).
   Swedish and legal evidence exist only separately.
4. **The source data exists with versions, but internal cross-references are not tagged.**
   Cellar serves each dated consolidated EU text under its own CELEX number, in English and
   Swedish, free and without a key. In Formex and in the consolidated XHTML, "Article 33" or
   "paragraph 1" is plain text; only references to other acts are tagged (tasks 08, 13).
   lagen.nu is the only source found with section-level Swedish text and dated versions; it
   also carries FFFS and Swedish-language EU acts (task 04; consistent with round 3 task 18).

## 2. The candidates

### S1. Curated provision catalogue (task 01)

- No study measures a model restricted to a pre-approved provision list on any law.
- Nearest evidence: closed-set article prediction on Chinese criminal law, F1 89.65 (ACL 2026,
  fine-tuned model, no dates). In a synthetic AML triage preprint, restricting citations to
  retrieved policy identifiers gave citation validity 0.96-0.98 against 0.62 without; "valid"
  means only that the identifier exists.
- Documented failures: an incomplete list rejects real provisions (54 of 54 flagged citations
  were real in one study); an existence check passes a real but wrong provision; statute and
  implementing regulation get confused.
- Maintenance needs legal expertise and grows with coverage (position paper).
- **For:** invented citations become impossible; reviewable by hand; fits the narrative use.
  **Against:** does not help with wrong-but-real citations; cannot answer open questions;
  completeness is the developer's burden.

### S4. Hybrid index with a hard date filter (tasks 02, 06, 07, 09)

- Best-supported design for dated questions (section 1, point 1).
- **Stores (task 06; no independent measurements, most from documentation read through a
  summarising fetch, medium confidence):**

| Store | Licence, release | Keyword + vector + date filter | Reported limits |
|---|---|---|---|
| LanceDB | Apache-2.0, v0.40.0 (2026-10-07) | Built-in fusion (RRF), plug-in re-rankers; `where` filters before search by default | No AND/OR in keyword queries; new rows unindexed until `optimize()` |
| Qdrant | Apache-2.0, v1.19.2 (2026-10-05) | Built-in fusion (RRF, weighted, DBSF); native datetime range filters | A server to run; per-branch filter semantics not confirmed |
| SQLite FTS5 + sqlite-vec | Public domain + Apache-2.0, v0.1.9 | Fusion written by hand in SQL; metadata columns with comparisons | No Swedish stemmer; sqlite-vec is pre-1.0 and scans all vectors |
| DuckDB | MIT, v1.5.6 | Swedish stemmer in the keyword extension; fusion by hand | Vector index "do not use in production"; keyword index rebuilt manually |
| PostgreSQL + pgvector | PostgreSQL licence, v0.8.7 | Fusion in user code | Filters applied after the vector scan; a server to run |

- **Embedding models (task 07).** Scores are NDCG@10. Swedish = SweFAQ / Swedn (non-legal,
  MTEB results repository, re-read by task 14). Legal = MLEB task average (vendor-run,
  English-heavy).

| Model | Runs locally | Swedish | Legal | Input limit |
|---|---|---|---|---|
| Qwen3-Embedding-8B | Yes, Apache-2.0 | 78.1 / not measured | 82.96 | 32k tokens |
| Qwen3-Embedding-4B | Yes, Apache-2.0 | 72.7 / 80.3 | 81.96 | 32k tokens |
| bge-m3 | Yes, MIT | 76.6 / 81.0 | 69.44 | 8,192 tokens |
| multilingual-e5-large | Yes, MIT | 80.0 / 79.2 | 68.11 (instruct variant) | 512 tokens |
| Gemini-embedding-001 | No | 84.8 / 85.8 | not recorded | n/a |
| Kanon 2 Embedder | No, $0.35 per 1M tokens | not measured | 86.03 | not found |

- Re-rankers: no Swedish measurement for any; legal results only as Jina's own claim, and that
  model is non-commercial (task 07).
- **For:** only design with measured date-correct retrieval; cheap per query; all parts run
  locally. **Against:** an index to keep in step with the files; Swedish legal quality unknown
  until tested here.

### Graph layer on top of S4 (tasks 02, 08, 09)

- **Model-extracted graphs:** on EU directives, plain embedding retrieval scored 0.82 answer
  accuracy, the best graph hybrid 0.86, graph-only systems 0.57-0.65, with query time 3-9 s
  against 1.76 s (CEUR, November 2025; remote model). Two controlled comparisons outside law
  find plain retrieval equal or better on single-fact lookups. Building costs 475k-655k model
  tokens per 56k tokens of text; scaled to this corpus that is roughly 17-23 million tokens
  (orchestrator's extrapolation, not measured). One set of authors calls model graph building
  error-prone and English-only in their prompts.
- **Graphs from explicit references:** Recall@10 rose from 53.77 to 54.70 with a strong
  embedding model and from 48.70 to 53.26 with a smaller one (Korean fire-safety law, authors'
  benchmark). No comparison against a tuned keyword-plus-embedding hybrid exists.
- **Temporal graph tools:** Graphiti (Apache-2.0) and XTDB (MPL-2.0) have no legal measurement;
  an independent run could not finish indexing a benchmark with Graphiti in two days.
- One design paper states that relational tables plus a vector column are enough to hold
  versions and references; Kuzu, the embedded graph database, is archived.
- **For:** follows definitions and references. **Against:** small measured gain, slower, and
  the model-extracted kind is costly and unreliable.

### S5. Structure-navigating retrieval (tasks 03, 10)

- PageIndex (MIT, v0.4.0) reports 98.7% on a finance benchmark; maker's claim only.
- Third-party results are mixed to negative: a table-of-contents system lost to vector retrieval
  on SEC filings (68% win rate for vector; the model picked the wrong sections); a
  PageIndex-style baseline scored 43.5% against 75.5% for clustered summaries on nuclear
  regulation; on the German civil code, section-aligned chunks with embeddings did better.
- On German statutes with date filtering, table-of-contents selection and embedding search were
  not significantly different (ICAIL 2026; task 14 could not confirm "peer-reviewed").
- A model call per query; tree tools do not handle dates; untested with local models.

### S3. Agent searching versioned files (task 10)

- No comparison on law, Swedish, or a corpus this size.
- One 780-page report: the agent scored 58.8%, keyword search 51.0% (not distinguishable),
  embeddings 15.7%; the agent used about ten times the input tokens and 31.4 s against 12.7 s.
- On chat-memory questions search-by-grep beat vector search in 8 of 10 setups, and the result
  depended on the harness. Accuracy fell 13.6 points when a web corpus doubled to 200k documents.
- **For:** no index. **Against:** tokens and seconds per question, which the confirmed scope
  rules out as the main path.

### S7. Off-the-shelf self-hosted application (task 11; thin, README-level, low confidence)

- Licences: RAGFlow, Haystack, Kotaemon, PaperQA2, txtai Apache-2.0; LlamaIndex, AnythingLLM
  MIT; Dify modified Apache 2.0 with restrictions; Open WebUI custom with a branding clause.
- Only Haystack documents comparison operators on metadata; none documents "valid on date".
- Citations: LlamaIndex per passage, PaperQA2 document plus page range, Kotaemon highlights in a
  PDF viewer. None was found citing an article or section.
- Not found: maintenance burden, chunking internals for the applications.

### S9. Live official sources at question time (tasks 04, 13)

- EUR-Lex MCP server (community, Apache-2.0, v0.18.2): per-article text in 24 languages, no
  as-of-date parameter, title-only search.
- Riksdagen: current consolidated text only.
- lagen.nu: keyless API, bulk download (about 4.5 GB), remote MCP, dated versions and diffs.
- No programmatic access found for Finansinspektionen, EBA or AMLA.
- No study compares answering from live sources with a local copy.
- Orchestrator's: a remote MCP receives the query, which conflicts with the confidentiality
  requirement; these are sources for building the base, not for answering.

### S10. Existing products and datasets (task 13)

- Karnov, Norstedts, Notisum, Thomson Reuters, Wolters Kluwer, CUBE, Regology: subscription,
  no published price, programmatic access not verified, not self-hosted.
- No official question-answering tool for EU or Swedish AML law found.
- The free official and non-profit sources above cover the texts.

### Applies to every candidate

**Checking citations after generation (task 05).**
- No measured checker for "in force on date X" exists; an existence check against current text
  passes a real provision of the wrong date.
- Quote matching has no measured detection rate; it misses "may" turned into "must".
- Entailment models agree with humans 78-85% in English; none is evaluated on Swedish or EU law;
  two thirds of their misses are fine details such as numbers and dates.
- Anthropic's citation feature guarantees valid pointers, not support, cannot be combined with
  structured outputs, and is not local.
- Commercial legal tools with linked citations still hallucinated 17-33% on US law.

**Running the answering model locally (task 12).**
- Belgian law with article citations: best hosted model 4.2 of 5, best open models 3.7-3.9;
  a 27B open model reaches about 3.7.
- Swedish general tasks (EuroEval, 2026-10-10): best hosted rank score 1.20, best open
  Qwen3.6-27B 1.54 (Apache-2.0), gemma-4-31B 1.60.
- Hardware for the 27-31B models was not measured. Serving: vLLM (Apache-2.0), llama.cpp and
  Ollama (MIT).

## 3. Three ways to build it

| | A. Catalogue only | B. Versioned hybrid index, catalogue as a view | C. B plus a cross-reference layer |
|---|---|---|---|
| What it is | S1: a hand-kept table of about 50 provisions with text, validity dates and what each is a ground for | S6 base data (article-level units, one row per version with valid-from and valid-to), keyword and embedding search with a hard date filter (S4); the catalogue is a tagged subset of the same rows | B, plus reference edges parsed by rules from the text and used to pull in cited articles and definitions |
| Narrative citations | Yes | Yes | Yes |
| Wider regulatory questions | No | Yes | Yes |
| Past dates | Yes, by hand | Yes; the only design with a measured result | Yes |
| Runs locally | Yes | Yes | Yes |
| Build effort | Days | One to two weeks (orchestrator's estimate) | B plus a reference parser for EU and Swedish citation styles |
| Evidence | None measured | 98.3% and 86.96% on French and German law | +1 to +4.6 points Recall@10 on Korean law |
| Main risk | Incomplete list; scope 1 not met | Swedish retrieval quality unmeasured | Parser effort for a small gain |

Not offered as builds: S3 and S5 (a model call or many per query), S7 (no date semantics, no
article citations found), S9 (queries leave the machine), S10 (not self-hosted, no prices), and
model-extracted graphs (cost, speed, small gain).

## 4. Recommendation (orchestrator's)

**Decision by the user (2026-10-18):** build B; extend to C later only if needed. Part B (the
hands-on comparison) goes ahead. The answering model must run locally at some point, but test
data is neither confidential nor personal, so a hosted model may be used while testing.

**Build B.** It is the only design with measured date-correct retrieval, it meets every
confirmed scope point, and A is contained in it: the catalogue becomes a flag on rows of the
same table, so the narrative path can be restricted to a closed set while a person's questions
search everything.

Within B:

- **Base data:** EU acts from Cellar by dated CELEX number, parsed from Formex to article and
  paragraph; Swedish statutes and FFFS from lagen.nu's bulk download or API, with in-force dates
  cross-checked against the official amendment register as round 3 did; decisions, the bill and
  reports stay as page-marked text.
- **Store:** LanceDB first, because fusion and filter-before-search are built in and nothing has
  to be run as a server; DuckDB as the fallback if Swedish keyword matching needs a stemmer. At
  this size any of the five works; no independent measurement separates them.
- **Embeddings:** compare Qwen3-Embedding-4B and bge-m3 on our own questions. The first leads on
  legal text, the second on Swedish, and nobody has measured either on Swedish law.
- **Checks after generation, all deterministic:** the cited unit exists; its validity interval
  contains the alert's date; the quoted words are in it. This is the "right version" check that
  no published checker provides. An entailment model is left out until one is shown to work on
  Swedish.
- **Leave C for later.** Store the parsed references if the parser is cheap for EU text, but
  decide on using them from part B's numbers.
- **Answering model:** the demo's narratives run on synthetic alerts, so no confidential data
  reaches a hosted model there. The local-model requirement bites only for a person's free-text
  questions; a 27-31B open model is the candidate, at a measured quality gap and with hardware
  still to be checked.

## 5. What part B should settle

- Retrieval of the right provision and the right version on Swedish and English questions, for
  two embedding models and keyword search alone.
- Whether the closed catalogue changes citation accuracy for narratives.
- Whether parsed references add anything over B.
- Time per query on the developer's machine.

### Part B results (2026-10-18)

Run in `partb/`; details in `partb/results.md`. On 32 questions over 1,678 versioned units, all
local: Qwen3-Embedding-4B in hybrid with a hard date filter, binding texts ranked separately from
decisions and the bill, found the right provision in force on the date for 27 questions, 22 at
the top; bge-m3 found 27 and 19. Query time about 60 ms. Main weakness: English questions about
Swedish-only provisions; fix to test is an English gloss per Swedish unit.

## 6. Not known after this round

- Any measurement on Swedish legal text.
- Memory and disk needs of the stores; hardware for a local 27-31B model.
- Whether lagen.nu's version text equals the official text (round 3 found one omitted amendment).
- Reuse terms of Cellar data in practice (Decision 2011/833/EU was not opened in this round;
  round 3 task 19 recorded it).
- Maintenance burden of the self-hosted applications.
- Prices and interfaces of commercial products.

## 7. Reliability of the findings

- Task 14 re-checked 28 findings: 27 quotes found at the source, 17 fully confirmed, 11 with
  reservations (`tasks/14/summary.md`). One finding must not be used: task 04 line 15, on other
  legislation MCP servers, whose quote is not in the cited page.
- Figures here that carry a reservation: the PwC tree-building cost (the paper's own tables
  disagree, so no cost is quoted above); "peer-reviewed" for the German statute study.
- Tiers across all findings: 83 source repositories, 56 preprints, 56 vendor documentation,
  48 academic, 16 secondary, 15 official. 37 findings are low confidence, mostly fetch summaries.
- Tasks 04, 05, 06, 09, 11, 13 ended with the budget exhausted. Task 11 was relaunched once and
  is still README-level. Task 09 reported files it had not written and was sent back to write
  them. `summary.md` for tasks 05 and 14 was written by the orchestrator from the agent's report.
