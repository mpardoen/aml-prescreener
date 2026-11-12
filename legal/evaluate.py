"""Run every retrieval arm on questions.jsonl and score it mechanically.

Per question and arm (top 10 results):
- provision hit@k: a result in the top k has the gold (doc, ref)
- strict hit@k: a result in the top k has the gold (doc, ref) AND its validity contains the date
- version of the first gold hit: in force on the date or not
- time: query embedding and search, measured separately
Output: results/runs.jsonl (every result list) and results/summary.md.
Run with the project venv: .venv/Scripts/python legal/evaluate.py [--bge]
Without --bge only the keyword and Qwen3 arms run (the index has no bge-m3 column).
"""
import json
import os
import re
import statistics
import sys
import time

import lancedb
from lancedb.rerankers import RRFReranker

from index import embed

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")
K = 10
QWEN_INSTRUCT = "Instruct: Given a question about anti-money-laundering rules, retrieve the legal provision or document passage that answers it\nQuery: "


def fts_text(q):
    """Keyword query without characters the full-text parser treats as syntax."""
    return re.sub(r"[^\w\s]", " ", q)


def date_filter(d, catalogue=False):
    f = f"valid_from <= '{d}' AND valid_to_s >= '{d}'"
    return f + " AND catalogue = true" if catalogue else f


ARMS = [
    # name, mode, vector column, date filter, catalogue only
    ("keyword, no date", "fts", None, False, False),
    ("keyword + date", "fts", None, True, False),
    ("bge-m3, no date", "vec", "vec_bge", False, False),
    ("bge-m3 + date", "vec", "vec_bge", True, False),
    ("qwen3-4b, no date", "vec", "vec_qwen", False, False),
    ("qwen3-4b + date", "vec", "vec_qwen", True, False),
    ("hybrid bge-m3 + date", "hyb", "vec_bge", True, False),
    ("hybrid qwen3-4b + date", "hyb", "vec_qwen", True, False),
    ("hybrid qwen3-4b + date, catalogue only", "hyb", "vec_qwen", True, True),
    ("hybrid bge-m3 + date, two lanes", "lanes", "vec_bge", True, False),
    ("hybrid qwen3-4b + date, two lanes", "lanes", "vec_qwen", True, False),
]

# Two lanes: binding texts and guidance (the "legal ground" lane) ranked separately from
# decisions and preparatory works (the "supporting material" lane); 5 from each, law first.
LAW_KINDS = "('statute', 'regulation', 'eu_regulation', 'draft_guideline')"


def run_arm(tbl, arm, q, qvec):
    name, mode, col, use_date, cat = arm
    where = date_filter(q["date"], cat) if use_date else None
    t0 = time.perf_counter()
    if mode == "lanes":
        out = []
        for lane in (f"kind IN {LAW_KINDS}", f"kind NOT IN {LAW_KINDS}"):
            s = (tbl.search(query_type="hybrid", vector_column_name=col)
                 .vector(qvec[col]).text(fts_text(q["question"])).rerank(RRFReranker())
                 .where(f"{where} AND {lane}", prefilter=True))
            out += s.limit(K // 2).select(["id", "doc", "ref", "version", "valid_from", "valid_to_s"]).to_list()
        return out, time.perf_counter() - t0
    if mode == "fts":
        s = tbl.search(fts_text(q["question"]), query_type="fts")
    elif mode == "vec":
        s = tbl.search(qvec[col], vector_column_name=col).distance_type("cosine")
    else:
        s = (tbl.search(query_type="hybrid", vector_column_name=col)
             .vector(qvec[col]).text(fts_text(q["question"])).rerank(RRFReranker()))
    if where:
        s = s.where(where, prefilter=True)
    rows = s.limit(K).select(["id", "doc", "ref", "version", "valid_from", "valid_to_s"]).to_list()
    return rows, time.perf_counter() - t0


def score(q, rows):
    gold = {tuple(g) for g in q["gold"]}
    d = q["date"]
    first = next((i for i, r in enumerate(rows) if (r["doc"], r["ref"]) in gold), None)
    strict = next((i for i, r in enumerate(rows)
                   if (r["doc"], r["ref"]) in gold and r["valid_from"] <= d <= r["valid_to_s"]), None)
    return {
        "first_rank": None if first is None else first + 1,
        "strict_rank": None if strict is None else strict + 1,
        "first_version_ok": None if first is None else rows[first]["valid_from"] <= d <= rows[first]["valid_to_s"],
    }


def main(with_bge=False):
    global ARMS
    if not with_bge:
        ARMS = [a for a in ARMS if "bge" not in a[0]]
    os.makedirs(OUT, exist_ok=True)
    qs = [json.loads(l) for l in open(os.path.join(HERE, "questions.jsonl"), encoding="utf-8")]
    tbl = lancedb.connect(os.path.join(HERE, "data", "lancedb")).open_table("units")
    # Query embeddings one model at a time, after a warm-up call, so the timing excludes
    # Ollama swapping models in and out of GPU memory.
    emb_time = {"bge": [], "qwen": []}
    qvecs = {q["qid"]: {} for q in qs}
    for key, model, col, prefix in (("bge", "bge-m3", "vec_bge", ""),
                                    ("qwen", "qwen3-embedding:4b", "vec_qwen", QWEN_INSTRUCT)):
        if key == "bge" and not with_bge:
            continue
        embed(model, ["warm-up"])
        for q in qs:
            t0 = time.perf_counter()
            qvecs[q["qid"]][col] = embed(model, [prefix + q["question"]])[0].tolist()
            emb_time[key].append(time.perf_counter() - t0)
    runs = []
    for q in qs:
        qvec = qvecs[q["qid"]]
        for arm in ARMS:
            rows, dt = run_arm(tbl, arm, q, qvec)
            runs.append({"qid": q["qid"], "arm": arm[0], "seconds": dt, **score(q, rows),
                         "results": [[r["doc"], r["ref"], r["version"], r["valid_from"], r["valid_to_s"]] for r in rows]})
    with open(os.path.join(OUT, "runs.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for r in runs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    write_summary(qs, runs, emb_time)


def rate(xs):
    return f"{sum(xs)}/{len(xs)}"


def write_summary(qs, runs, emb_time):
    qtype = {q["qid"]: q["type"] for q in qs}
    qlang = {q["qid"]: q["lang"] for q in qs}
    cat = {tuple(e) for e in json.load(open(os.path.join(HERE, "catalogue.json"), encoding="utf-8"))["entries"]}
    in_cat = {q["qid"]: any(tuple(g) in cat for g in q["gold"]) for q in qs}
    lines = ["# Part B results", "",
             f"{len(qs)} questions; top {K} results per arm. Strict = right provision and the version in force on the question's date.", "",
             "| Arm | Strict hit@1 | Strict hit@5 | Strict hit@10 | Provision hit@5 (any version) | Wrong version first (of hits) | Median search ms |",
             "|---|---|---|---|---|---|---|"]
    for arm in [a[0] for a in ARMS]:
        rs = [r for r in runs if r["arm"] == arm]
        s1 = [r["strict_rank"] is not None and r["strict_rank"] <= 1 for r in rs]
        s5 = [r["strict_rank"] is not None and r["strict_rank"] <= 5 for r in rs]
        s10 = [r["strict_rank"] is not None for r in rs]
        p5 = [r["first_rank"] is not None and r["first_rank"] <= 5 for r in rs]
        hits = [r for r in rs if r["first_rank"] is not None]
        wrong = [not r["first_version_ok"] for r in hits]
        ms = statistics.median(r["seconds"] for r in rs) * 1000
        lines.append(f"| {arm} | {rate(s1)} | {rate(s5)} | {rate(s10)} | {rate(p5)} | {rate(wrong)} | {ms:.0f} |")
    lines += ["", "Query embedding, median ms: " + ", ".join(f"{k} {statistics.median(v) * 1000:.0f}" for k, v in emb_time.items() if v), ""]
    groups = [("date-dependent", lambda q: qtype[q] == "date"), ("narrative", lambda q: qtype[q] == "narrative"),
              ("precedent", lambda q: qtype[q] == "precedent"), ("lookup", lambda q: qtype[q] == "lookup"),
              ("Swedish questions", lambda q: qlang[q] == "sv"), ("English questions", lambda q: qlang[q] == "en"),
              ("gold outside the catalogue", lambda q: not in_cat[q])]
    lines += ["## Strict hit@5 by question group", "", "| Arm | " + " | ".join(g[0] for g in groups) + " |",
              "|---|" + "---|" * len(groups)]
    for arm in [a[0] for a in ARMS]:
        cells = []
        for _, pred in groups:
            rs = [r for r in runs if r["arm"] == arm and pred(r["qid"])]
            cells.append(rate([r["strict_rank"] is not None and r["strict_rank"] <= 5 for r in rs]))
        lines.append(f"| {arm} | " + " | ".join(cells) + " |")
    lines += ["", "## Per question: rank of the first strict hit (- = not in top 10)", "",
              "| Question | " + " | ".join(a[0] for a in ARMS) + " |", "|---|" + "---|" * len(ARMS)]
    for q in qs:
        cells = []
        for arm in [a[0] for a in ARMS]:
            r = next(x for x in runs if x["qid"] == q["qid"] and x["arm"] == arm)
            cells.append(str(r["strict_rank"]) if r["strict_rank"] else "-")
        lines.append(f"| {q['qid']} ({q['type']}, {q['lang']}, {q['date']}) | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "summary.md"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print("\n".join(lines[:20]))


if __name__ == "__main__":
    main("--bge" in sys.argv)
