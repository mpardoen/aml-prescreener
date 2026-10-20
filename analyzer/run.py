"""Draft narratives for queue alerts and save one JSON file per alert.

    .venv/Scripts/python analyzer/run.py S01                # one showcase
    .venv/Scripts/python analyzer/run.py --showcases        # the 11 with a queue alert (S07 has none)
    .venv/Scripts/python analyzer/run.py AL-XXXXXXXXXX ...  # alerts by id
    options: --name RUN (default: date and time), --dry-run (evidence and sources only, no model call)

Showcase ids are resolved to alert ids through showcase.csv; that file is only used to pick
alerts, nothing from it reaches the model. Needs Ollama (legal search) and, unless --dry-run,
Anthropic API credentials (ANTHROPIC_API_KEY or an `ant auth login` profile).
"""
import argparse
import csv
import json
import os
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config as K  # noqa: E402

sys.path.insert(0, K.DATAGEN)
from loader import Fiktivbanken, QUEUE_TIMES  # noqa: E402

import anthropic  # noqa: E402

import draft as D  # noqa: E402
import evidence as E  # noqa: E402
import legal  # noqa: E402


# Errors that would repeat for every alert: stop the run instead of recording each one
FATAL = (anthropic.AuthenticationError, anthropic.PermissionDeniedError, anthropic.NotFoundError,
         anthropic.BadRequestError, anthropic.CredentialsError)


def showcase_alerts():
    with open(os.path.join(K.DATASET, "showcase.csv"), encoding="utf-8", newline="") as f:
        return {r["showcase_id"]: r["alert_id"] for r in csv.DictReader(f) if r["alert_id"]}


def queue_of(alert_id):
    for q in (1, 2):
        if any(a["alert_id"] == alert_id for a in Fiktivbanken(K.DATASET, q).queue()):
            return q
    raise KeyError(alert_id)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("alerts", nargs="*")
    ap.add_argument("--showcases", action="store_true")
    ap.add_argument("--name", default=datetime.now().strftime("%Y%m%d-%H%M"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    sc = showcase_alerts()
    wanted = list(sc) if args.showcases else args.alerts
    if not wanted:
        ap.error("name alerts or showcases, or use --showcases")
    out_dir = os.path.join(K.RUNS, args.name)
    os.makedirs(out_dir, exist_ok=True)
    search = legal.LegalSearch()
    client = None
    if not args.dry_run:
        client = K.client()
    for w in wanted:
        alert_id = sc.get(w, w)
        q = queue_of(alert_id)
        ds = Fiktivbanken(K.DATASET, q)
        ctx, ev = E.build(ds, alert_id)
        date = ctx["alert"]["raised_at"][:10]
        cands = legal.candidates(search, ctx["alert"], ctx["customer"], date, ctx["as_of"])
        rec = {"alert_id": alert_id, "label": w if w in sc else "", "queue": q, "date": date,
               "model": K.MODEL, "effort": K.EFFORT, "prompt_version": D.PROMPT_VERSION, "evidence_version": E.EVIDENCE_VERSION,
               "evidence": ev, "sources": [{k: c[k] for k in ("id", "doc", "ref", "version", "valid_from", "valid_to",
                                                               "kind", "questions")} for c in cands]}
        if client is not None:
            try:
                d, meta = D.draft(client, ev, cands, date)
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
        with open(os.path.join(out_dir, f"{alert_id}.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(rec, f, indent=1, ensure_ascii=False)
        status = rec.get("error") or (f"{rec['draft']['recommendation']}, risk {rec['draft']['risk_score']}, "
                                      f"{len(rec['draft']['citations'])} citations" if "draft" in rec else "dry run")
        print(f"{w} {alert_id} @ {date}: {len(cands)} sources; {status}")
    print(f"saved to {out_dir}")


if __name__ == "__main__":
    main()
