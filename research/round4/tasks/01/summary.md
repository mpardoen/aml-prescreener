# Task 01 summary: curated/closed sets of legal provisions for LLM citation

**Answer.** I found no document that evaluates the exact design asked about (an LLM limited to a pre-approved provision list, with measured citation accuracy). The nearest evidence:

- **Closed-set article prediction (academic, authors' own benchmark).** AALawyer (ACL 2026) treats Chinese criminal-law articles as a finite identifier set; hard logit masking and soft training-based constraint gave identical F1 89.65. Fixed set, 7B finetuned model, no amendment or date handling in the text read.
- **Evidence-bounded citation in AML triage (preprint, synthetic data).** The LLM may cite only retrieved policy IDs; citation validity was 0.62 LLM-only, 0.96 RAG, 0.98 full system. The cited items are institution policy snippets written by the authors, not statutes, and "valid" means only that the ID exists in the bundle.
- **Post-hoc existence check.** Alrajeh (2026) proposes resolving every cited article against the official text. Closed-book accuracy on the GDPR was 94-100% against 60-77% fabrication on a thin-coverage law, with 91% of fabrications asserted at confidence >= 0.8. The guardrail was proposed, not tested.
- **Obligation registers.** Only secondary or vendor material was found (one row per obligation: official citation, statement, owner, control, review date). No measured citation accuracy.

**Keeping current and dating.** FiscalQA Pro (French tax code, 32,436 article versions): static current-version RAG found the date-applicable version 0% of the time; a multi-version, date-conditioned index reached 98.3% strict. This is the authors' own workshop benchmark, not independently replicated. A position paper (2606.09724) says maintaining such structures needs legal expertise and scales with coverage.

**Failure modes documented.**
- The list is incomplete: a sparse reference set flagged 54 of 54 real articles as hallucinated (Ovcharov, v2).
- Existence checks cannot tell fabrication from repeal from a missing entry.
- A real but wrong or inapplicable provision passes the check (adjacency confusion; "misgrounded" and "inapplicable authority" in Magesh et al., 17-33% for curated-corpus RAG products).
- Statute versus implementing regulation confusion.
- Citation suppression for overruled authority.

## Not found
- Any measurement of an LLM restricted to a curated provision list on EU or Swedish law.
- Any source on Swedish legal LLM citation accuracy.
- Primary regulator guidance on obligation registers (only ISO 37301 secondary summaries).
- Any study of whitelist maintenance cost or update lag.
- Constrained decoding applied to legal citations with accuracy numbers.

## Open questions
- Does a closed list cut wrong-but-existing citations, or only invented ones?
- How should the list be versioned for past dates?
