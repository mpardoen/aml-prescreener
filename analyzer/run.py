"""Draft narratives for queue alerts and save one JSON file per alert.

    .venv/Scripts/python analyzer/run.py S01                # one showcase
    .venv/Scripts/python analyzer/run.py --showcases        # the 11 with a queue alert (S07 has none)
    .venv/Scripts/python analyzer/run.py AL-XXXXXXXXXX ...  # alerts by id
    .venv/Scripts/python analyzer/run.py --queue all        # every alert of queue 1, 2 or both
    options: --name RUN (default: date and time), --dry-run (evidence and sources only, no model call),
             --repeat N (N runs named RUN-r1 .. RUN-rN; N=1 keeps the name RUN),
             --workers K (draft K alerts in parallel; evidence and legal search stay sequential)

Resume: running the same command again skips alerts whose JSON already holds a `draft` and
retries those that hold an `error` (or, after a dry run, no draft). A record that holds a draft is
never overwritten, not even by a dry run. Each run folder gets `run.json` with the totals: alerts,
drafted, skipped, errors, input and output tokens (over every record in the folder), and the
wall-clock time of this invocation.

Showcase ids are resolved to alert ids through showcase.csv; that file is only used to pick
alerts and to label them, nothing from it reaches the model. Needs Ollama (legal search) and,
unless --dry-run, Anthropic API credentials (the OS keyring or ANTHROPIC_API_KEY, see config.py).
"""
import argparse
import csv
import glob
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config as K  # noqa: E402

sys.path.insert(0, K.DATAGEN)
from loader import Fiktivbanken  # noqa: E402

import anthropic  # noqa: E402

import draft as D  # noqa: E402
import evidence as E  # noqa: E402
import legal  # noqa: E402


# Errors that would repeat for every alert: stop the run instead of recording each one
FATAL = (anthropic.AuthenticationError, anthropic.PermissionDeniedError, anthropic.NotFoundError,
         anthropic.BadRequestError, anthropic.CredentialsError)

_DATASETS = {}
_QUEUE_OF = {}


def dataset(q):
    if q not in _DATASETS:
        _DATASETS[q] = Fiktivbanken(K.DATASET, q)
    return _DATASETS[q]


def showcase_alerts():
    with open(os.path.join(K.DATASET, "showcase.csv"), encoding="utf-8", newline="") as f:
        return {r["showcase_id"]: r["alert_id"] for r in csv.DictReader(f) if r["alert_id"]}


def alerts_of_queue(q):
    """Alert ids of every alert in queue q (1 or 2), through the loader, in its order."""
    ids = [a["alert_id"] for a in dataset(q).queue()]
    for i in ids:
        _QUEUE_OF[i] = q
    return ids


def queue_of(alert_id):
    if alert_id not in _QUEUE_OF:
        for q in (1, 2):
            alerts_of_queue(q)
    if alert_id not in _QUEUE_OF:
        raise KeyError(alert_id)
    return _QUEUE_OF[alert_id]


def select(alerts, showcases, queue):
    """The (label, alert_id) pairs to run, in order and without duplicates. The label is the showcase
    id for a showcase alert, otherwise empty."""
    sc = showcase_alerts()
    by_alert = {a: s for s, a in sc.items()}
    ids = []
    if showcases:
        ids += list(sc.values())
    ids += [sc.get(a, a) for a in alerts]
    if queue:
        for q in (1, 2) if queue == "all" else (int(queue),):
            ids += alerts_of_queue(q)
    seen, out = set(), []
    for a in ids:
        if a not in seen:
            seen.add(a)
            out.append((by_alert.get(a, ""), a))
    return out


def run_names(name, repeat):
    return [name] if repeat == 1 else [f"{name}-r{i}" for i in range(1, repeat + 1)]


def record_path(out_dir, alert_id):
    return os.path.join(out_dir, f"{alert_id}.json")


def has_draft(out_dir, alert_id):
    path = record_path(out_dir, alert_id)
    if not os.path.exists(path):
        return False
    try:
        with open(path, encoding="utf-8") as f:
            return "draft" in json.load(f)
    except (OSError, ValueError):
        return False  # a half-written file is retried


def prepare(search, label, alert_id):
    """Evidence pack and legal sources for one alert (no model call). Returns (record, candidates)."""
    q = queue_of(alert_id)
    ctx, ev = E.build(dataset(q), alert_id)
    date = ctx["alert"]["raised_at"][:10]
    cands = legal.candidates(search, ctx["alert"], ctx["customer"], date, ctx["as_of"])
    rec = {"alert_id": alert_id, "label": label, "queue": q, "date": date,
           "model": K.MODEL, "effort": K.EFFORT, "prompt_version": D.PROMPT_VERSION, "evidence_version": E.EVIDENCE_VERSION,
           "evidence": ev, "sources": [{k: c[k] for k in ("id", "doc", "ref", "version", "valid_from", "valid_to",
                                                           "kind", "questions")} for c in cands]}
    return rec, cands


def draft_into(client, rec, cands):
    """Ask the model for the draft and put it, or the error, into rec. Fatal errors propagate."""
    try:
        d, meta = D.draft(client, rec["evidence"], cands, rec["date"])
        ids = {c["id"]: c for c in cands}
        rec["draft"] = d.model_dump()
        rec["citations_resolved"] = [
            dict(source_id=x.source_id, supports=x.supports,
                 **({k: ids[x.source_id][k] for k in ("doc", "ref", "version", "valid_from", "valid_to")}
                    if x.source_id in ids else {"unknown_id": True}))
            for x in d.citations]
        rec["meta"] = {"request_id": meta["request_id"], "usage": meta["usage"]}
    except FATAL:
        raise
    except Exception as e:  # keep the run going; record what failed
        rec["error"] = f"{type(e).__name__}: {e}"
    return rec


def save(out_dir, rec):
    with open(record_path(out_dir, rec["alert_id"]), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, indent=1, ensure_ascii=False)


def report(label, rec, n_sources):
    status = rec.get("error") or (f"{rec['draft']['recommendation']}, risk {rec['draft']['risk_score']}, "
                                  f"{len(rec['draft']['citations'])} citations" if "draft" in rec else "dry run")
    print(f"{label or rec['alert_id']} {rec['alert_id']} @ {rec['date']}: {n_sources} sources; {status}", flush=True)


def totals(out_dir):
    """Token totals and error count over every alert record in the folder."""
    tin = tout = errors = drafted = 0
    for path in glob.glob(os.path.join(out_dir, "AL-*.json")):
        with open(path, encoding="utf-8") as f:
            r = json.load(f)
        usage = (r.get("meta") or {}).get("usage") or {}
        tin += usage.get("input_tokens", 0)
        tout += usage.get("output_tokens", 0)
        errors += "error" in r
        drafted += "draft" in r
    return {"records": len(glob.glob(os.path.join(out_dir, "AL-*.json"))), "with_draft": drafted,
            "errors": errors, "input_tokens": tin, "output_tokens": tout}


def run_one(name, targets, search, client, workers=1):
    """Run (or resume) one run folder. Returns the contents written to run.json."""
    out_dir = os.path.join(K.RUNS, name)
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    skipped = 0
    todo = []
    for label, alert_id in targets:
        if has_draft(out_dir, alert_id):
            skipped += 1
        else:
            todo.append((label, alert_id))
    if skipped:
        print(f"{name}: {skipped} alerts already drafted, skipped")
    attempted = 0
    if workers <= 1 or client is None:
        for label, alert_id in todo:
            rec, cands = prepare(search, label, alert_id)
            if client is not None:
                draft_into(client, rec, cands)
            save(out_dir, rec)
            attempted += 1
            report(label, rec, len(cands))
    else:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {}
            try:
                for label, alert_id in todo:
                    rec, cands = prepare(search, label, alert_id)
                    futs[ex.submit(draft_into, client, rec, cands)] = (label, len(cands))
                for fut in as_completed(futs):
                    rec = fut.result()
                    label, n = futs[fut]
                    save(out_dir, rec)
                    attempted += 1
                    report(label, rec, n)
            except BaseException:
                ex.shutdown(wait=True, cancel_futures=True)
                raise
    summary = {"name": name, "dry_run": client is None, "alerts_selected": len(targets), "attempted_now": attempted,
               "skipped_already_drafted": skipped, **totals(out_dir), "wall_seconds_this_invocation": round(time.time() - t0, 1),
               "model": K.MODEL, "effort": K.EFFORT, "prompt_version": D.PROMPT_VERSION,
               "evidence_version": E.EVIDENCE_VERSION, "workers": workers,
               "updated": datetime.now().isoformat(timespec="seconds")}
    with open(os.path.join(out_dir, "run.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=1)
    print(f"{name}: {summary['with_draft']} drafts, {summary['errors']} errors, {summary['input_tokens']} input / "
          f"{summary['output_tokens']} output tokens, {summary['wall_seconds_this_invocation']} s; saved to {out_dir}")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("alerts", nargs="*")
    ap.add_argument("--showcases", action="store_true")
    ap.add_argument("--queue", choices=["1", "2", "all"], help="every alert of queue 1, 2 or both")
    ap.add_argument("--name", default=datetime.now().strftime("%Y%m%d-%H%M"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--workers", type=int, default=1)
    args = ap.parse_args()
    if args.repeat < 1 or args.workers < 1:
        ap.error("--repeat and --workers must be at least 1")
    targets = select(args.alerts, args.showcases, args.queue)
    if not targets:
        ap.error("name alerts or showcases, or use --showcases or --queue")
    search = legal.LegalSearch()
    client = None if args.dry_run else K.client()
    results = [run_one(n, targets, search, client, args.workers) for n in run_names(args.name, args.repeat)]
    if len(results) > 1:
        print(f"all {len(results)} runs: {sum(r['errors'] for r in results)} errors, "
              f"{sum(r['input_tokens'] for r in results)} input / {sum(r['output_tokens'] for r in results)} output tokens")


if __name__ == "__main__":
    main()
