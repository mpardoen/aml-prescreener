"""Score several repeats of a run together (docs/eval-protocol.md).

    .venv/Scripts/python analyzer/score_runs.py RUN-r1 RUN-r2 RUN-r3 [--out NAME]

Reads the alert records of each run folder (and the claims_<alert>.json caches that
`score_run.py` leaves there, if present), and writes `summary.md` and `summary.json` to
`<RUNS>/NAME/` (default: the first run's name without its -rN, plus `-summary`).

Contents: ranking on the mean risk score of the repeats, on each single repeat and as a range over
the repeats, per queue and pooled, for the unseen set (headline), the dev set and all alerts, next
to B0 and B1; crimes and other alerts escalated per repeat and by majority (more than half of the
repeats); the alerts whose recommendation differs between repeats; faithfulness per repeat and
pooled; cited-id checks and, on the showcases, the gold citations. Ranking needs a draft for every
alert of the queue in at least one repeat; a queue that is not covered is left out and listed under
failures. Ties in the risk score are shown as worst-best ranges (analyzer/ranking.py).

summary.json layout (all counts are integers, shares and AUC are rounded to 3 decimals):
  runs                 list of run names, in the order given
  ranking              list of rows {set, source, scope, alerts, crimes, auc, best, worst}. set is
                       "unseen" | "dev" | "all"; source is "mean of N repeats", a run name, or a
                       baseline; scope is "queue 1" | "queue 2" | "pooled". best and worst (absent when the
                       scope has no crime) hold average_precision, crimes_in_top_decile,
                       top_decile_size, share_reviewed_to_find_all_crimes, share_reviewed_to_find_80pct,
                       crime_positions, for ties ordered for / against the crimes.
  ranking_repeat_range list of {set, scope, auc, average_precision, crimes_in_top_decile,
                       share_reviewed_to_find_all_crimes}; each value is [lowest, highest] over the
                       repeats, taking the worst case of every repeat for the lowest and the best case
                       for the highest.
  escalation           {set: {per_repeat: {run: {crimes, crimes_escalated, others, others_escalated}},
                       majority: {crimes, crimes_escalated, others, others_escalated}}}
  flips                list of {alert, label, set, queue, recommendation: {run: rec}, risk: {run: score}}
  faithfulness         null when no claims were extracted, else {set: {per_repeat: {run: {claims,
                       supported, contradicted, uncheckable}}, pooled: {...}}} with counts
  citations            {set: {cited_ids, resolved, in_force}} summed over repeats, and "gold" with
                       {required, required_cited, required_offered, cited, cited_correct, unknown_ids}
                       summed over the showcases and repeats
  failures             list of {run, alert, error} for records without a draft, and uncovered queues
"""
import argparse
import glob
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config as K  # noqa: E402

sys.path.insert(0, K.DATAGEN)
import scoring as S  # noqa: E402
from loader import Fiktivbanken  # noqa: E402

import ranking as RK  # noqa: E402
import score_run as SR  # noqa: E402

SETS = ("unseen", "dev", "all")


def load_run(name):
    run_dir = name if os.path.isdir(name) else os.path.join(K.RUNS, name)
    recs = {}
    for p in sorted(glob.glob(os.path.join(run_dir, "AL-*.json"))):
        with open(p, encoding="utf-8") as f:
            r = json.load(f)
        recs[r["alert_id"]] = r
    return run_dir, recs


def mean_scores(per_run, qids):
    """alert -> mean risk over the repeats that have a draft for it; only alerts with at least one."""
    out = {}
    for q, ids in qids.items():
        for a in ids:
            vals = [recs[a]["draft"]["risk_score"] for recs in per_run.values() if a in recs and "draft" in recs[a]]
            if vals:
                out[a] = sum(vals) / len(vals)
    return out


def covered(scores, qids):
    return {q: {a: scores[a] for a in ids} for q, ids in qids.items() if all(a in scores for a in ids)}


def repeat_range(rows, runs):
    out = []
    keys = sorted({(r["set"], r["scope"]) for r in rows})
    for st, scope in keys:
        rs = [r for r in rows if r["set"] == st and r["scope"] == scope and r["source"] in runs and "best" in r]
        if not rs:
            continue
        item = {"set": st, "scope": scope, "auc": [min(r["auc"] for r in rs), max(r["auc"] for r in rs)]}
        for k in ("average_precision", "crimes_in_top_decile", "share_reviewed_to_find_all_crimes"):
            item[k] = [min(r["worst"][k] for r in rs), max(r["best"][k] for r in rs)]
        out.append(item)
    return out


def escalation(per_run, lab, sets):
    res = {}
    n_runs = len(per_run)

    def count(ids, escalated):
        crimes = [a for a in ids if lab[a] == "crime"]
        others = [a for a in ids if lab[a] != "crime"]
        return {"crimes": len(crimes), "crimes_escalated": sum(1 for a in crimes if escalated(a)),
                "others": len(others), "others_escalated": sum(1 for a in others if escalated(a))}
    for st in SETS:
        res[st] = {"per_repeat": {}, "majority": None}
        for name, recs in per_run.items():
            ids = [a for a in sets[st] if a in recs and "draft" in recs[a]]
            res[st]["per_repeat"][name] = count(ids, lambda a, recs=recs: SR.recommendation(recs[a]["draft"]) == "escalate")
        ids = [a for a in sets[st] if any(a in recs and "draft" in recs[a] for recs in per_run.values())]
        res[st]["majority"] = count(ids, lambda a: 2 * sum(1 for recs in per_run.values() if a in recs and "draft" in recs[a]
                                                           and SR.recommendation(recs[a]["draft"]) == "escalate") > n_runs)
    return res


def flips(per_run, lab, sets):
    out = []
    for a in sorted(sets["all"]):
        recs = {n: r[a]["draft"] for n, r in per_run.items() if a in r and "draft" in r[a]}
        if len({SR.recommendation(d) for d in recs.values()}) > 1:
            out.append({"alert": a, "label": lab[a], "set": "dev" if a in sets["dev"] else "unseen",
                        "queue": next(r[a]["queue"] for r in per_run.values() if a in r),
                        "recommendation": {n: SR.recommendation(d) for n, d in recs.items()},
                        "risk": {n: d["risk_score"] for n, d in recs.items()}})
    return out


def faithfulness(per_run, run_dirs, facts, sets):
    res, any_claims = {st: {"per_repeat": {}, "pooled": Counter()} for st in SETS}, False
    for name, recs in per_run.items():
        counts = {st: Counter() for st in SETS}
        for a, rec in recs.items():
            cache = os.path.join(run_dirs[name], f"claims_{a}.json")
            if "draft" not in rec or not os.path.exists(cache):
                continue
            with open(cache, encoding="utf-8") as f:
                cl = json.load(f)
            claims = [{"alert_id": a, "fact": c["fact"], "value": c["value"], "approx": c["approx"], "quote": c["quote"]}
                      for c in cl["claims"]]
            verdicts, _ = S.score_claims(facts, claims)
            any_claims = True
            for st in SETS:
                if a in sets[st]:
                    counts[st].update(v["verdict"] for v in verdicts)
                    counts[st]["claims"] += len(verdicts)
        for st in SETS:
            res[st]["per_repeat"][name] = {k: counts[st][k] for k in ("claims", "supported", "contradicted", "uncheckable")}
            res[st]["pooled"].update(counts[st])
    if not any_claims:
        return None
    for st in SETS:
        res[st]["pooled"] = {k: res[st]["pooled"][k] for k in ("claims", "supported", "contradicted", "uncheckable")}
    return res


def citations(per_run, sets, show):
    res = {st: {"cited_ids": 0, "resolved": 0, "in_force": 0} for st in SETS}
    gold = Counter()
    for recs in per_run.values():
        for a, rec in recs.items():
            if "draft" not in rec:
                continue
            cr = rec.get("citations_resolved", [])
            n = len(cr)
            ok = sum(1 for c in cr if "doc" in c)
            inf = sum(1 for c in cr if "doc" in c and c["valid_from"] <= rec["date"] <= (c["valid_to"] or "9999-12-31"))
            for st in SETS:
                if a in sets[st]:
                    res[st]["cited_ids"] += n
                    res[st]["resolved"] += ok
                    res[st]["in_force"] += inf
            if a in show:
                c = SR.citation_score(rec, json.loads(show[a]["expected_citations"]))
                for k in ("required", "required_cited", "required_offered", "cited", "cited_correct", "unknown_ids"):
                    gold[k] += c[k]
    res["gold"] = {k: gold[k] for k in ("required", "required_cited", "required_offered", "cited", "cited_correct", "unknown_ids")}
    return res


def fr(c, key, total):
    return f"{c[key]}/{c[total]}"


def markdown(s):
    n = len(s["runs"])
    L = [f"# Summary of {n} repeats: {', '.join(s['runs'])}", "",
         "Headline = the unseen set; dev alerts were used for tuning (docs/eval-protocol.md). Ranges are worst-best with "
         "score ties ordered against and for the crimes."]
    if s["ranking"]:
        L += ["", "## Ranking", "", RK.table_md(s["ranking"]), "", "### Range over the repeats", "",
              "| Set | Scope | AUC | Average precision | Crimes in top decile | Share reviewed to find all crimes |", "|---|---|---|---|---|---|"]
        for r in s["ranking_repeat_range"]:
            f = lambda v: f"{v[0]:.3f}-{v[1]:.3f}" if isinstance(v[0], float) else f"{v[0]}-{v[1]}"  # noqa: E731
            L.append(f"| {r['set']} | {r['scope']} | {f(r['auc'])} | {f(r['average_precision'])} | "
                     f"{f(r['crimes_in_top_decile'])} | {f(r['share_reviewed_to_find_all_crimes'])} |")
    L += ["", "## Escalation", "", "| Set | Repeat | Crimes escalated | Other alerts escalated |", "|---|---|---|---|"]
    for st in SETS:
        e = s["escalation"][st]
        for name, c in e["per_repeat"].items():
            L.append(f"| {st} | {name} | {fr(c, 'crimes_escalated', 'crimes')} | {fr(c, 'others_escalated', 'others')} |")
        c = e["majority"]
        L.append(f"| {st} | **majority** | {fr(c, 'crimes_escalated', 'crimes')} | {fr(c, 'others_escalated', 'others')} |")
    L += ["", f"## Alerts whose recommendation differs between repeats ({len(s['flips'])})", ""]
    if s["flips"]:
        L += ["| Alert | Label | Set | Queue | Recommendations | Risk |", "|---|---|---|---|---|---|"]
        for f in s["flips"]:
            L.append(f"| {f['alert']} | {f['label']} | {f['set']} | {f['queue']} | "
                     + ", ".join(f"{k}: {v}" for k, v in f["recommendation"].items()) + " | "
                     + ", ".join(str(v) for v in f["risk"].values()) + " |")
    else:
        L.append("None.")
    L += ["", "## Faithfulness", ""]
    if s["faithfulness"]:
        L += [f"Claims are extracted by the same small model as the drafter and scored by {S.SCORER_VERSION}; "
              "`docs/results/claim-audit.md` (task C1) audits the contradicted ones.", "",
              "| Set | Repeat | Claims | Supported | Contradicted | Uncheckable |", "|---|---|---|---|---|---|"]
        for st in SETS:
            rows = list(s["faithfulness"][st]["per_repeat"].items()) + [("**pooled**", s["faithfulness"][st]["pooled"])]
            for name, c in rows:
                t = c["claims"] or 1
                L.append(f"| {st} | {name} | {c['claims']} | {c['supported'] / t:.1%} | {c['contradicted'] / t:.1%} | {c['uncheckable'] / t:.1%} |")
    else:
        L.append("No claims extracted yet: run `score_run.py` on each repeat first.")
    L += ["", "## Citations", "", "| Set | Cited ids (all repeats) | Resolve to an offered source | In force on the alert's date |", "|---|---|---|---|"]
    for st in SETS:
        c = s["citations"][st]
        L.append(f"| {st} | {c['cited_ids']} | {fr(c, 'resolved', 'cited_ids')} | {fr(c, 'in_force', 'cited_ids')} |")
    g = s["citations"]["gold"]
    L += ["", f"Showcases against the gold list, summed over the repeats: required cited {g['required_cited']}/{g['required']} "
          f"(offered by the search {g['required_offered']}/{g['required']}), citations in gold {g['cited_correct']}/{g['cited']}, "
          f"unknown ids {g['unknown_ids']}."]
    L += ["", f"## Failures ({len(s['failures'])})", ""]
    L += [f"- {f['run']} {f['alert']}: {f['error']}" for f in s["failures"]] or ["None."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out")
    args = ap.parse_args()
    per_run, run_dirs = {}, {}
    for r in args.runs:
        d, recs = load_run(r)
        name = os.path.basename(os.path.normpath(d))
        per_run[name], run_dirs[name] = recs, d
    lab, facts = S.labels(K.DATASET), S.load_facts(K.DATASET)
    show = {r["alert_id"]: r for r in SR.read_csv("showcase.csv") if r["alert_id"]}
    qids = {q: [a["alert_id"] for a in Fiktivbanken(K.DATASET, q).queue()] for q in (1, 2)}
    all_ids = [a for ids in qids.values() for a in ids]
    sets = RK.split(all_ids)
    failures = [{"run": n, "alert": a, "error": r.get("error", "no draft")} for n, recs in per_run.items()
                for a, r in recs.items() if "draft" not in r]
    n = len(per_run)
    sources = {}
    mean = covered(mean_scores(per_run, qids), qids)
    for q in qids:
        if q not in mean:
            failures.append({"run": "all", "alert": f"queue {q}", "error": "no draft in any repeat for some alerts: queue left out of the ranking"})
    if mean:
        sources[f"mean of {n} repeats"] = mean
        for name, recs in per_run.items():
            one = covered({a: r["draft"]["risk_score"] for a, r in recs.items() if "draft" in r}, qids)
            if one:
                sources[name] = one
        sources["B0 rules only"] = {q: S.b0(Fiktivbanken(K.DATASET, q)) for q in mean}
        sources["B1 declared fields"] = {q: S.b1(Fiktivbanken(K.DATASET, q)) for q in mean}
    rows = RK.rows_for(sources, lab) if sources else []
    summary = {"runs": list(per_run), "ranking": rows, "ranking_repeat_range": repeat_range(rows, set(per_run)),
               "escalation": escalation(per_run, lab, sets), "flips": flips(per_run, lab, sets),
               "faithfulness": faithfulness(per_run, run_dirs, facts, sets), "citations": citations(per_run, sets, show),
               "failures": failures}
    out = args.out or (re.sub(r"-r\d+$", "", list(per_run)[0]) + "-summary")
    out_dir = os.path.join(K.RUNS, out)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=1, ensure_ascii=False)
    text = markdown(summary)
    with open(os.path.join(out_dir, "summary.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(text)
    print(f"saved to {out_dir}")


if __name__ == "__main__":
    main()
