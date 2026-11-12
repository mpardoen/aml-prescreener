# Task 04 summary (status: budget_exhausted)

Live-access interfaces found, all opened and tested 2026-10-14:

EU: cyanheads/eur-lex-mcp-server (community, Apache-2.0, v0.18.2 of 2026-10-07, created 2026-06-05, 8 stars). Wraps Publications Office CELLAR SPARQL and the celex content-negotiation endpoint. Returns metadata, full text (HTML/Markdown/Formex) in 24 languages, outline and per-article selection, relations graph, consolidated-version pointers (is_superseded, resolve current_consolidated). No as-of-date parameter documented. Title-only keyword search ("no body search"); SPARQL capped at 100 rows, 60 s limit; WAF "content_challenge" error exists. Runs locally over stdio; a third-party hosted instance also exists. No independent evaluation found.

Sweden: (1) data.riksdagen.se open API: free, attribution to Sveriges riksdag; returns the current consolidated SFS text only ("Ändrad: t.o.m. SFS 2026:1075"), with in-text future markers such as "/Upphör att gälla U:2026-11-20/". No rate limit documented. (2) se-eli-mcp (Apache-2.0, v0.3.3, 2026-08-24, 0 stars) wraps it: whole-act text, no as-of-date, local audit log. (3) Riksdag-Regering-MCP (v2.2.1, 2025-11-23): parliament/government documents; MIT claimed in README, GitHub licence field empty. (4) lagen.nu: keyless REST API, bulk NDJSON dumps (~4.5 GB), remote MCP at https://lagen.nu/mcp. It is the only source found with paragraph-level retrieval and dated versions (document/versions with ikraft dates; document/diff). Corpus includes SFS, Swedish-language EU acts (incl. 2015/849, 2024/1624, 2024/1620), FFFS and other authority regulations (14,811), preparatory works. Text is not copyright; no rate limit stated.

Supervisory publications: no official API or feed found for Finansinspektionen; lagen.nu carries FFFS regulations. Decisions, reports, draft guidelines not checked.

## Not found
- Publications Office rate limits / reuse licence text (searched once; not opened).
- Any documented evaluation of live-source legal QA versus local copy.
- as-of-date parameter in any EU MCP.
- lagen.nu uptime/rate limits; GitHub repos staffanm/sfs and staffanm/eurlex (HTTP 404).
- EBA, AMLA, FATF programmatic feeds.

## Open questions
- Does Cellar expose dated consolidated versions usable for past dates?
- Is lagen.nu version text identical to official SFS?
