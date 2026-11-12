# Setup on a new machine

Tested layout: Windows (`.venv/Scripts/python`) and Linux (`.venv/bin/python`). Commands below use
the Linux form; on Windows replace `.venv/bin/python` with `.venv/Scripts/python`. Run everything
from the repository root.

## 1. Clone and environment

```
git clone <repo-url> aml-prescreener && cd aml-prescreener
git checkout dataset-v1            # or the branch you are working on
python3 -m venv .venv
.venv/bin/python -m pip install -r datagen/requirements.txt -r analyzer/requirements.txt -r legal/requirements.txt
```

`legal/requirements.txt` pins the same versions as `analyzer/requirements.txt`, so installing both
is harmless. The dataset (`data/synthetic/v1.3/`) is in git; check it is intact with
`.venv/bin/python datagen/build.py --check-repro` (about 1 minute).

## 2. Ollama and the embedding model

Install Ollama (https://ollama.com), start it, then:

```
ollama pull qwen3-embedding:4b
```

Only this model is needed. `bge-m3` is only for `legal/index.py --bge`, a comparison arm.
The analyzer talks to `http://127.0.0.1:11434/api/embed`; override with `OLLAMA_EMBED`.

Without a GPU: Ollama falls back to the CPU. Measured on an 8-core Ryzen 7 9700X with
`num_gpu: 0`, one query embedding takes about 0.14 s once the model is loaded (3.3 s on the first
call, which loads it); with a GPU about 0.14 s as well, so queries are not a problem. Building the
whole index (1,678 units up to 8,000 tokens each) took 187 s on the desktop GPU and is not measured on
CPU; expect many times longer. Copy the built `legal/data/lancedb` folder from a machine that has
it instead (step 4).

## 3. The legal corpus

The index is built from `research/round3/corpus/` (extracted texts, in git), plus
`raw/amlr-2024-1624.xhtml` (not in git) and the lagen.nu JSON (downloaded by `legal/fetch.py`).
Files that are not in git are listed with URL and SHA-256 in `research/SOURCES.md`.

```
.venv/bin/python legal/fetch.py            # lagen.nu JSON into legal/data/raw/lagennu (skips existing)
```

The AMLR XHTML must be at `research/round3/corpus/raw/amlr-2024-1624.xhtml`. Its exact URL was not
recorded (EUR-Lex Cellar, CELEX 32024R1624, English XHTML); copy it from another machine if it is
missing. Set `LEGAL_CORPUS` to use a corpus folder elsewhere.

## 4. Build or copy the legal index

```
.venv/bin/python legal/build_units.py
.venv/bin/python legal/index.py            # needs Ollama; Qwen only
```

Or copy `legal/data/lancedb/` (the whole folder) from another machine into the same place and
skip both commands. `LEGAL_INDEX` overrides the location the analyzer reads.

The rebuilt index is not bit-identical to the one built in October 2026 (embedding stack drift,
see `docs/implementation-plan.md`, task A3), so retrieval results differ slightly between machines
that built their index at different times. Copying one folder to all machines avoids that.

## 5. API key

Only for paid runs (not needed for `--dry-run`):

```
.venv/bin/python -m keyring set aml-prescreener anthropic
```

Where no keyring backend exists (a headless server), set `ANTHROPIC_API_KEY` in the shell
instead. Never write the key to a file in the repository.

## 6. Check

```
.venv/bin/python analyzer/check.py
.venv/bin/python analyzer/test_offline.py
```

`check.py` verifies the dataset, Ollama, the legal index and (if a key is set) the model, without
billing. Each prints `ok ...` lines and stops at the first `FAIL`.

## Environment variables

| Variable | Default | Meaning |
|---|---|---|
| `DATASET` | `data/synthetic/v1.3` | dataset folder read through `datagen/loader.py` |
| `RUNS` | `analyzer/runs` | where runs are written |
| `LEGAL_INDEX` | `legal/data/lancedb` | LanceDB folder read by the analyzer |
| `OLLAMA_EMBED` | `http://127.0.0.1:11434/api/embed` | embedding endpoint |
| `LEGAL_CORPUS`, `LEGAL_RAW` | see `legal/README.md` | inputs of the index build |
| `ANTHROPIC_API_KEY` | (keyring first) | API key fallback |
