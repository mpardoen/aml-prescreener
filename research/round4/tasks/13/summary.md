# Task 13 summary (budget used: 30 of 30; status budget_exhausted)

Answer, from sources actually opened and tested on 2026-10-14:

- **EU Publications Office Cellar (official, free, keyless).** Consolidated EU legislation by CELEX plus date suffix, fetched with `http://publications.europa.eu/resource/celex/02015L0849-20180709` (Accept: application/xhtml+xml, Accept-Language en or sv). Directive 2015/849 has consolidated versions 20150605, 20180709, 20210630, 20240709, 20241230 (listed via SPARQL at https://publications.europa.eu/webapi/rdf/sparql). Past versions yes; 24 languages (en and sv tested). Texts carry a no-legal-effect disclaimer. Licence/reuse terms not opened (EUR-Lex page blocked scripted fetch); price: free.
- **Riksdagen open data (official, free, keyless).** Consolidated Swedish SFS in text/html/json, keyword search via /dokumentlista; also propositions (some types from 1961). Current text only seen (Lag 2017:630 "t.o.m. SFS 2026:1075", with forward-dated "Upphör att gälla" markers); no older-version retrieval tested. Licence: "fritt utan avgifter eller licenser", attribution required.
- **lagen.nu (non-profit, third party).** API /api/v1, OpenAPI, ~4.5 GB NDJSON bulk dump, MCP interface, earlier versions via /document/versions and /diff; free. Read via fetch summary only (confidence medium).
- **FI FFFS register (official).** PDFs with amendment lists; no API or consolidated text seen.
- **Commercial (Karnov/Lexino, Norstedts, Notisum; Thomson Reuters, Wolters Kluwer, CUBE, Regology):** subscription; price not published/not found; API/coverage not verified.
- **MultiEURLEX:** 23-language classification dataset, snapshot, licence stated inconsistently.
- Community tools exist (R package eurlex; eurlex MCP server; swelex; se-eli-mcp) - not opened/verified beyond README.

## Not found
- Official EUR-Lex reuse licence text (fetch blocked, HTTP 202).
- Pricing of any commercial product; vendor API availability.
- EBA Single Rulebook Q&A/ISRB programmatic access (search showed none; unverified).
- Any official EU/Swedish question-answering tool for AML law (Publio chat widget exists, scope unknown).
- Riksdagen/lagen.nu retrieval of historical Swedish consolidated versions (lagen.nu claims it).
- AMLA tools; FFFS via API.

## Open questions
- Does lagen.nu cover the FFFS AML regulations (2017:11) with versions?
- Can Riksdagen supply past SFS versions?
