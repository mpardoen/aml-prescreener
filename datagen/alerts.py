"""Step 6 (assembly): label alerts from the injected cases, split them into the two queues and the
history, give history alerts a simulated past outcome, and check the queue composition."""
from collections import Counter
from datetime import date

import config as C
from calendar_se import epoch, local_date
from rng import rng

Q_T = {1: epoch(C.QUEUE_TIMES[0]), 2: epoch(C.QUEUE_TIMES[1])}
S09_RAISED = date(2026, 1, 5)


def assign_eids(txs):
    eid = 0
    for cust in sorted(txs):
        for e in txs[cust]:
            e["eid"] = eid
            eid += 1
    return eid


def first_seen(txs):
    fs = {}
    for evs in txs.values():
        for e in evs:
            if e["cp"] is not None and (e["cp"] not in fs or e["ts"] < fs[e["cp"]]):
                fs[e["cp"]] = e["ts"]
    return fs


def label(alerts, txs, cases):
    """Attach case id, label and queue to each alert."""
    by_eid = {e["eid"]: e for evs in txs.values() for e in evs}
    case_of = {c.cid: c for c in cases}
    pep_case = {c.cust: c for c in cases if c.ctype in ("L6", "L7", "L8")}
    for a in alerts:
        tags = {by_eid[i]["case"] for i in a["tx"] if by_eid[i]["case"]}
        case = None
        if tags:
            # an alert touches one case at most (cases sit on different customers)
            assert len(tags) == 1, (a, tags)
            case = case_of[tags.pop()]
        elif "R6" in a["rules"] and a["cust"] in pep_case:
            pc = pep_case[a["cust"]]
            if a["t"] == Q_T[pc.queue]:
                case = pc
        a["case"] = case.cid if case else ""
        a["label"] = case.label if case else "legitimate"
        a["queue"] = None
        if a["t"] == Q_T[1]:
            a["queue"] = 1
        elif a["t"] == Q_T[2]:
            a["queue"] = 2
        elif a["case"] == "S09" and local_date(a["t"]) == S09_RAISED:
            a["queue"] = 1  # raised 2026-01-05, still unhandled on the queue day
    return alerts


def outcomes(alerts):
    r = rng("alerts/outcomes")
    for a in alerts:
        if a["queue"] is not None:
            a["outcome"] = None
        elif a["label"] == "crime" and a["case"] not in ("S07a",):
            a["outcome"] = "reported"
        else:
            a["outcome"] = "reported" if (not a["case"] and r.random() < C.HISTORY_REPORTED_SHARE) else "closed without report"


def background_in_queues(alerts):
    return {q: sum(1 for a in alerts if a["queue"] == q and not a["case"]) for q in (1, 2)}


def check(alerts, cases, txs):
    errors = []
    by_case = {}
    for a in alerts:
        if a["case"]:
            by_case.setdefault(a["case"], []).append(a)
    for q, target in C.QUEUE_TARGETS.items():
        qa = [a for a in alerts if a["queue"] == q]
        cnt = Counter(a["label"] for a in qa)
        got = {"crime": cnt["crime"], "review needed": cnt["review needed"], "legitimate": cnt["legitimate"], "total": len(qa)}
        if got != target:
            errors.append(f"queue {q}: composition {got}, expected {target}")
        if len({a["cust"] for a in qa}) != len(qa):
            errors.append(f"queue {q}: a customer has two alerts")
    pep = sum(1 for a in alerts if a["queue"] and "R6" in a["rules"])
    if pep != C.PEP_ALERTS_TOTAL:
        errors.append(f"PEP alerts in the queues: {pep}, expected {C.PEP_ALERTS_TOTAL}")
    for c in cases:
        mine = by_case.get(c.cid, [])
        queued = [a for a in mine if a["queue"]]
        if c.never_alerted:
            if mine:
                errors.append(f"case {c.cid}: expected no alert, got {[(local_date(a['t']), list(a['rules'])) for a in mine]}")
            continue
        if c.queue:
            if len(queued) != 1 or queued[0]["queue"] != c.queue:
                errors.append(f"case {c.cid}: expected one alert in queue {c.queue}, got {[(a['queue'], local_date(a['t'])) for a in queued]}")
            else:
                got = set(queued[0]["rules"])
                if c.showcase and got != c.rules or not c.showcase and not c.rules <= got:
                    errors.append(f"case {c.cid}: rules {sorted(got)}, expected {sorted(c.rules)}")
                if c.cid != "S09" and queued[0]["t"] != Q_T[c.queue]:
                    errors.append(f"case {c.cid}: alert at the wrong batch")
        hist = [a for a in mine if not a["queue"]]
        for d, rules in c.history_rules:
            if not any(local_date(a["t"]) == d and rules <= set(a["rules"]) for a in hist):
                errors.append(f"case {c.cid}: expected history alert {sorted(rules)} on {d}, got "
                              f"{[(local_date(a['t']), list(a['rules'])) for a in hist]}")
        extra = [a for a in hist if not any(local_date(a["t"]) == d for d, _ in c.history_rules)]
        if extra:
            errors.append(f"case {c.cid}: unexpected history alerts {[(local_date(a['t']), list(a['rules'])) for a in extra]}")
    # S07: the queue-day pattern is suppressed by its December R2 alert
    s07 = next(c for c in cases if c.cid == "S07")
    s07a = [a for a in alerts if a["case"] == "S07a" and "R2" in a["rules"]]
    if not s07a or any(a["cust"] == s07.cust and a["queue"] for a in alerts):
        errors.append("S07: suppressing history alert missing, or a queue alert exists")
    s09 = [a for a in alerts if a["case"] == "S09"]
    if len(s09) != 1 or local_date(s09[0]["t"]) != S09_RAISED or s09[0]["queue"] != 1:
        errors.append(f"S09: expected one open alert raised {S09_RAISED}")
    return errors


SYNTH_TYPE = {"card": "Card", "atm": "Cash", "cash_deposit": "Cash", "deposit_machine": "Cash",
              "international": "International"}


def calibration_figures(alerts, txs):
    """365-day history of each queue alert's customer, in SynthAML's terms."""
    counts, mix = [], Counter()
    for a in alerts:
        if not a["queue"]:
            continue
        evs = [e for e in txs[a["cust"]] if a["t"] - C.HISTORY_DAYS * 86400 <= e["ts"] < a["t"]]
        counts.append(len(evs))
        for e in evs:
            mix[SYNTH_TYPE.get(e["channel"], "Wire")] += 1
    total = sum(mix.values())
    counts.sort()
    return {"median_transactions_365d": counts[len(counts) // 2],
            "channel_mix_pooled": {k: round(mix[k] / total, 4) for k in ("Card", "Cash", "International", "Wire")}}


def check_calibration(alerts, txs, cal):
    """Alerted customers' history against SynthAML: median count inside SynthAML's 5th-95th
    percentile, pooled channel shares inside its per-customer 5th-95th percentile band."""
    got = calibration_figures(alerts, txs)
    errors = []
    t = cal["transactions_per_alerted_customer_365d"]
    if not t["p05"] <= got["median_transactions_365d"] <= t["p95"]:
        errors.append(f"median transactions per alerted customer {got['median_transactions_365d']} outside [{t['p05']}, {t['p95']}]")
    for k, share in got["channel_mix_pooled"].items():
        band = cal["channel_mix_per_customer"][k]
        if not band["p05"] <= share <= band["p95"]:
            errors.append(f"channel share {k} {share} outside SynthAML band [{band['p05']}, {band['p95']}]")
    return errors, got
