# Part B: hands-on test of design B

A small working version of design B (`../solutions.md`, section 3), run against 32 questions
whose answers come from provisions rounds 2 and 3 already found and re-checked. Scoring is
mechanical: right provision, right version for the question's date, and time. No model judges.

## What is in it

| File | What it does |
|---|---|
| `fetch.py` | Downloads the Swedish AML act (every archived version), FFFS 2017:11 and the Swedish AMLR from lagen.nu's API as structured JSON into `raw/lagennu/` |
| `build_units.py` | Cuts the texts into units (section, article, guideline paragraph, PDF page) with validity dates; writes `data/units.jsonl` |
| `catalogue.json` | The curated provision list (design A), held as a flag on the same rows |
| `index.py` | Embeds every unit with bge-m3 and Qwen3-Embedding-4B through Ollama; writes a LanceDB table with a keyword index |
| `questions.jsonl` | 32 test questions with answer keys and English translations |
| `evaluate.py` | Runs eleven retrieval arms on every question and writes `results/` |
| `lanes.py` | Scores the two-lane arms per lane |
| `results.md` | What the test showed, and recommended settings |
| `show.py`, `dump.py`, `grep_units.py`, `top.py` | Inspection helpers |

Sources: lagen.nu (Swedish texts), the Cellar XHTML of the English AMLR and the round-3 corpus
(AMLA draft guideline, three FI decisions, prop. 2016/17:173), all under `../../round3/corpus/`.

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

## The arms

Keyword only, each embedding model alone, and hybrid (keyword plus embedding, fused by
reciprocal rank), each with and without the hard date filter where that is informative, plus the
hybrid restricted to the catalogue. Details in `evaluate.py`.

## Running it

```
python -I fetch.py            # downloads, skips files already present
python -I build_units.py
python -m venv .venv && .venv/Scripts/python -m pip install lancedb pyarrow pandas
ollama pull bge-m3 && ollama pull qwen3-embedding:4b
.venv/Scripts/python index.py
.venv/Scripts/python evaluate.py
```

`raw/`, `data/` and `.venv/` are rebuilt by these scripts and are not meant to be committed.

**Note (2026-11-12):** the scripts, catalogue and questions are now maintained as `legal/` at the
repository root (paths via `LEGAL_CORPUS`, `LEGAL_RAW`; Qwen only unless `--bge`). This folder is
kept unchanged as the research record.
