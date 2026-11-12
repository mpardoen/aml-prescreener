# Research round 4: other solutions for the legal knowledge base

**Status: desk research complete (2026-10-14). User chose design B on 2026-10-18 (C later if needed); part B running in `partb/`.**

Round 2 (`../round2/knowledge-base-options.md`) compared five designs and recommended a versioned
file tree searched by an agent, with a SQLite index only if evaluation demands it. This round
widens the field before one is picked.

## What has changed since round 2

- The corpus now exists: 39 documents in `../round3/corpus/`, roughly 1.7 million tokens.
- Past versions are solved in principle: EU texts from Cellar by dated CELEX id, Swedish statutes
  from lagen.nu cross-checked against the official amendment register, FFFS 2017:11 by hand
  (round 3 task 18).
- The date split is concrete: lagen (2017:630) until 2027-07-09, the AMLR from 2027-07-10.
- The main consumer is known: the triage tool attaches a "regulatory ground" to an alert
  narrative. Round 3 found that the provisions involved are few: about a dozen AMLR articles,
  four or five sections of the Swedish act, six paragraphs of the AMLA draft, and a handful of
  decisions (`../round3/alert-handling-requirements.md`).

The last point matters most. Round 2 treated the problem as open question answering over a few
hundred documents. For the demo it may be closer to choosing among fifty known provisions.

## Candidate solutions

Pros and cons below are provisional: they come from rounds 2 and 3 where a source is named, and
otherwise from the orchestrator's own reasoning, which this round is meant to test.

| | Solution | For | Against | Known evidence | Tasks |
|---|---|---|---|---|---|
| S1 | **Curated provision catalogue.** A hand-built, versioned table of provisions (text, validity dates, what each is a ground for). The model may cite only from it | Citations cannot be invented; date is a column; small enough to review by hand; fits the narrative use | Does not answer open questions; someone must maintain the mapping when law changes; coverage limited to what was foreseen | None gathered yet | 01 |
| ~~S2~~ | **Excluded by the user.** Whole texts in context. Load the core texts valid on the alert's date (AMLR, the Swedish act, the draft guideline) and cache them | No index; nothing to drift; model sees cross-references in place | Core set must stay under the context limit; cost per call; citation precision in long context unmeasured for law | Anthropic advises skipping retrieval below about 200k tokens; the AMLR alone is about 105k (round 2 task 14; round 3 corpus) | none |
| S3 | **Versioned file tree with agent search** (round 2 option A) | Smallest build; date is a file filter; easy to inspect | Tokens and latency; relies on agent navigation across documents | Grep-style search beat vector retrieval on one non-legal benchmark; Cursor measured the opposite (round 2 task 14) | 10 |
| S4 | **Hybrid index with date filter** (round 2 option B, widened to other embedded stores and to embedding choice) | Best measured retrieval on one regulatory set (R@10 0.833 against 0.761 keyword); hard date filter lifted correct outcome from 24% to 87% in a German study | Index to build and keep in step; Swedish embedding quality unknown | Round 2 tasks 11, 12 | 02, 06, 07 |
| S5 | **Structure-navigating retrieval.** The model walks the table of contents to the article | Matches how statutes are organised; no embeddings | Model calls per query; little independent evidence | One German study found table-of-contents selection no different from embeddings (round 2 task 12) | 03 |
| S6 | **Reclassified by the user as the base data set, not a competing solution.** **Structured legal data with explicit cross-references and time.** Article-level units from Formex or Akoma Ntoso, references parsed not model-extracted, validity as data | Follows definitions and references reliably; versions native for EU law | Parsing work; Swedish sources are less structured; small gain measured so far | Citation-graph expansion added 2.7 points of recall; implicit references were 68% of missed links (round 2 task 12) | 08, 09 |
| S7 | **Off-the-shelf self-hosted retrieval application** | Little code; interface included | Date-as-of filtering and article-level citations may not be supported; another system to run | None gathered yet | 11 |
| ~~S8~~ | **Excluded: not self-hosted.** Managed retrieval service | Nothing to operate | Not self-hosted; control over splitting and date filtering unknown; recurring cost | None gathered yet | none |
| S9 | **Live official sources through an interface** (for example Cellar queried at question time) | Always current; versions for EU law come from the source | No Swedish past versions officially; depends on outside availability; draft guidelines and decisions are PDFs | Cellar works without a key; the EUR-Lex website blocks scripts (round 2 task 10) | 04 |
| S10 | **Existing product or dataset** (round 2 option E, widened) | Maintained by others | Price and coverage unknown; Swedish regulatory scope doubtful | Commercial legal tools hallucinate 17-33% on US case law (round 2 task 15) | 13 |

Task 05 (verifying citations after generation) applies to every candidate.

Not carried forward: the Obsidian vault as retrieval substrate and model-extracted knowledge
graphs. Round 2 found no support for either. Say so if you want them back in.

## Working hypothesis after the user's scoping (to be tested)

**S4 on top of the S6 base data:** article-level units with validity dates and explicit
cross-references, indexed for keyword and embedding search with a hard date filter, embeddings
computed locally. Whether a graph layer adds enough to justify itself is what task 02 is for.
A curated catalogue (S1) may still sit in front of it for the narrative's citations.

## Scope as confirmed (2026-10-14)

1. **Purpose:** legal grounds for alert narratives first, but the base will need additional
   regulatory information, so it must also answer wider questions.
2. **Self-hosted:** yes. A user may put customer details and financial information in a question.
   Managed retrieval services (S8) are out. The same reasoning reaches the answering model, so
   task 12 now asks what can run locally; drop it if the model question is to be handled later.
3. **Hands-on comparison (part B):** wanted, with guidance; see "Part B" below.
4. **Candidates:** S2 (whole texts in context) is excluded. S6 is not a competing solution but the
   base data set from which the data model is built; tasks 08 and 09 now serve that purpose. The
   solution has to be efficient per query (embeddings, graphs). S4 is the leading candidate; task
   02 now covers graph retrieval combined with embeddings, including model-extracted graphs, which
   round 2 had set aside. S10 is investigated.
5. **Concurrency:** up to three agents.

Still investigated as comparisons: S1 (it fits the narrative use), S3 and S5 (as baselines for
what an index buys), S7 and S9.

## Part B: hands-on comparison, and how it works without knowing Swedish law

Proposed after the desk research, on the two or three shortlisted designs.

- The orchestrator writes about 30 questions with their answers from material already verified
  in rounds 2 and 3: each answer is a provision with a quote that an agent found and a second
  agent re-checked. No legal judgement by the user is needed to build the set.
- About a third of the questions have an answer that depends on the date: before and after
  2027-07-10 (Swedish act against AMLR), and before and after 2023-01-01 (4 kap. 9 § PML).
- Each question is stored with an English translation of the Swedish provision, so the set can
  be read without Swedish.
- Scoring is mechanical: was the right provision retrieved, was it the version in force on the
  date, how long did it take, what did it cost. No model acts as judge.
- What the user is asked to do: read ten of the thirty questions for whether they are the kind
  of question the tool will face, and say which are missing.
- Limit: the set tests retrieval of provisions that rounds 2 and 3 happened to cover. It cannot
  show how a design copes with areas of law nobody has looked at yet.

## Plan

14 tasks in `outline.yaml`: waves 1-3 are 13 research tasks, wave 4 re-checks a 10% sample.
Round 3 averaged about 5 points of the 5-hour limit per web task, so expect about 70% of one
window, with up to three agents at once. Every question gets the common constraint from `outline.yaml` appended.

`brief.md` is round 3's with two changes: the purpose line now says we are choosing how to store
and query the base, and a rule for software and services (record version, licence, release date
and price from the maker's own pages; a maker's capability statement is a claim until measured
independently).

## After the agents

The orchestrator writes `solutions.md`: one section per candidate with what is documented,
measured results by tier, cost and maintenance, and what is not known; then a comparison table
and a recommendation. If part B runs, its scores go in a separate section.

To launch once the scope is confirmed, say: "run research round 4".
