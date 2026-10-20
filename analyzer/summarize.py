"""Summarise every unit of the legal index once with Haiku, so the drafter gets the whole of each
source in a short form instead of a cut-off excerpt (config.EXCERPT_CHARS).

    .venv/Scripts/python analyzer/summarize.py [--limit N] [--workers 8]

Summaries are keyed by (doc, ref, version) and appended to analyzer/legal_summaries.jsonl; units
already there are skipped, so the script can be stopped and resumed. A new prompt version
re-summarises everything (the old lines stay in the file but are no longer used).
"""
import argparse
import json
import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config as K  # noqa: E402

PROMPT_VERSION = "summary-v1"

SYSTEM = """You summarise one passage from a collection of anti-money-laundering sources: Swedish statutes and regulations, the EU AML Regulation, draft guidelines, supervisory decisions and preparatory works. An AML analyst assistant will read your summary, instead of the passage, to decide whether to cite it as legal ground when handling a transaction-monitoring alert. It must be able to rely on the summary.

Write in English. Keep everything that matters for that decision:
- who the passage applies to, and what it requires, allows or forbids;
- conditions, exceptions and thresholds, and every number, time limit and deadline exactly as written;
- cross-references to other provisions, as written (for example "measures under 3 kap. 13 §");
- if the passage defines terms, every term and its meaning, each in a short item; do not drop any;
- for a supervisory decision or a court case: which firm, what the supervisor found or criticised, and the principle or provision it applied;
- for preparatory works or guidelines: what the passage explains or recommends, and for which provision.

Do not add anything the passage does not say, do not interpret beyond it, and do not give advice. Keep Swedish legal terms in parentheses after the English where the exact term matters (for example "reasonable grounds to suspect (skälig grund att misstänka)"). If the passage is only a heading, a table of contents or a procedural detail with no bearing on AML duties, say so in one sentence.

Length: as short as the content allows, at most 180 words. Plain text, no headings."""

OUT = os.path.join(HERE, "legal_summaries.jsonl")


def key(doc, ref, version):
    return f"{doc}|{ref}|{version}"


def load(prompt_version=PROMPT_VERSION):
    """(doc, ref, version) key -> summary text, for the current prompt version."""
    out = {}
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            r = json.loads(line)
            if r["prompt_version"] == prompt_version:
                out[key(r["doc"], r["ref"], r["version"])] = r["summary"]
    return out


def units():
    import lancedb
    tbl = lancedb.connect(K.LEGAL_INDEX).open_table("units")
    rows = tbl.search().select(["doc", "ref", "version", "kind", "lang", "text"]).limit(1_000_000).to_list()
    seen, out = set(), []
    for r in rows:
        k = key(r["doc"], r["ref"], r["version"])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def summarise(client, u):
    msg = f"Source: {u['doc']} {u['ref']} (version {u['version']}; {u['kind']}, {u['lang']})\n\n{u['text']}"
    resp = client.messages.create(model=K.MODEL, max_tokens=K.MAX_TOKENS, system=SYSTEM,
                                  output_config={"effort": K.EFFORT}, messages=[{"role": "user", "content": msg}])
    if resp.stop_reason != "end_turn":
        raise RuntimeError(f"stop_reason {resp.stop_reason}")
    text = "".join(b.text for b in resp.content if b.type == "text").strip()
    return text, resp.usage.to_dict()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, help="summarise at most N new units (for a trial)")
    ap.add_argument("--match", help="only units whose 'doc ref' matches this regex (for a trial)")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    done = load()
    todo = [u for u in units() if key(u["doc"], u["ref"], u["version"]) not in done]
    print(f"{len(done)} summarised, {len(todo)} to do, {sum(len(u['text']) for u in todo):,} characters")
    if args.match:
        todo = [u for u in todo if re.search(args.match, f"{u['doc']} {u['ref']}")]
    if args.limit is not None:
        todo = todo[:args.limit]
    print(f"this run: {len(todo)}")
    client = K.client().with_options(max_retries=8)
    lock = threading.Lock()
    tokens = {"input_tokens": 0, "output_tokens": 0}
    failed = 0
    with ThreadPoolExecutor(args.workers) as pool, open(OUT, "a", encoding="utf-8", newline="\n") as f:
        futures = {pool.submit(summarise, client, u): u for u in todo}
        for i, fut in enumerate(as_completed(futures), 1):
            u = futures[fut]
            try:
                text, usage = fut.result()
            except Exception as e:
                failed += 1
                print(f"failed {u['doc']} {u['ref']}: {type(e).__name__}: {e}")
                continue
            with lock:
                f.write(json.dumps({"doc": u["doc"], "ref": u["ref"], "version": u["version"], "summary": text,
                                    "chars_in": len(u["text"]), "model": K.MODEL, "prompt_version": PROMPT_VERSION,
                                    "usage": {k: usage[k] for k in tokens}}, ensure_ascii=False) + "\n")
                f.flush()
                for k in tokens:
                    tokens[k] += usage[k]
            if i % 50 == 0:
                print(f"{i}/{len(todo)}")
    cost = tokens["input_tokens"] / 1e6 * 0.10 + tokens["output_tokens"] / 1e6 * 0.50
    print(f"done: {len(todo) - failed} summarised, {failed} failed; {tokens}; about ${cost:.2f} at Haiku prices")


if __name__ == "__main__":
    main()
