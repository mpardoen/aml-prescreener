"""Embed every unit with both models through Ollama and write a LanceDB table with a keyword index.

Table `units` in data/lancedb: one row per unit version, columns as in data/units.jsonl plus
`valid_to_s` (valid_to, or 9999-12-31 when open-ended), `catalogue` (bool), `vec_bge`, `vec_qwen`.
Embeddings are cached in data/emb_<model>.npy so a rebuild does not re-embed.
Only Qwen3-Embedding-4B (the model the analyzer uses) is embedded unless --bge is given, which
adds the weaker bge-m3 column `vec_bge` for the comparison arms of evaluate.py.
Run with the project venv: .venv/Scripts/python legal/index.py [--bge]
"""
import json
import os
import sys
import time
import urllib.request

import lancedb
import numpy as np
import pyarrow as pa

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OLLAMA = "http://127.0.0.1:11434/api/embed"  # "localhost" tries IPv6 first on Windows: about 2 s per call
MODELS = {"qwen": "qwen3-embedding:4b"}
BGE = {"bge": "bge-m3"}
NUM_CTX = 8192
MAX_CHARS = 24000  # about 8k tokens; longer units are cut for embedding only


def embed(model, texts):
    body = json.dumps({"model": model, "input": texts, "truncate": True,
                       "options": {"num_ctx": NUM_CTX}}).encode("utf-8")
    req = urllib.request.Request(OLLAMA, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        v = np.array(json.loads(r.read())["embeddings"], dtype=np.float32)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def embed_all(key, texts, batch=8, models=MODELS):
    cache = os.path.join(DATA, f"emb_{key}.npy")
    if os.path.exists(cache):
        v = np.load(cache)
        if len(v) == len(texts):
            return v
    out, t0 = [], time.time()
    for i in range(0, len(texts), batch):
        out.append(embed(models[key], [t[:MAX_CHARS] for t in texts[i:i + batch]]))
        if i % 200 == 0:
            print(f"  {key} {i}/{len(texts)} {time.time() - t0:.0f}s", flush=True)
    v = np.vstack(out)
    np.save(cache, v)
    print(f"  {key} done: {len(texts)} units in {time.time() - t0:.0f}s")
    return v


def main(with_bge=False):
    models = {**MODELS, **(BGE if with_bge else {})}
    rows = [json.loads(l) for l in open(os.path.join(DATA, "units.jsonl"), encoding="utf-8")]
    cat = {tuple(e) for e in json.load(open(os.path.join(HERE, "catalogue.json"), encoding="utf-8"))["entries"]}
    texts = [r["text"] for r in rows]
    vecs = {k: embed_all(k, texts, models=models) for k in models}
    cols = {
        "id": [r["id"] for r in rows],
        "doc": [r["doc"] for r in rows],
        "ref": [r["ref"] for r in rows],
        "lang": [r["lang"] for r in rows],
        "kind": [r["kind"] for r in rows],
        "version": [r["version"] for r in rows],
        "valid_from": [r["valid_from"] for r in rows],
        "valid_to_s": [r["valid_to"] or "9999-12-31" for r in rows],
        "catalogue": [(r["doc"], r["ref"]) in cat for r in rows],
        "text": texts,
        "vec_qwen": pa.FixedSizeListArray.from_arrays(pa.array(vecs["qwen"].ravel()), vecs["qwen"].shape[1]),
    }
    if with_bge:
        cols["vec_bge"] = pa.FixedSizeListArray.from_arrays(pa.array(vecs["bge"].ravel()), vecs["bge"].shape[1])
    table = pa.table(cols)
    db = lancedb.connect(os.path.join(DATA, "lancedb"))
    tbl = db.create_table("units", table, mode="overwrite")
    tbl.create_fts_index("text", replace=True)
    print("table rows", tbl.count_rows(), "catalogue rows", sum(table.column("catalogue").to_pylist()))
    print("missing catalogue entries:", sorted(cat - {(r["doc"], r["ref"]) for r in rows}))


if __name__ == "__main__":
    main("--bge" in sys.argv)
