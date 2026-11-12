# Implementation plan

Written 2026-11-12 after a project review (`docs/history.md`, entry of that date). This file is
the work list for coding agents. Each task is self-contained: read "Rules for agents" and the
task, not the whole file.

Demo audience (user decision, 2026-11-12): **an AML manager at a bank, possibly with a technical
colleague.** The manager must be able to follow the demo without reading code; the technical
person must be able to check how the numbers were made.

## Rules for agents

1. **One task per session.** Set its status in the table below to `in progress` when you start
   and `done` when its acceptance checks pass. If you stop early, write what is left under the task.
2. **Log it.** Append a dated entry to `docs/history.md` for every task finished or decision made
   (format in `CLAUDE.local.md`).
3. **Do not commit or push unless the task says so or the user asks.** Work on a branch, never on
   `main`.
4. **Paid model calls need a task that says they are approved.** Always do the `--dry-run` first.
   The API key is in the OS keyring (`analyzer/config.py`); never write it to a file or print it.
5. **The analyzer may only read data through `datagen/loader.py`.** Evaluation files
   (`ground_truth.csv`, `showcase.csv`, `facts.csv`, `segments.csv`) are for scoring code only.
6. **Frozen until task B5 is done:** `analyzer/draft.py` (draft-v4), `analyzer/evidence.py`
   (evidence-v2), `analyzer/claims.py` (claims-v2), `analyzer/legal.py` questions and the 5/3
   source counts, and the gold citations. Do not change them to improve a number. Changes to them
   belong to phase G.
7. **The analyzer never closes or decides an alert** (user decision 2026-10-20). No wording in
   prompts, views or documents may say otherwise.
8. **A changed measuring tool gets a version and a test.** When the scorer or extractor changes,
   rescore the earlier runs and report old and new figures side by side.
9. Use the project interpreter `.venv/Scripts/python` (on Linux `.venv/bin/python`). The user
   works on three machines; do not hard-code Windows paths.
10. Stop and ask the user when a task lists an open decision, or when an acceptance check fails
    for a reason the task does not cover.

## Status

| Id | Task | Depends on | Paid calls | Status |
|---|---|---|---|---|
| A1 | Commit pending work, clean `.gitignore` | - | no | done 2026-11-12 (`research/` stays untracked until A2) |
| A2 | Put `research/` in git | A1 | no | done 2026-11-12 |
| A3 | Move the legal index build to `legal/` | A2 | no | done 2026-11-12 (not committed): (a) passes; (b) differs; user decided to use the rebuilt index as the reference |
| A4 | Setup on any machine | A3 | no | written 2026-11-12; waiting for the Linux run by the user (see task) |
| A5 | Record the GO decision, fix the demo proposal | - | no | done 2026-11-12 (not committed): diff accepted by the user |
| B1 | `run.py`: whole queues, repeats, resume | A1 | no | done 2026-11-12 (not committed) |
| B2 | Write the evaluation protocol before the run | - | no | written 2026-11-12 (`docs/eval-protocol.md`), waiting for the user to read it; commit before B4 |
| B3 | Ranking and multi-run scoring | B1, B2 | no | done 2026-11-12 (not committed) |
| B4 | Full-queue run, 50 alerts x 3 | B1-B3 | **yes, approved** | done 2026-11-12: 150 drafts, 0 errors; results in `docs/results/full-v1/` |
| B5 | Results write-up and failure list | B4 | no | written 2026-11-12 (`docs/results/full-v1/README.md`), waiting for the user to read it; freeze stays until then |
| C1 | Audit of contradicted and uncheckable claims | B4 | no | todo |
| C2 | Scorer and extractor fixes, with tests | C1 | small, approved with B4 | todo |
| D1 | Demo script | B5 | no | todo |
| D2 | Demo view generated from a run | D1 | no | todo |
| D3 | Briefing note for the AML manager | B5 | no | todo |
| E1 | Research: local model candidates | - | subagents | done 2026-11-12: `research/round5/local-models.md` (shortlist for 12 GB: `gemma4:12b`, `qwen3.5:9b`; E2 must check `prompt_eval_count` against silent truncation and set the context size explicitly) |
| E2 | Local backend for the drafter | E1, B5 | no | todo |
| E3 | Local-model trial | E2 | extractor only | todo |
| F1 | Held-out dataset from a second seed | B5 | **ask first** | todo |
| F2 | Human reviewer labels | D2 | no | todo |
| R1 | Research: status of the 2027 switch in Swedish law | - | subagents | done 2026-11-12: `research/round5/switch-2027.md` (assumption partly holds; follow-up in phase G "Queue 2 coverage" and D3) |
| G | Drafter improvements (backlog) | B5, C2 | ask first | blocked |

Suggested order: A1, A5, B2 (parallel) -> A2, A3, B1 -> B3 -> B4 -> B5, C1 -> C2, D1 -> D2, D3 ->
E1-E3 -> F1, F2 -> G. E1 and R1 are desk research and can run at any time.

## What the review found (background for all tasks)

- The analyzer has only run on the 11 queued showcases. The other 39 queue alerts have never been
  drafted, so ranking, the demo's first number, is unmeasured. Baselines: B0 AUC 0.713 (queue 1) /
  0.972 (queue 2), B1 0.661 / 0.778, each 3 of 9 crimes in the pooled top decile.
- The showcases were both tuning set and test set (prompts v1-v5, gold v1.1-v1.3).
- Results move between identical runs: S06 (legitimate) was escalated in 6 of 11 runs with risk
  55-80; S08 flips between explained and kyc_review; required citations vary by about 3.
- Risk scores come in steps of 5; crimes get 70-88, so ties will matter in a 50-alert ranking.
- Of 20 contradicted claims in runs v6a/v6b, most look like extractor or scorer artefacts, not
  drafter errors (judged from the report quotes, not yet checked against the data). The 12-15%
  uncheckable claims have not been looked at.
- Uncommitted: dataset v1.3, gold changes, document corrections of 13 October, all of `research/`.
- The legal index lives under `research/round4/partb/data/` and exists on one machine only.
- No demo view, no local-model trial, no human labels; the GO decision is not written down.

---

## Phase A: repository

### A1. Commit pending work, clean `.gitignore`
Branch `dataset-v1`. Commit, in separate commits:
1. Dataset v1.3: `data/synthetic/v1.3/`, `datagen/citations.py`, `datagen/config.py`,
   `datagen/gold_citations.json`, `datagen/loader.py`, `datagen/scoring.py`, `analyzer/config.py`.
2. Documents: `docs/` (all modified and new files, this plan included), and the staged deletion of
   `CLAUDE.md` (its content moved to the untracked `CLAUDE.local.md`).
3. `.gitignore`: remove the Java, Maven and Gradle blocks (there is no Java here); keep the rest.

User decision (2026-11-12): do not commit the three untracked third-party PDFs in
`aml_eu_sweden_transaction_monitoring/raw/`; add them to `.gitignore`. Commit
`swedbank_fi_decision_translation.md` with a first line saying it is the 2025 Security Protection
Act decision, not an AML case.

Acceptance: `git status` is clean; `.venv/Scripts/python
datagen/build.py --check-repro` passes; `.venv/Scripts/python analyzer/test_offline.py` passes.

### A2. Put `research/` in git (user decision 2026-11-12: yes)
`research/` is 640 MB; almost all of it is downloads and built data.
- Add `research/.gitignore`: ignore `**/corpus/raw/`, `**/tasks/*/dl/`, `*.pdf`, `*.bin`, `*.npy`,
  `__pycache__/`, `.venv/`; `round4/partb/.gitignore` already ignores `raw/`, `data/`, `.venv/`.
- Before committing, list what would be added (`git add -n research`) and its total size. Target:
  under 20 MB, text only (md, yaml, json, jsonl, py, html, txt). If corpus text files needed to
  rebuild the index are large, keep them out and cover them in the manifest below.
- Write `research/SOURCES.md`: one row per downloaded source file that is not committed: path,
  title, URL it came from (from the task checkpoint files and `fetch.py`), SHA-256, date fetched.
  This is what lets another machine fetch the same corpus.
- Check that no file contains a credential (the `round3-keys/` and `round4-keys/` folders hold
  sampling keys for the quote re-checks, not secrets; keep them).

Acceptance: fresh clone size grows by less than 20 MB; every ignored source file has a row in
`SOURCES.md`; one commit.

### A3. Move the legal index build to `legal/`
The analyzer depends on an index built by research scripts. Make it a tracked, rebuildable part
of the project.
- New top-level `legal/`: copy from `research/round4/partb/` the files `fetch.py`,
  `build_units.py`, `index.py`, `catalogue.json`, `questions.jsonl`, `evaluate.py`, `lanes.py`,
  and a `README.md` with the "Simplifications to know about" section kept word for word. Leave the
  originals in place as the research record, with a note pointing to `legal/`.
- Paths: sources from `LEGAL_CORPUS` (default: the round-3 corpus path), output to `legal/data/`
  (ignored). `analyzer/config.py` `LEGAL_INDEX` default becomes `legal/data/lancedb`.
- `index.py` may drop the bge-m3 embeddings (the weaker arm); `evaluate.py` then only runs the Qwen
  arms. Keep the option behind a flag.
- `legal/requirements.txt` pinned to the versions in `analyzer/requirements.txt`.
- Explain a known mismatch: `units.jsonl` has 1,678 units, `analyzer/legal_summaries.jsonl` has
  1,588 summaries. Find out which units have no summary and why (duplicates across versions,
  short units, or a real gap), and write the answer in `legal/README.md`. Do not call the model.

Acceptance (regression, free): rebuild the index from the corpus into `legal/data/`; then
(a) `evaluate.py` gives the same score for the best arm as `research/round4/partb/results.md`
(27 of 32 on the original questions; report Q33-Q35 separately);
(b) `.venv/Scripts/python analyzer/run.py --showcases --dry-run --name a3-check` offers, per alert,
exactly the same `(doc, ref, version)` list in the same order as `analyzer/runs/showcases-v6a`.
If (b) differs, stop and report the difference; do not adjust the gold or the questions.

**Status 2026-11-12 (in progress, not committed).** Done: `legal/` (scripts, catalogue, questions,
`README.md` with the simplifications section verbatim and the 1,678 vs 1,588 answer,
`requirements.txt`), `analyzer/config.py` default `LEGAL_INDEX`, note in `research/round4/partb/README.md`.
`legal/data/units.jsonl` is byte-identical to the research build. The index was rebuilt from scratch
(Qwen only, 187 s on the GPU).
- (a) passes: on Q01-Q32 Qwen + date finds 27/32 at hit@10 (research: 27/32); the two-lane arm finds
  27/32 in its lane with the same five misses (Q03 Q04 Q08 Q15 Q21). Q33-Q35 separately: 2 of 3 in the
  two-lane arm (Q35 missed); Qwen + date 2/3 at hit@10. Smaller figures moved: hybrid Qwen + date
  hit@5 23 (research 24), Qwen + date hit@5 23 (22), two-lane hit@1 19 (20).
- (b) differs: 0 of 11 alerts get the same ordered `(doc, ref, version)` list as `showcases-v6a`;
  per alert 36-44 sources, 32-42 shared with v6a, 3-8 positions differ, mostly in the tail. The
  cause is not the rebuild: the original October index also gives only 4 of 11 identical lists
  (differences of 2-3 positions, at most one source). Query embeddings are deterministic today
  (cosine 1.0 on repeats), but a fresh embedding of a unit has cosine 0.9992 against the October
  cache (new cache: 1.0; whole-cache cosine min 0.9971, median 0.9992), so the Ollama/model build
  that produced the October vectors is not the one running now. Dry-run folders:
  `analyzer/runs/a3-check` (new index) and `analyzer/runs/a3-check-oldindex`.
- Open decision for the user: accept the rebuilt index as the reference from now on (B4 then uses
  it for every run, so runs are comparable among themselves, but not with v6a/v7 at the source
  level), or keep the October index copy as the reference. Nothing in gold or questions was changed.

### A4. Setup on any machine
- `docs/setup.md`: clone, create `.venv`, install `datagen/`, `analyzer/` and `legal/`
  requirements, Ollama and `qwen3-embedding:4b`, fetch the corpus (`research/SOURCES.md`), build
  the index, set the key (`python -m keyring set aml-prescreener anthropic`, or
  `ANTHROPIC_API_KEY` where no keyring backend exists), run `analyzer/check.py`.
- `analyzer/config.py`: `DATASET`, `OLLAMA_EMBED` and `RUNS` overridable by environment variables,
  like `LEGAL_INDEX` already is.
- A machine without a GPU: say in `setup.md` how slow query embedding is on CPU (measure one
  query), and that the built `legal/data/lancedb` folder can be copied between machines instead of
  rebuilt.

Acceptance: `analyzer/check.py` passes after following `setup.md` from a fresh clone on the Linux
laptop or server (the user runs this; list the exact commands for them).

**Status 2026-11-12.** `docs/setup.md` written; `analyzer/config.py` takes `DATASET`, `RUNS` and
`OLLAMA_EMBED` from the environment. `analyzer/check.py` passes on the desktop. One query embedding
on CPU: 0.14 s warm, 3.3 s on the first call (Ryzen 7 9700X, `num_gpu: 0`). Still open: the user runs
`docs/setup.md` on the Linux laptop or server and reports whether `analyzer/check.py` passes. Exact
commands for that run: steps 1-6 of `docs/setup.md`; it needs `legal/data/lancedb` copied from the
desktop (or a rebuild) and `research/round3/corpus/raw/amlr-2024-1624.xhtml` copied over.

### A5. Record the GO decision, fix the demo proposal
- `docs/aml-triage-go-no-go-onepager.md`: add a short "Decision" section at the top: GO, date, and
  what exists against criteria (a)-(c), with file references. Section 6 still mentions the
  "simulated analyst decision", which was dropped on 2026-10-19; correct it.
- `docs/demo-proposal.md`: its last sentence says the analysis is compared "against the actual
  inspector decision". There is no such data. Replace with: compared against the injected ground
  truth now, and against human reviewer decisions once task F2 has collected them. Name the
  audience (AML manager, possibly a technical colleague).

Acceptance: the user has read and accepted both edits (show the diff).

---

## Phase B: full-queue measurement

### B1. `run.py`: whole queues, repeats, resume
In `analyzer/run.py`:
- `--queue 1|2|all` selects every alert of the queue(s) through the loader.
- `--repeat N` writes N runs named `<name>-r1` .. `<name>-rN`.
- Resume: skip an alert whose JSON already holds a `draft`; retry one that holds an `error`.
- At the end print and save (`run.json`) total input and output tokens, number of errors, and
  wall-clock time.
- Optional `--workers K` (default 1) for parallel alerts; legal search stays sequential.
- Extend `analyzer/test_offline.py` for queue selection, repeat naming and resume, with the mocked
  client.

Do not touch `draft.py`, `evidence.py` or `legal.py`.
Acceptance: offline test passes; `run.py --queue all --dry-run --name b1-check` writes 50 files,
35 for queue 1 and 15 for queue 2, with no error.

### B2. Write the evaluation protocol before the run
New `docs/eval-protocol.md`, written and committed **before** B4 produces any number, so the
method cannot be bent to the result. Content:
- Frozen versions: dataset v1.3, `claude-haiku-5-5` effort medium, draft-v4, evidence-v2,
  claims-v2, 5 laws + 3 other sources per question, summaries summary-v1.
- Sets: **dev** = the 11 queued showcases (used for tuning; reported, but never as the headline);
  **unseen** = the other 39 alerts. State their make-up from `ground_truth.csv`: 9 crimes in the
  queues, 5 of them showcases, so the unseen set should hold 4 crimes, 1 review-needed and 34
  legitimate alerts. Verify these counts in code and correct this file if they differ.
- Ranking: score = mean `risk_score` over the 3 repeats. Report per queue and pooled
  (`datagen/scoring.py` `evaluate_ranking`): AUC (ties count half), average precision, share of the
  queue reviewed to find all crimes, crimes in the top decile. Because scores tie, report the top
  decile twice, with ties ordered best case and worst case. Report each single repeat as a range.
  Compare with B0 and B1 on the same alerts.
- Escalation: crime escalated n/9, other alerts escalated n/41, per repeat and by majority of 3;
  the list of alerts whose recommendation differs between repeats.
- Faithfulness: supported / contradicted / uncheckable over all claims, per repeat; say that the
  extractor is the same small model and that task C1 audits it.
- Citations: required recall and in-gold precision on the 11 showcases only; for all 50, the
  share of cited ids that resolve and are in force on the alert's date.
- Small-sample statement: 9 crimes; no confidence intervals are claimed; all counts are shown.
- What will not be done: no prompt, evidence, question or gold change between the dry run and the
  write-up (B5).

Acceptance: the user has read it; committed before B4 starts.

### B3. Ranking and multi-run scoring
- `analyzer/score_run.py`: add a ranking section when the run covers a whole queue (use
  `S.evaluate_ranking` with `risk_score` per queue, and B0/B1 from `S.b0`, `S.b1`), and split every
  table into dev and unseen.
- New `analyzer/score_runs.py RUN-r1 RUN-r2 RUN-r3`: everything B2 lists across repeats: mean-risk
  ranking, per-repeat ranges, best and worst tie order for the top decile, majority recommendation,
  a table of alerts that flip, pooled faithfulness. Writes `summary.md` and `summary.json` next to
  the runs. `summary.json` is the input for the demo view (D2), so give it a documented layout in
  the module docstring.
- Tests with made-up scores (`analyzer/test_scoring.py`) for tie handling and for the dev/unseen
  split.

Acceptance: tests pass; `score_run.py showcases-v6a --no-extract` still reproduces the figures in
its existing `report.md` (apart from the added sections).

### B4. Full-queue run (approved by the user on 2026-11-12)
Budget: about 3M input and 0.9M output tokens for drafting (about 20k in / 6k out per alert), plus
claim extraction for 150 drafts. Stop and ask if usage passes 1.5 times this.
1. `analyzer/check.py`.
2. `run.py --queue all --dry-run --name full-v1-dry`: check 50 files, no errors, and that the
   largest prompt stays under 32k tokens (the limit chosen for a later local model).
3. `run.py --queue all --repeat 3 --name full-v1`.
4. `score_run.py` on each repeat, then `score_runs.py`.
5. Copy `summary.md`, `summary.json` and the three `report.md` files to `docs/results/full-v1/`
   (runs themselves stay out of git).

Acceptance: 150 drafts, at most 2 errors after one resume pass; summary written. Do not react to
the numbers by changing anything; that is B5 and phase G.

### B5. Results write-up and failure list
`docs/results/full-v1/README.md`, following `docs/eval-protocol.md` section by section, in plain
language the AML manager can read, with the tables after the text:
- the headline on the unseen set, the dev set separately, baselines next to both;
- every missed crime and every escalated non-crime, with case type (`ground_truth.csv`), the
  narrative's own reason, and one line on what went wrong;
- alerts that flip between repeats;
- what the numbers do not show (9 crimes, enriched queue, synthetic data, one model, extractor
  not audited yet).

Then update `docs/status-report.html` or replace it by the demo view (decide with the user), and
lift rule 6 in this file.

Acceptance: the user has read it. This task ends the freeze.

---

## Phase C: the faithfulness measurement

### C1. Audit of contradicted and uncheckable claims
Input: the cached `claims_*.json` of the three `full-v1` repeats (and `showcases-v6a/b`).
For every contradicted claim and a random sample of 100 uncheckable claims (fixed seed), check the
quote against the evidence in the run file and the value in `facts.csv`, and give it one cause:
`drafter error` (the narrative is wrong), `extractor mapping` (right sentence, wrong fact name or
value), `scorer format` (same value, written differently), `fact missing` (true statement, no fact
covers it), `not a data claim`.

Known examples from v6a/v6b to start from:
- "no cash use declared" scored against `customer.declared_cash_use` = `no` (claim value empty);
  same for `customer.co_address`;
- `trigger.channels`: "international transfer" against `international`; "deposit machine" and
  "cash" against `deposit_machine`, `cash_deposit`;
- `trigger.reference_texts`: "Insattning" against "Insättning"; a shortened reference;
- `turnover.in_30d_vs_declared`: "22 percent above" extracted as 0.22 against the ratio 1.2251;
- `balance.before_trigger_sek`: the narrative gives the balance after the first triggering
  transaction (3 cases); decide per case whether the sentence or the mapping is wrong;
- S01 "each paid SEK 4,900.00" mapped to `trigger.min_amount_sek` / `max_amount_sek`, which cover
  all triggering transactions, also the outgoing ones.

Output `docs/results/claim-audit.md`: counts per cause, the drafter-error rate among all claims,
and the full table. No code changes in this task.

Acceptance: every contradicted claim has a cause; the user has seen the counts.

### C2. Scorer and extractor fixes, with tests
Only for causes C1 found more than once. Expected:
- `datagen/scoring.py`: fold diacritics (ä/a, ö/o, å/a, é/e) in `_words`; in `set` facts accept an
  item whose words are a subset of a data item's words or the reverse ("international transfer" /
  `international`), but never an item that matches nothing; add `SCORER_VERSION` and print it in
  reports.
- `analyzer/claims.py` claims-v3: show a one-line description next to fact names that are easy to
  misread (ratios: "1.22 means inflow is 122% of the declared turnover"; yes/no fields: "value is
  yes or no; give no when the narrative says none"; min/max: "over all triggering transactions,
  both directions"; balance before/after). Descriptions come from a table in `datagen/facts.py` or
  `claims.py`; never show fact values to the extractor.
- `datagen/test_scoring.py`: for each relaxed rule one case that must now pass **and one that must
  still fail** (a wrong amount, a channel that is not in the data, a wrong reference), so the
  scorer does not become too kind.
- If C1 finds true statements with no fact, add the fact kinds to `datagen/facts.py`; this changes
  `facts.csv`, so it is a dataset version (v1.4) with a `CHANGES` entry and a clean build.

Re-extract the `full-v1` drafts with claims-v3 into copies of the runs (`full-v1c3-r1..3`; drafts
unchanged) and report claims-v2 and claims-v3 figures side by side. Cost is extraction only,
covered by the B4 approval.

Acceptance: tests pass; side-by-side table added to `docs/results/full-v1/README.md`; the
remaining contradicted claims are, by a second read, drafter errors.

---

## Phase D: the demo

### D1. Demo script
`docs/demo-script.md`, written before the view is built. Two lengths: 90 seconds and 5 minutes.
For an AML manager:
1. this morning's queue of 35 alerts, ranked, with what the rules alone would have put first;
2. one crime alert: narrative, what speaks for and against an explanation, legal ground with the
   text and the dates it is in force;
3. one legitimate look-alike that the system recommends as explained, and what the investigator
   should confirm before closing;
4. one PEP record problem;
5. the same on 2028-04-10 under the EU regulation, showing that the cited law changes with the date;
6. the evaluation page: how often it is right, where it was wrong, how much it varies between runs.

State in the script what the system does not do: it does not close alerts, it does not file
reports, it has not seen real data. Pick the alerts from the `full-v1` results (use a real failure
too: one belongs in the demo). The demo shows a stored run; nothing is called live.

Acceptance: the user can read the 90-second version aloud in 90 seconds.

### D2. Demo view generated from a run
New `analyzer/report.py RUN_SUMMARY_DIR --out demo/`: one self-contained HTML file (data embedded
as JSON, no server, no external scripts) that works offline.
- **Queue page** per queue: date and the law in force; alerts ordered by mean risk; for each:
  risk, recommendation (majority), rules fired, customer type, one-line reason, a marker when the
  repeats disagree; a column with the rules-only (B0) position. Ground truth hidden behind a
  "show answers" switch, off by default.
- **Alert page**: narrative; points for and against with their examples; checks before closing;
  KYC action and profile update; citations with the provision's summary, the full text on demand,
  version and in-force dates; triggering transactions; the evidence pack folded; the other two
  repeats' recommendations. Wording: "recommendation", never "decision" or "closed".
- **Evaluation page**: the B2 figures from `summary.json` with baselines, the flip list, the
  claim-audit counts, and a "limits" box (synthetic data, 9 crimes, enriched queues, small model).
- **About page** for the technical colleague: pipeline diagram (rules -> evidence pack -> dated
  legal search -> draft -> claim check), versions, where each number comes from.

The view reads the legal texts from the index (`legal.py`) and summaries; it reads evaluation
files only for the evaluation page and the hidden answers. Use the `dataviz` skill for any chart.
Light and dark theme; readable on a projector.

Acceptance: opens from disk with the network off; every citation shows its text and dates; the
answers switch works; the user walks through `docs/demo-script.md` with it once and lists changes.

### D3. Briefing note for the AML manager
`docs/briefing-aml-manager.md`, one page: the problem (alert volume, record of every assessment
from 2027-07-10 under AMLR Art. 77(1)(b)); what the assistant does and does not do; why a human
decides (AMLR Art. 76(5); FI on automatic closing, SEB order 2020 p. 9; control of automated
models, Länsförsäkringar Bank 2022 p. 11; AMLA draft guideline paras 75-79); the measured results
with their limits; what a pilot at a bank would need (data access inside the bank, a local model,
reviewer time). Every legal statement must be traceable to the `research/round3/` syntheses; quote
nothing that has not been re-checked there. Take the result of R1 into account before stating
anything about 2027.

Acceptance: each claim has a source reference in a footnote list; the user has edited it.

---

## Phase E: local model

Requirement (user, 2026-10-18): the answering model must eventually run locally, because prompts
would hold customer data. Haiku was chosen as a stand-in for a small model. The desktop has an
RTX 4070 SUPER with 12 GB.

### E1. Research: local model candidates (Sonnet subagents)
Question: which openly licensed models can, on a 12 GB GPU through Ollama, take a prompt of about
25k tokens (so at least a 32k context), read Swedish and English legal text, and return JSON that
follows a schema? For each candidate: size and quantisation that fits, context length, licence
(commercial use at a bank allowed?), structured-output support, published results on Swedish, and
expected speed. Also: what a bank-side server (one 24-48 GB GPU) would add. Method as in the
earlier rounds (`research/round4/README.md`: brief plus one neutral question, findings with
quotes, a re-check sample). Output `research/round5/local-models.md` with a shortlist of 2-3.

### E2. Local backend for the drafter
- `analyzer/config.py`: `BACKEND` = `anthropic` | `ollama`, `LOCAL_MODEL`, `NUM_CTX`.
- `analyzer/draft.py`: same system prompt, same `Draft` schema; for Ollama call `/api/chat` with
  `format` set to the JSON schema, parse with pydantic, one retry on invalid JSON, and record
  model, quantisation, context size, tokens and seconds in `meta`.
- Count the prompt in the local model's tokenizer; fail clearly when it exceeds `NUM_CTX`
  instead of letting it be cut silently.
- Offline test with a mocked Ollama response.

The embedding model and the drafting model share 12 GB; make sure both fit or are loaded in
turn, and write down what was needed.

### E3. Local-model trial
For each shortlisted model: the 11 showcases twice, scored with the same Haiku extractor and
scorer version as `full-v1` (so only the drafter differs). For the best one: the full queue x 3.
Report next to Haiku: schema failures, escalation, ranking, faithfulness, citations, seconds per
alert. Write `docs/results/local-v1/README.md` with a plain answer: good enough for the demo
claim "this can run inside the bank", or not, and what is missing.
Paid calls: extraction only (small); drafting is local.

---

## Phase F: held-out data and human labels

### F1. Held-out dataset from a second seed
The only clean test of the analyzer is data it was never tuned on.
- `datagen/build.py --seed N --out data/synthetic/v1.3-s2` (today the seed is the constant
  `config.SEED`); the showcases stay hand-placed, everything else is drawn again.
- All build checks must pass on the new seed without loosening any band. If one fails, report it;
  do not tune the generator to the seed, try the next seed and record which were tried.
- Run the analyzer as it stands after phase G (or as frozen, if G has not started) 3 times; score
  ranking, escalation and faithfulness. No citation score beyond the showcases.

Open decision: ask the user before the paid run (same size as B4). After this run the seed is
used up as a test set; say so in the write-up.

### F2. Human reviewer labels
Replaces the dropped simulated analyst decisions (2026-10-19) and backs the demo sentence about
comparison with the investigator.
- In the demo view: per alert a small form with decision (report / close / KYC action), reason,
  minutes spent, "was the narrative correct" and "was it useful" (1-5), errors spotted. Stored in
  the browser and exported as `reviews-<reviewer>.jsonl`; no server.
- Two arms if the reviewer has time: half the alerts with the narrative, half with the evidence
  pack only, to see whether the narrative changes the decision or the time.
- `analyzer/score_reviews.py`: analyzer against reviewer, reviewer against ground truth, analyzer
  against ground truth, on the same alerts.

The first reviewer is the user (prior AML/KYC experience). Reviewers must not have used the
answers switch.

---

## Research task R1: status of the 2027 switch in Swedish law (Sonnet subagents)
The index ends the Swedish act and FFFS 2017:11 on 2027-07-09 and starts the AMLR on 2027-07-10.
The part-B README calls this a working assumption. Before showing queue 2 to a bank: what has the
Swedish government or FI published since October 2026 on repealing or amending SFS 2017:630 and
FFFS 2017:11 for the AMLR (inquiry reports, bills, FI consultations)? Which Swedish provisions
would remain (national options, supervision, sanctions)? Has the AMLA guideline on ongoing
monitoring been adopted in final form? Output `research/round5/switch-2027.md`; if the assumption
is wrong, list the index rows and gold citations it affects, and change nothing.

---

## Phase G: drafter improvements (blocked until B5 and C2 are done)

Each item is one experiment: change one thing, run the dev set twice and the unseen set once,
compare with `full-v1`, keep or revert, record in `docs/history.md`. Paid runs: ask first.
Judge on the unseen set; the held-out seed (F1) is not for tuning.
- **Evidence pack v3**: state outright what the drafter now derives and sometimes gets wrong:
  balance before the first and after the last triggering transaction, smallest and largest
  triggering amount per direction, days spanned.
- **Finer risk score**: scores cluster on multiples of 5. Options: ask for the score after the
  for/against lists and anchor it with described bands; or compute the ranking score from the
  recommendation plus the mean risk over repeats.
- **Borderline cases (S06, S08)**: draft three times and take the majority, showing disagreement
  to the investigator as "uncertain". Costs three times the tokens; measure whether it helps.
- **Citations on escalated alerts**: draft-v5 (duty to refrain, 3 kap. 3 §) fixed S04 and S11 but
  lost S10 and S12; retry as a smaller change.
- **Search**: English questions about Swedish-only text are the known weak spot
  (`research/round4/partb/results.md`); the Swedish retention question in `legal.py` is the
  pattern. Also Swedish stemming for the keyword index.
- **Queue 2 coverage**: only 15 alerts and 3 showcases under the AMLR; more showcases there would
  be a dataset version.
- **Citation gold for all 50 alerts**: derive the acceptable tier by rule and regime as v1.1 did
  for the showcases, to measure citation precision outside the showcases.
