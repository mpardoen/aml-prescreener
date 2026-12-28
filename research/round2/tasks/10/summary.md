# Task 10: machine-readable access to legal sources (status: budget_exhausted)

**EUR-Lex (best case).** The Publications Office Cellar works without a key from a script (tested 2026-10-13). SPARQL at `publications.europa.eu/webapi/rdf/sparql` returns JSON/CSV. Every dated consolidated version has its own CELEX id (`02015L0849-20180709`, ...), and all five versions of Directive 2015/849 were enumerable, so point-in-time retrieval is possible. Content negotiation on the Cellar URI returned XHTML and Formex 4 (zip). Consolidated text carries a disclaimer: no legal effect, only the OJ is authentic. The EUR-Lex website itself blocks scripts (WAF challenge), so use Cellar, not page scraping. Alerts: RSS/e-mail via My EUR-Lex (snippet only). Reuse: Decision 2011/833/EU Art. 4 (Commission documents; EUR-Lex's own notice unopened).

**Swedish statutes.** Riksdagen open data (`data.riksdagen.se/dokumentlista`, `/dokument/sfs-YYYY-NNN.text|.html`) gives JSON listings and current consolidated text (Lag 2017:630 "t.o.m. SFS 2026:1075", with future "Upphör att gälla" markers). Only the current state was seen; no dated history. Free use, attribute Riksdagen. svenskforfattningssamling.se is authentic (from 2018-04-01), e-mail notices, no API seen.

**FI.** FFFS as PDFs in a searchable database; open data page lists csv/xlsx/xml registers, no API; free reuse, cite "FI och datum". No FFFS consolidation feed found.

**EBA.** Reproduction authorised with acknowledgement; news RSS. **AMLA.** Non-commercial reuse with attribution, commercial needs written permission. **FATF.** Not verified (403).

## Not found
- Dated historical versions of Swedish statutes in any machine-readable service.
- FI RSS/API; FFFS consolidated texts; FI decisions (beslut) feed.
- Riksdagen propositioner/SOU doktyp tests; bulk dataset formats.
- lagen.nu terms; EUR-Lex legal notice text; FATF publication terms; EBA Single Rulebook API; AMLA publication feeds.

## Open questions
- Does Riksdagen keep older consolidated states? Is SFS amendment chain enough to rebuild them?
- Is 2011/833 the operative licence for OJ texts in Cellar?
