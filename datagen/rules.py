"""Step 6 (engine): R1-R6 as Fiktivbanken's monitoring system runs them.

Rules run at 06:00 on every banking day inside a window and look at everything up to that moment.
A rule fires only when at least one of its triggering transactions (or the screening, for R6)
falls in the batch period, so the same pattern does not fire again on later days. All rules that
fire for one customer in one batch form one alert.
"""
from bisect import bisect_left, bisect_right
from collections import deque

import config as C
from calendar_se import batch_period, batch_times, epoch, to_epoch

DAY = 86400
P1, P2, P3, P4, P5 = (C.RULES[k]["params"] for k in ("R1", "R2", "R3", "R4", "R5"))
CASH_IN = {"cash_deposit", "deposit_machine"}


def initiated(e):
    """Customer-initiated activity (R4): anything the customer starts. Incoming payments and
    direct debits are not."""
    if e["dir"] == "out":
        return e["channel"] != "autogiro"
    return e["channel"] in CASH_IN


def sek(x):
    return round(x / 100, 2)


class CustomerRules:
    def __init__(self, cust, events, first_seen, window_starts, onboarding_ts):
        self.cust = cust
        self.cust_onboard = onboarding_ts
        ext = [e for e in events if e["own"] is None]
        self.ext = sorted(ext, key=lambda e: (e["ts"], e["eid"]))
        self.ts = [e["ts"] for e in self.ext]
        self.first_seen = first_seen
        self.window_starts = window_starts
        self.last_fire = {}
        self.reactivations = self._reactivations()
        self.r4_done = set()

    def _reactivations(self):
        """Initiated events preceded by at least 180 days without initiated activity, the gap
        observed inside the window (it starts no earlier than the window start or onboarding)."""
        out = []
        prev = {}
        for e in self.ext:
            if not initiated(e):
                continue
            w = 0 if e["ts"] < self.window_starts[1] else 1
            start = prev.get(w, max(self.window_starts[w], self.cust_onboard))
            if e["ts"] - start >= P4["dormant_days"] * DAY:
                out.append((e["ts"], e["ts"] - start))
            prev[w] = e["ts"]
        return out

    def slice(self, a, b):
        """External events with a < ts <= b."""
        return self.ext[bisect_right(self.ts, a):bisect_right(self.ts, b)]

    def cooled(self, rule, t, days):
        last = self.last_fire.get(rule)
        return last is None or t - last >= days * DAY

    def evaluate(self, t, p0):
        fired = {}
        period = self.slice(p0, t)
        if not period:
            return fired
        in_period = lambda evs: any(p0 < e["ts"] <= t for e in evs)
        # R1
        if self.cooled("R1", t, P1["cooldown_days"]):
            deps = [e for e in self.slice(t - P1["window_days"] * DAY, t) if e["dir"] == "in" and e["channel"] in CASH_IN
                    and P1["amount_min"] * 100 <= e["amount"] <= P1["amount_max"] * 100]
            if len(deps) >= P1["min_count"] and in_period(deps):
                fired["R1"] = (deps, {"deposits_in_band": len(deps), "sum_sek": sek(sum(e["amount"] for e in deps)),
                                      "band_sek": [P1["amount_min"], P1["amount_max"]], "window_days": P1["window_days"]})
        # R2 (suppressed for 6 months after an R2 alert: the built-in defect)
        if self.cooled("R2", t, P2["suppression_days"]):
            sw = [e for e in self.slice(t - P2["window_days"] * DAY, t) if e["dir"] == "in" and e["channel"] == "swish"]
            senders = {e["cp"] for e in sw}
            if len(sw) >= P2["min_count"] and len(senders) >= P2["min_senders"] and in_period(sw):
                fired["R2"] = (sw, {"receipts": len(sw), "senders": len(senders), "sum_sek": sek(sum(e["amount"] for e in sw)),
                                    "window_days": P2["window_days"]})
        # R3
        if self.cooled("R3", t, P3["cooldown_days"]):
            win = self.slice(t - P3["window_days"] * DAY, t)
            inflow = sum(e["amount"] for e in win if e["dir"] == "in")
            if inflow >= P3["min_inflow"] * 100:
                fwd, used_in, used_out = self._forwarded(win)
                share = fwd / inflow
                trig = used_in + used_out
                if share >= P3["min_share"] and in_period(trig):
                    fired["R3"] = (sorted(trig, key=lambda e: (e["ts"], e["eid"])),
                                   {"inflow_7d_sek": sek(inflow), "forwarded_within_24h_sek": sek(fwd),
                                    "share": round(share, 4), "window_days": P3["window_days"]})
        # R4
        for rts, gap in self.reactivations:
            if t - P4["turnover_days"] * DAY < rts <= t and rts not in self.r4_done:
                win = self.slice(t - P4["turnover_days"] * DAY, t)
                turnover = sum(e["amount"] for e in win)
                if turnover >= P4["min_turnover"] * 100 and in_period(win):
                    self.r4_done.add(rts)
                    fired["R4"] = ([e for e in win if e["ts"] >= rts or e["dir"] == "in"],
                                   {"dormant_days": gap // DAY, "turnover_30d_sek": sek(turnover),
                                    "turnover_days": P4["turnover_days"]})
                    break
        # R5
        r5 = [e for e in period if e["dir"] == "out" and e["channel"] == "international"
              and e["amount"] >= P5["min_amount"] * 100 and e["ts"] - self.first_seen[e["cp"]] <= P5["new_days"] * DAY]
        if r5:
            fired["R5"] = (r5, {"transfers": [{"amount_sek": sek(e["amount"]),
                                               "days_since_counterparty_first_seen": (e["ts"] - self.first_seen[e["cp"]]) // DAY}
                                              for e in r5]})
        return fired

    def _forwarded(self, win):
        """FIFO: each outflow uses up inflows that arrived in the 24 hours before it."""
        q = deque()
        fwd = 0
        used_in, used_out = {}, []
        for e in win:
            if e["dir"] == "in":
                q.append([e, e["amount"]])
                continue
            while q and q[0][0]["ts"] < e["ts"] - P3["forward_hours"] * 3600:
                q.popleft()
            need = e["amount"]
            took = 0
            while need and q:
                item = q[0]
                x = min(need, item[1])
                item[1] -= x
                need -= x
                took += x
                used_in[item[0]["eid"]] = item[0]
                if item[1] == 0:
                    q.popleft()
            if took:
                fwd += took
                used_out.append(e)
        return fwd, list(used_in.values()), used_out


def screening_ts(d):
    return to_epoch(d, 12 * 3600)


def run(P, txs, first_seen):
    """Returns alerts: dicts with cust, t (batch epoch), window, rules {rule: values}, tx (eids)."""
    window_starts = [epoch(s) for s, _ in C.WINDOWS]
    bts = batch_times()
    btimes = [t for _, t in bts]
    alerts = []
    screenings = {}
    for s in P.screenings:
        screenings.setdefault(s["cust"], []).append(s)
    for c in P.customers:
        cr = CustomerRules(c.idx, txs.get(c.idx, []), first_seen, window_starts, epoch_of_date(c.onboarding))
        scr = sorted(screenings.get(c.idx, []), key=lambda s: s["date"])
        # batches worth evaluating: those with a transaction or a screening in their period
        cand = set()
        for ts in cr.ts:
            i = bisect_left(btimes, ts)
            if i < len(btimes) and bts[i][0] == window_of_epoch(ts, window_starts):
                cand.add(btimes[i])
        scr_by_batch = {}
        for s in scr:
            ts = screening_ts(s["date"])
            i = bisect_left(btimes, ts)
            if i < len(btimes) and ts >= window_starts[0] and window_of_epoch(ts, window_starts) == bts[i][0] \
                    and (ts < epoch(C.WINDOWS[0][1]) or ts >= window_starts[1]):
                scr_by_batch.setdefault(btimes[i], []).append(s)
                cand.add(btimes[i])
        for t in sorted(cand):
            p0, _ = batch_period(t)
            fired = cr.evaluate(t, p0)
            for s in scr_by_batch.get(t, []):
                v = c.version_at(s["date"])
                declared_yes = v["pep"] == "yes"
                best = s["hits"][0] if s["hits"] else None
                hit = best is not None and best[1] >= C.SCREEN_THRESHOLD
                if declared_yes != hit:
                    fired["R6"] = ([], {"declared_pep": v["pep"] or "blank", "declared_role": v["pep_role"],
                                        "screened_on": s["date"].isoformat(),
                                        "best_score": best[1] if best else None,
                                        "best_entry": best[0] if best else None,
                                        "threshold": C.SCREEN_THRESHOLD})
            if fired:
                for k in fired:
                    cr.last_fire[k] = t
                txids = []
                for k in sorted(fired):
                    for e in fired[k][0]:
                        if e["eid"] not in txids:
                            txids.append(e["eid"])
                first_acc = None
                for k in sorted(fired):
                    if fired[k][0]:
                        first_acc = fired[k][0][0]["acc"]
                        break
                alerts.append({"cust": c.idx, "t": t, "window": window_of_epoch(t, window_starts),
                               "rules": {k: fired[k][1] for k in sorted(fired)}, "tx": txids,
                               "acc": first_acc if first_acc is not None else c.accounts[0]})
    alerts.sort(key=lambda a: (a["t"], a["cust"]))
    return alerts


def epoch_of_date(d):
    return to_epoch(d, 0)


def window_of_epoch(ts, window_starts):
    return 0 if ts < window_starts[1] else 1
