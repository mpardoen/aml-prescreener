# legal/: the legal source index

Tracked, rebuildable copy of the index built in research round 4 part B
(`research/round4/partb/`, kept as the research record). The analyzer reads it through
`analyzer/legal.py` (`LEGAL_INDEX`, default `legal/data/lancedb`). Set up on a new machine: `docs/setup.md`.

## Files

| File | What it does |
|---|---|
| `fetch.py` | Downloads the Swedish AML act (every archived version), FFFS 2017:11 and the Swedish AMLR from lagen.nu's API into `data/raw/lagennu/` (or `$LEGAL_RAW`) |
| `build_units.py` | Cuts the texts into units (section, article, guideline paragraph, PDF page) with validity dates; writes `data/units.jsonl` |
| `catalogue.json` | The curated provision list, held as a flag on the same rows |
| `index.py` | Embeds every unit with Qwen3-Embedding-4B through Ollama; writes the LanceDB table `units` with a keyword index. `--bge` also embeds bge-m3 (weaker; only for the comparison arms) |
| `questions.jsonl` | 32 original test questions (Q1-Q32) plus Q33-Q35, with answer keys |
| `evaluate.py` | Runs the retrieval arms on every question and writes `results/`. Without `--bge` only the keyword and Qwen arms run |
| `lanes.py` | Scores the two-lane arms per lane |
| `requirements.txt` | Pinned packages (lancedb, numpy, pandas, pyarrow, tzdata); same versions as `analyzer/requirements.txt` |
| `results/` | Output of `evaluate.py` on the rebuilt index: `summary.md` (arm tables, per-question ranks) and `runs.jsonl`. Tracked |

## Rebuild

From the repository root, with the project venv and Ollama running with `qwen3-embedding:4b`:

```
.venv/Scripts/python legal/fetch.py        # only if data/raw/lagennu is missing
.venv/Scripts/python legal/build_units.py
.venv/Scripts/python legal/index.py
.venv/Scripts/python legal/evaluate.py
```

On Linux use `.venv/bin/python`. Environment variables: `LEGAL_CORPUS` (extracted texts, plus
`raw/amlr-2024-1624.xhtml`; default `research/round3/corpus`), `LEGAL_RAW` (lagen.nu JSON),
`LEGAL_INDEX` (read by the analyzer). The corpus downloads are listed in `research/SOURCES.md`.
`data/` is ignored; the built `data/lancedb` folder can be copied between machines instead of rebuilt.

## The reference index

The index built here (rebuilt 2026-11-12, task A3) is the **reference index** from now on. The
analyzer's 50-alert run `full-v1` (task B4) used it for all three repeats. Its identity:

- table `units`: 1,678 rows; `data/units.jsonl`: 1,678 lines, SHA-256 `62b442fd739a58d912773b54df1cff838e49e55924429259560bb8c89069a58d`
  (byte-identical to the research build in `research/round4/partb/`);
- embeddings: `qwen3-embedding:4b` through Ollama (Qwen only; bge-m3 is not built by default);
- retrieval as in `analyzer/legal.py`: hybrid keyword + vector, date filter, two lanes.

**It does not reproduce the October index exactly.** Embeddings computed today differ slightly from
those cached in October (cosine about 0.9992 per unit, at least 0.9971), although the same text and
model give the same embedding on repeated runs today. The ordered source lists of the 11 showcases
therefore differ from the October run `showcases-v6a` for all 11 alerts (the October index copy
itself reproduces that run for only 4 of 11). Retrieval quality is unchanged within noise: on
Q01-Q32 `qwen3-4b + date` finds 27/32 at hit@10, and the two-lane arm finds 27/32 in its lane with the same five
misses (Q03, Q04, Q08, Q15, Q21); on Q33-Q35 the two-lane arm finds 2 of 3 (Q35 missed). Smaller figures such
as hit@1 and hit@5 moved by one or two questions. The tables in `results/summary.md` are from the rebuild
and replace the research-round figures. The gold answers and questions were not changed.
Consequence: results from before 2026-11-12 (`showcases-v6a/b`) and from `full-v1` are not directly
comparable at the level of source lists. After any rebuild, an analyzer run must use one index for all
its repeats. A change of the index, the questions or the source counts belongs to phase G.

## Simplifications to know about

- **Swedish act versions:** lagen.nu keys consolidations by the amending act's SFS number. An act
  published earlier but in force later can appear in an earlier consolidation, so a few
  sections carry a start date that is off by weeks or months (seen: SFS 2019:774 shows from
  2020-04-01 instead of 2020-01-01). SFS 2019:774, 2021:517 and the 2026 acts have no archived
  consolidation; the current text is used from 2026-07-01 and includes SFS 2026:1023, which only
  enters into force on 2026-11-20 (1 kap. 2 §). No test question touches these sections.
- **The 2027 switch:** the Swedish act and FFFS 2017:11 are given an end date of 2027-07-09 and
  the AMLR a start date of 2027-07-10. This is the working assumption from rounds 2 and 3, not a
  verified repeal date; no Swedish implementing act has been checked.
- **FFFS 2017:11:** only the original text and the consolidation through FFFS 2024:4 exist;
  sections that changed have no text for 2020 to early 2024.
- **AMLR:** articles only (no recitals or annexes); Art. 90's later date for two kinds of
  obliged entity is ignored.
- **Keyword search:** LanceDB's default tokenizer, no Swedish or English stemming.
- **Long units** are cut to about 8,000 tokens for embedding; the stored text is complete.

## Units versus summaries (1,678 vs 1,588)

`data/units.jsonl` has 1,678 units; `analyzer/legal_summaries.jsonl` has 1,588 summaries
(prompt `summary-v1`). There is no gap: every unit has a summary. The difference is 90 AMLR articles
(Art. 1 to Art. 90, all of them) that exist as two units, one Swedish and one English (different
text, same `doc`, `ref`, `version` and validity). The summary key is `(doc, ref, version)` without the
language (`analyzer/summarize.py`), so only one summary was made per article, from whichever
language row `units()` met first. The drafter therefore sees one English summary per AMLR article
whichever language row retrieval returned. Changing that key would mean new summaries, which belongs
to phase G.
