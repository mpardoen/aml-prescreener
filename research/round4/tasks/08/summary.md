# Task 08 summary

**EU side.** Cellar (publications.europa.eu) is the working source. Verified by me on 2026-10-14: (a) each dated consolidated version has its own CELEX (e.g. Directive 2015/849: 02015L0849-20150605, -20180709, -20210630, -20240709, -20241230), listed through the public SPARQL endpoint, so past-date text exists; (b) Formex 4 zip via `Accept: application/zip;mtype=fmx4` gives `<ARTICLE IDENTIFIER="020">`, `<PARAG IDENTIFIER="020.001">`, ELI in `<NO.ELI>`, ISO dates; (c) consolidated XHTML is a conversion from Formex. In both, references between articles ("Article 33", "paragraph 1") are plain text; only references to other acts' Official Journal coordinates are tagged (`REF.DOC.OJ`). Explicit internal cross-references therefore need a rule-based parser. LegalViz.EU (GPL-3.0, Maastricht) parses Formex to JSON including cross-references; no release tag shown, point-in-time not documented. No Akoma Ntoso converter or EU AKN output found.

**Swedish side.** data.riksdagen.se serves each SFS act as one consolidated document (.text/.html/.json) with "Ändrad: t.o.m. SFS 2026:1075"; no section-level units; future validity as inline markers "/Träder i kraft I:2026-11-20/" and "/Upphör att gälla U:2026-11-20/" (checked in 2017:630 2 kap. 2 §). Cross-references are plain text. No past-version endpoint found. Wrappers: se-eli-mcp (Apache-2.0), swelex (R, MIT, 0.1.0, 2026-08-07); neither documents section units or ikraft.

**Evidence on explicit references.** Only one directly relevant measurement: SAR on Korean fire-safety statutes (hyperlink plus regex graph), Recall@10 48.70 to 53.26 (Qwen3-Emb) and 53.77 to 54.70 (BGE-M3); authors' own benchmark. LEGO's headline gain is mostly not from the graph (plain dense already 68.36 Recall@8). SAT-Graph RAG (temporal) has no measurements.

## Not found
Akoma Ntoso converter for EU or Swedish law; Formex licence text and EUR-Lex legal notice (fetch returned empty); Riksdag full terms; any measured result on EU or Swedish law; any measured result on date-correct retrieval; LegalViz release date.

## Open questions
Does rkrattsbaser/SFSR give past Swedish versions? Licence of Cellar data in practice (Decision 2011/833/EU not opened).
