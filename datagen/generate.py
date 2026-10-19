"""Steps 2-6 in order: population, cases, background, rules, alerts. Returns everything in memory
with internal indices; export.py turns it into the published files."""
import json
from dataclasses import dataclass

import alerts as A
import background as B
import cases as K
import config as C
import population as PP
import rules as R


@dataclass
class World:
    P: object
    cases: list
    txs: dict
    alerts: list
    first_seen: dict
    calibration: dict
    calibration_figures: dict = None


class CheckFailed(Exception):
    pass


def require(step, errors):
    if errors:
        raise CheckFailed(f"{step}: {len(errors)} check(s) failed:\n  " + "\n  ".join(errors[:40]))


def injected_by_customer(cases):
    out = {}
    for c in cases:
        out.setdefault(c.cust, []).extend(c.events)
    return out


def run_rules(P, txs):
    A.assign_eids(txs)
    fs = A.first_seen(txs)
    return R.run(P, txs, fs), fs


def generate(log=print):
    calibration = json.load(open(C.CALIBRATION_FILE, encoding="utf-8"))
    P = PP.build()
    cases = K.assign_fixed(P)
    PP.finish(P)
    K.finish_pep(P, cases)
    PP.run_screenings(P)
    require("step 3 population", PP.check(P))
    log(f"step 3: {len(P.customers)} customers, {len(P.accounts)} accounts, {len(P.cps)} counterparties, "
        f"{len(P.pep_list)} PEP list entries, {len(P.screenings)} screenings")
    txs, errs = B.generate(P, injected_by_customer(cases))
    require("step 5 injected cases fit the limits", errs)
    alerts, fs = run_rules(P, txs)
    A.label(alerts, txs, cases)
    bg = A.background_in_queues(alerts)
    need = {}
    for q in (1, 2):
        fixed_legit = sum(1 for c in cases if c.queue == q and c.label == "legitimate")
        need[q] = C.QUEUE_TARGETS[q]["legitimate"] - fixed_legit - bg[q]
        if need[q] < 0:
            raise CheckFailed(f"queue {q}: background alone gives {bg[q]} legitimate alerts, more than the target allows")
    log(f"step 6 (first pass): {len(alerts)} alerts; background alerts in queue batches {bg}; look-alikes to place {need}")
    exclude = {a["cust"] for a in alerts if a["queue"]}
    fillers = K.assign_fillers(P, need, exclude)
    cases += fillers
    only = {c.cust for c in fillers}
    new, errs = B.generate(P, injected_by_customer(fillers), only=only)
    require("step 5 look-alikes fit the limits", errs)
    txs.update(new)
    require("step 4 background", B.check(P, txs, calibration))
    alerts, fs = run_rules(P, txs)
    A.label(alerts, txs, cases)
    A.outcomes(alerts)
    require("step 6 alerts", A.check(alerts, cases, txs))
    cal_errors, cal_figures = A.check_calibration(alerts, txs, calibration)
    require("step 4 channel mix within calibration bands", cal_errors)
    log(f"step 4 calibration: alerted customers {cal_figures}")
    n = sum(len(v) for v in txs.values())
    log(f"steps 4-6: {n} transactions, {len(cases)} cases, {len(alerts)} alerts "
        f"({sum(1 for a in alerts if a['queue'] == 1)} in queue 1, {sum(1 for a in alerts if a['queue'] == 2)} in queue 2)")
    return World(P=P, cases=cases, txs=txs, alerts=alerts, first_seen=fs, calibration=calibration,
                 calibration_figures=cal_figures)


if __name__ == "__main__":
    generate()
