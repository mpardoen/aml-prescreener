# Task 10 summary: agent with file tools vs index retrieval

No study found that tests an agent with grep/read/list tools against index retrieval on EU or Swedish law, standards, or similar long reference text. Closest results:

Peer-reviewed / conference
- ICAIL 2026 (arXiv v2 25 Sep 2026), German statutes, 312 version-dependent questions: LLM picks paragraphs from the statute's table of contents (RAG-ToC) vs embedding kNN k=6, both with as-of-date version filter. Both far above no retrieval; ToC vs kNN not significantly different. Not a multi-step tool agent. No tokens/time.
- ACL 2026, Korean fire-safety statutes (4,467 docs), index only: Recall@10 BM25 23.4 vs dense 48.7-53.8. Lexical weak on lay-worded questions.

Preprints
- Sen et al., PwC, 14 May 2026: LongMemEval (chat memory), 116 questions; grep beat vector in 8 of 10 harness/model pairs with a custom harness (Opus 4.6 93.1 vs 83.6), but result is harness-dependent.
- Tamang et al., 7 Aug 2026: one 780-page financial report, 51 questions: lexical+outline+span-read agent 58.8%, BM25 51.0% (not distinguishable), dense 15.7%. Agent used 58-78k input tokens vs 6.7-8.2k; 31.4 s vs 12.7 s; $0.058 vs $0.023 per question.
- Li et al., 3 May 2026 (DCI): web corpus ~100K docs, grep agent 80.0% vs 69.0% embedding tool; accuracy falls 13.6 points at 200K docs, with tool calls 38.5 to 86.9.
- AWS, 19 Dec 2025: shell grep agent reaches ~91% of RAG answer correctness on small PDF sets.

Vendor
- LlamaIndex 13 Jan 2026 (5 questions): RAG 7.36 s vs agent 11.17 s; agent judged better.
- Cursor 6 Nov 2025: grep plus semantic index beats grep alone (+12.5%), code.
- PageIndex 98.7% FinanceBench: maker claim only.

## Not found
- Any measurement on EU/Swedish legal text, on Swedish language, or on 2M-token / few-hundred-document corpora.
- Tokens and time per question for legal tasks (only Tamang et al.).
- Comparisons of past-date (point-in-time) correctness for tool agents vs index; only the ICAIL study handles versions.

## Open questions
- Whether ICAIL ToC-style navigation holds with multi-step tools.
- Token/time numbers in DCI and AWS papers were not extracted.
