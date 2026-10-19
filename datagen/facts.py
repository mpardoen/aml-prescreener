"""Step 9 (facts): per queue alert, the checkable facts a narrative may state (spec section 9),
computed through the loader from the readable files only.

Each fact is (alert_id, fact, value, kind). Kinds: money (SEK, two decimals), number, share
(0-1, four decimals), date, timestamp, text, set (semicolon-separated, sorted), empty (a customer
field with no value: any claimed value for it is contradicted).
"""
from collections import deque

import pandas as pd

from loader import Fiktivbanken

EVERYDAY = {"groceries", "transport", "fuel", "utilities", "pharmacy"}
CUSTOMER_FIELDS = ["type", "name", "occupation_or_business", "declared_purpose", "expected_monthly_turnover_sek",
                   "risk_class", "declared_cash_use", "declared_pep", "declared_pep_role", "postal_area", "co_address",
                   "onboarding_date", "last_kyc_review", "birth_date", "registration_date"]
CASH_IN = {"cash_deposit", "deposit_machine"}


def money(x):
    return f"{float(x):.2f}"


def fset(values):
    return ";".join(sorted({str(v) for v in values if v is not None and v == v and v != ""}))


def local(ts_series):
    return pd.to_datetime(ts_series, utc=True, format="ISO8601").dt.tz_convert("Europe/Stockholm")


def forwarded_share(tx, end, days=7, hours=24):
    """FIFO share of the inflow in the `days` before `end` that left within `hours` of arriving
    (the same measure as rule R3, computed here from the readable data)."""
    ext = tx[tx["own_account_id"].isna()].copy()
    ext["tt"] = pd.to_datetime(ext["timestamp"], utc=True, format="ISO8601")
    win = ext[(ext["tt"] > end - pd.Timedelta(days=days)) & (ext["tt"] <= end)].sort_values(["tt", "direction"])
    inflow = float(win.loc[win["direction"] == "in", "amount_sek"].astype(float).sum())
    if inflow == 0:
        return 0.0, 0.0
    q, fwd = deque(), 0.0
    for r in win.itertuples():
        amt = float(r.amount_sek)
        if r.direction == "in":
            q.append([r.tt, amt])
            continue
        while q and q[0][0] < r.tt - pd.Timedelta(hours=hours):
            q.popleft()
        need = amt
        while need > 1e-9 and q:
            x = min(need, q[0][1])
            q[0][1] -= x
            need -= x
            fwd += x
            if q[0][1] <= 1e-9:
                q.popleft()
    return inflow, fwd / inflow


def alert_facts(ds, alert):
    ctx = ds.context(alert["alert_id"])
    aid = alert["alert_id"]
    out = []
    add = lambda f, v, k: out.append([aid, f, v, k])
    cust = ctx["customer"]
    tx = ctx["transactions"]
    raised = pd.Timestamp(alert["raised_at"]).tz_convert("UTC")
    as_of = pd.Timestamp(ctx["as_of"]).tz_convert("UTC")
    add("alert.raised_at", alert["raised_at"], "timestamp")
    add("alert.rule_ids", fset(alert["rule_ids"]), "set")
    add("alert.rule_count", len(alert["rule_ids"]), "number")
    for rule, vals in alert["rule_values"].items():
        for k, v in vals.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                add(f"rule.{rule}.{k}", money(v) if k.endswith("_sek") else (f"{v:.4f}" if k == "share" else v),
                    "money" if k.endswith("_sek") else "share" if k == "share" else "number")
            elif isinstance(v, str):
                add(f"rule.{rule}.{k}", v, "text")
    # triggering transactions
    trig = tx[tx["transaction_id"].isin(set(alert["triggering_transaction_ids"]))].copy()
    cps = {c["counterparty_id"]: c for c in ctx["counterparties"]}
    if len(trig):
        trig["_local"] = local(trig["timestamp"])
        amt = trig["amount_sek"].astype(float)
        inn, outt = trig[trig["direction"] == "in"], trig[trig["direction"] == "out"]
        add("trigger.count", len(trig), "number")
        add("trigger.in_count", len(inn), "number")
        add("trigger.out_count", len(outt), "number")
        add("trigger.in_sum_sek", money(inn["amount_sek"].astype(float).sum()), "money")
        add("trigger.out_sum_sek", money(outt["amount_sek"].astype(float).sum()), "money")
        add("trigger.min_amount_sek", money(amt.min()), "money")
        add("trigger.max_amount_sek", money(amt.max()), "money")
        add("trigger.first_timestamp", trig["timestamp"].min(), "timestamp")
        add("trigger.last_timestamp", trig["timestamp"].max(), "timestamp")
        add("trigger.first_date", trig["_local"].min().date().isoformat(), "date")
        add("trigger.last_date", trig["_local"].max().date().isoformat(), "date")
        add("trigger.days_spanned", (trig["_local"].max().date() - trig["_local"].min().date()).days + 1, "number")
        add("trigger.earliest_hour", int(trig["_local"].dt.hour.min()), "number")
        add("trigger.latest_hour", int(trig["_local"].dt.hour.max()), "number")
        add("trigger.channels", fset(trig["channel"]), "set")
        ids = [c for c in trig["counterparty_id"].dropna().unique()]
        add("trigger.distinct_counterparties", len(ids), "number")
        add("trigger.distinct_senders", int(inn["counterparty_id"].dropna().nunique()), "number")
        add("trigger.distinct_receivers", int(outt["counterparty_id"].dropna().nunique()), "number")
        add("trigger.counterparty_banks", fset(cps[c]["bank"] for c in ids if c in cps), "set")
        add("trigger.counterparty_bank_countries", fset(cps[c]["bank_country"] for c in ids if c in cps), "set")
        for c in ids:
            if c in cps:
                add(f"counterparty.{c}.name", cps[c]["name"], "text")
                add(f"counterparty.{c}.bank", cps[c]["bank"], "text")
                add(f"counterparty.{c}.bank_country", cps[c]["bank_country"], "text")
                add(f"counterparty.{c}.first_seen", cps[c]["first_seen"], "date")
        add("trigger.reference_texts", fset(trig["reference"]), "set")
        add("trigger.atm_postal_areas", fset(trig["atm_postal_area"]), "set")
        add("trigger.original_currencies", fset(trig["original_currency"]), "set")
        # balance before the first and after the last triggering transaction, on the alert's account
        on_acc = trig[trig["account_id"] == alert["account_id"]].sort_values(["timestamp", "transaction_id"])
        if len(on_acc):
            first = on_acc.iloc[0]
            sign = 1 if first["direction"] == "in" else -1
            add("balance.before_trigger_sek", money(float(first["balance_after_sek"]) - sign * float(first["amount_sek"])), "money")
            add("balance.after_trigger_sek", money(float(on_acc.iloc[-1]["balance_after_sek"])), "money")
        # same calendar month one year earlier, same channels and directions as the trigger
        m0 = trig["_local"].min()
        prev = tx.copy()
        prev["_local"] = local(prev["timestamp"])
        prev = prev[(prev["_local"].dt.year == m0.year - 1) & (prev["_local"].dt.month == m0.month)]
        kinds = set(zip(trig["channel"], trig["direction"]))
        prev = prev[pd.Series([k in kinds for k in zip(prev["channel"], prev["direction"])], index=prev.index, dtype=bool)]
        add("prev_year_month.window", f"{m0.year - 1}-{m0.month:02d}", "text")
        add("prev_year_month.count", len(prev), "number")
        add("prev_year_month.sum_sek", money(prev["amount_sek"].astype(float).sum()), "money")
        band = prev[(prev["channel"].isin(CASH_IN)) & (prev["amount_sek"].astype(float) >= 8000) & (prev["amount_sek"].astype(float) < 10000)]
        add("prev_year_month.cash_deposits_8000_9999", len(band), "number")
    else:
        add("trigger.count", 0, "number")
    # forwarding and balances over the 7 days before the alert
    inflow, share = forwarded_share(tx, raised)
    add("flow.inflow_7d_sek", money(inflow), "money")
    add("flow.forwarded_within_24h_share", f"{share:.4f}", "share")
    # cash withdrawn per day in the 30 days before the alert
    t = tx.copy()
    t["_t"] = pd.to_datetime(t["timestamp"], utc=True, format="ISO8601")
    t["_local"] = t["_t"].dt.tz_convert("Europe/Stockholm")
    atm = t[(t["channel"] == "atm") & (t["_t"] > raised - pd.Timedelta(days=30)) & (t["_t"] <= raised)]
    add("cash.atm_withdrawals_30d", len(atm), "number")
    add("cash.atm_postal_areas_30d", fset(atm["atm_postal_area"]), "set")
    per_day = atm.groupby(atm["_local"].dt.date)["amount_sek"].apply(lambda s: s.astype(float).sum())
    add("cash.atm_max_daily_30d_sek", money(per_day.max() if len(per_day) else 0), "money")
    for d0, v in per_day.items():
        add(f"cash.atm_withdrawn.{d0.isoformat()}", money(v), "money")
    # turnover against the declared expectation
    ext = t[t["own_account_id"].isna()]
    for days in (30, 90):
        w = ext[(ext["_t"] > raised - pd.Timedelta(days=days)) & (ext["_t"] <= raised)]
        add(f"turnover.in_{days}d_sek", money(w.loc[w["direction"] == "in", "amount_sek"].astype(float).sum()), "money")
        add(f"turnover.out_{days}d_sek", money(w.loc[w["direction"] == "out", "amount_sek"].astype(float).sum()), "money")
    exp = cust.get("expected_monthly_turnover_sek")
    if exp:
        w = ext[(ext["_t"] > raised - pd.Timedelta(days=30)) & (ext["_t"] <= raised) & (ext["direction"] == "in")]
        add("turnover.in_30d_vs_declared", f"{w['amount_sek'].astype(float).sum() / float(exp):.4f}", "share")
    # customer
    for f in CUSTOMER_FIELDS:
        v = cust.get(f)
        if v is None:
            add(f"customer.{f}", "", "empty")
        else:
            add(f"customer.{f}", money(v) if f == "expected_monthly_turnover_sek" else v,
                "money" if f == "expected_monthly_turnover_sek" else "date" if f.endswith("_date") or f in ("last_kyc_review",) else "text")
    add("customer.empty_fields", fset(f for f in CUSTOMER_FIELDS if cust.get(f) is None and not
                                      (f == "birth_date" and cust.get("type") == "business") and not
                                      (f == "registration_date" and cust.get("type") == "private") and not
                                      (f == "declared_pep_role" and cust.get("declared_pep") != "yes")), "set")
    if "age_at_date" in cust:
        add("customer.age", cust["age_at_date"], "number")
    if "company_age_years_at_date" in cust:
        add("customer.company_age_years", cust["company_age_years_at_date"], "number")
    add("customer.relationship_years", f"{cust['relationship_years_at_date']:.2f}", "share")
    # screening
    hits = sorted(ctx["screening_hits"], key=lambda h: (-float(h["match_score"]), h["screened_at"]))
    add("screening.hits", len(hits), "number")
    entries = {e["entry_id"]: e for e in ctx["pep_list_entries"]}
    if hits:
        h = hits[0]
        e = entries.get(h["list_entry_id"], {})
        add("screening.best_entry_id", h["list_entry_id"], "text")
        add("screening.best_score", f"{float(h['match_score']):.3f}", "share")
        add("screening.best_matched_on", h["matched_on"], "text")
        add("screening.best_screened_at", h["screened_at"], "date")
        for k in ("name", "birth_year", "role", "category", "country"):
            add(f"screening.best_entry_{k}", e.get(k, ""), "text")
    # negative facts
    w90 = t[(t["_t"] > raised - pd.Timedelta(days=90)) & (t["_t"] <= raised)]
    cat = {c["counterparty_id"]: c["category"] for c in ctx["counterparties"]}
    everyday = w90[(w90["channel"] == "card") & (w90["counterparty_id"].map(cat).isin(EVERYDAY))]
    add("negative.everyday_card_purchases_90d", len(everyday), "number")
    bills = w90[(w90["channel"].isin({"autogiro", "bankgiro"})) & (w90["direction"] == "out")
                & (w90["counterparty_id"].map(cat).isin({"utilities", "rent", "insurance"}))]
    add("negative.household_bills_90d", len(bills), "number")
    hist = [h for h in ctx["alert_history"] if pd.Timestamp(h["raised_at"]) < pd.Timestamp(alert["raised_at"])]
    add("history.prior_alerts", len(hist), "number")
    add("history.prior_alerts_reported", sum(1 for h in hist if h["outcome"] == "reported"), "number")
    if hist:
        add("history.last_prior_alert_date", max(h["raised_at"] for h in hist)[:10], "date")
        add("history.prior_alert_rules", fset(r for h in hist for r in h["rule_ids"].split(";")), "set")
    return out


def build(out_dir):
    rows = []
    for q in (1, 2):
        ds = Fiktivbanken(out_dir, q)
        for a in ds.queue():
            rows += alert_facts(ds, a)
    return rows
