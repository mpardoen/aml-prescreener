# Task 11: representing a legal text's state at a date

## Answer (status: budget_exhausted)
- **Akoma Ntoso / LegalDocML (OASIS):** versions are FRBR expressions; versioned fragments carry a `period` attribute pointing to a `temporalGroup` of `timeInterval`s, so content is tagged "in force, in efficacy, or in any other type of interval". Part 1 s.5.7 (via fetch summary) describes `lifecycle` events and `@start/@end/@startEfficacy/@endEfficacy`.
- **legislation.gov.uk (CLML):** dated URIs (`/YYYY-MM-DD`), `/enacted`, `/prospective`; per-provision `Status` (Prospective/Repealed/Discarded) at the requested date, `Match="false"` for sections not valid on that date, `RestrictStartDate/EndDate/Extent`.
- **ELI / schema.org:** `eli:in_force` (in force / not / partially) and `eli:date_applicability`, explicitly "distinct from the date of entry into force".
- **Sweden, Riksdagen open data:** no dedicated amended/repealed/in-force fields; consolidated current text only, status in text ("t.o.m. SFS 2026:1631", "/Träder i kraft I:2026-12-01/").
- **Research on QA/RAG:** 2026 preprints (French tax benchmark, German statutory QA) report static current-version RAG fails on date-specific questions and multi-version indexes with date filtering fix most of it. De Martim (2025) argues AKN/ELI leave point-in-time states as separate consolidated documents. All preprints, abstract-level only.
- **Open tools:** LEOS (EUPL, AKN4EU), Indigo (Laws.Africa); neither's point-in-time handling verified.

## Not found
- ELI ontology's own definitions (fetch returned index only); EUR-Lex consolidation legal-effect wording (pages returned empty).
- Palmirani & Brighi 2006 primary text; Indigo/LEOS versioning API detail; Swedish historical-version availability.
- Any published implementation notes on QA systems over AKN.

## Open questions
- ICML listing and arXiv v1 of 2608.09393 report different figures (35 q/~83% vs 209 q/98.3%); unresolved.
- Does Riksdagen or Regeringskansliet expose prior versions of an SFS text?
- Fetch tool returns summarizer output, so quotes are medium confidence and need verification against the source.
