"""Tie-aware ranking metrics and the dev / unseen split (docs/eval-protocol.md, sections 2 and 3).

`datagen/scoring.py` `ranking()` breaks score ties by alert id, which is arbitrary, and the drafter's
risk score moves in steps of 5. This module scores the same quantities with ties ordered in the best
case (crimes first within a tie) and in the worst case (crimes last), so every rank-based figure is a
range. AUC counts ties half and has no range. Definitions match `scoring.ranking()`; on scores
without ties best, worst and `scoring.ranking()` agree (analyzer/test_scoring.py checks it).

Scores are `alert_id -> number` (higher = more urgent); crime is positive, everything else negative.
"Scores by queue" is `{queue_no: {alert_id: score}}`.
"""
import csv
import math
import os
from collections import defaultdict

import config as K


def positions(scores, lab, mode):
    """1-based position of every alert. mode: 'best' (crimes first within a tie), 'worst' (crimes
    last) or 'mid' (every alert of a tie group gets the group's mean position)."""
    groups = defaultdict(list)
    for k, v in scores.items():
        groups[v].append(k)
    pos, start = {}, 1
    for v in sorted(groups, reverse=True):
        g = sorted(groups[v])
        if mode == "mid":
            for k in g:
                pos[k] = start + (len(g) - 1) / 2
        else:
            crimes = [k for k in g if lab[k] == "crime"]
            rest = [k for k in g if lab[k] != "crime"]
            for i, k in enumerate(crimes + rest if mode == "best" else rest + crimes):
                pos[k] = start + i
        start += len(g)
    return pos


def auc(scores, lab):
    """Crime against everything else, ties count half; None when one side is empty."""
    pos = [k for k in scores if lab[k] == "crime"]
    neg = [k for k in scores if lab[k] != "crime"]
    if not pos or not neg:
        return None
    return sum((scores[x] > scores[y]) + 0.5 * (scores[x] == scores[y]) for x in pos for y in neg) / (len(pos) * len(neg))


def _metrics(pos, lab, n):
    pr = sorted(p for k, p in pos.items() if lab[k] == "crime")
    p = len(pr)
    top = max(1, math.ceil(n / 10))
    return {"average_precision": sum((j + 1) / r for j, r in enumerate(pr)) / p,
            "crimes_in_top_decile": sum(1 for r in pr if r <= top), "top_decile_size": top,
            "share_reviewed_to_find_all_crimes": pr[-1] / n,
            "share_reviewed_to_find_80pct": pr[math.ceil(0.8 * p) - 1] / n,
            "crime_positions": pr}


def _scope(scores, lab):
    n = len(scores)
    crimes = sum(1 for k in scores if lab[k] == "crime")
    out = {"alerts": n, "crimes": crimes, "auc": None if auc(scores, lab) is None else round(auc(scores, lab), 3)}
    if crimes:
        for mode in ("best", "worst"):
            out[mode] = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in _metrics(positions(scores, lab, mode), lab, n).items()}
    return out


def pooled_scores(scores_by_queue, lab, mode):
    """Score = 1 - (within-queue position - 1) / queue size, the within-queue positions taken in `mode`."""
    out = {}
    for sc in scores_by_queue.values():
        n = len(sc)
        for k, p in positions(sc, lab, mode).items():
            out[k] = 1 - (p - 1) / n
    return out


def evaluate(scores_by_queue, lab):
    """{'queue 1': ..., 'queue 2': ..., 'pooled': ...}, each as `_scope`. Pooled ranks within each queue
    first (an analyst works one queue at a time), with ties inside a queue and across queues taken in the
    best or the worst case; its AUC uses mid positions."""
    res = {f"queue {q}": _scope(sc, lab) for q, sc in sorted(scores_by_queue.items()) if sc}
    sc_all = {k for sc in scores_by_queue.values() for k in sc}
    if len([q for q, sc in scores_by_queue.items() if sc]) > 1:
        n = len(sc_all)
        mid = pooled_scores(scores_by_queue, lab, "mid")
        pooled = {"alerts": n, "crimes": sum(1 for k in sc_all if lab[k] == "crime"),
                  "auc": None if auc(mid, lab) is None else round(auc(mid, lab), 3)}
        if pooled["crimes"]:
            for mode in ("best", "worst"):
                ps = pooled_scores(scores_by_queue, lab, mode)
                pooled[mode] = {k: (round(v, 3) if isinstance(v, float) else v)
                                for k, v in _metrics(positions(ps, lab, mode), lab, n).items()}
        res["pooled"] = pooled
    return res


# --- sets (docs/eval-protocol.md section 2) ---
def dev_alert_ids():
    """The queued showcases: the tuning set. Read from showcase.csv, which only picks alerts."""
    with open(os.path.join(K.DATASET, "showcase.csv"), encoding="utf-8", newline="") as f:
        return {r["alert_id"] for r in csv.DictReader(f) if r["alert_id"]}


def split(ids, dev=None):
    """{'dev': ..., 'unseen': ..., 'all': ...} as sets of the given alert ids."""
    dev = dev_alert_ids() if dev is None else dev
    ids = set(ids)
    return {"dev": ids & dev, "unseen": ids - dev, "all": ids}


def restrict(scores_by_queue, ids):
    return {q: {k: v for k, v in sc.items() if k in ids} for q, sc in scores_by_queue.items()}


def rows_for(sources, lab, dev=None):
    """sources: name -> scores by queue. One row per (set, source, scope), sets in the order of the
    protocol's headline first: unseen, dev, all. Scopes with no crime keep their counts and have no metrics."""
    rows = []
    ids = {k for sc in next(iter(sources.values())).values() for k in sc}
    sets = split(ids, dev)
    for set_name in ("unseen", "dev", "all"):
        for name, sbq in sources.items():
            sub = restrict(sbq, sets[set_name])
            for scope, m in evaluate(sub, lab).items():
                rows.append({"set": set_name, "source": name, "scope": scope, **m})
    return rows


def _rng(row, key):
    if "best" not in row:
        return ""
    lo, hi = row["worst"][key], row["best"][key]
    f = (lambda x: f"{x:.3f}") if isinstance(lo, float) else str
    return f(lo) if lo == hi else f"{f(lo)}-{f(hi)}"


def table_md(rows):
    """Markdown table; ranges are worst-best."""
    lines = ["| Set | Source | Scope | Alerts | Crimes | AUC | Average precision | Crimes in top decile (size) | Share reviewed to find all crimes |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        size = r["best"]["top_decile_size"] if "best" in r else ""
        lines.append(f"| {r['set']} | {r['source']} | {r['scope']} | {r['alerts']} | {r['crimes']} | "
                     f"{'' if r['auc'] is None else r['auc']} | {_rng(r, 'average_precision')} | "
                     f"{_rng(r, 'crimes_in_top_decile')}{f' ({size})' if size != '' else ''} | "
                     f"{_rng(r, 'share_reviewed_to_find_all_crimes')} |")
    return "\n".join(lines)
