"""The evidence pack for one alert: what the analyzer knows, computed only from what the loader
serves (never from the evaluation files). Rendered as plain text for the model."""
import pandas as pd

EVERYDAY = {"groceries", "transport", "fuel", "utilities", "pharmacy"}
CUSTOMER_FIELDS = ["type", "name", "birth_date", "registration_date", "age_at_date", "occupation_or_business",
                   "declared_purpose", "expected_monthly_turnover_sek", "risk_class", "declared_cash_use",
                   "declared_pep", "declared_pep_role", "postal_area", "co_address", "onboarding_date",
                   "relationship_years_at_date", "last_kyc_review"]


def sek(x):
    return f"{float(x):,.2f}".replace(",", " ")


def build(ds, alert_id):
    ctx = ds.context(alert_id)
    a, c = ctx["alert"], ctx["customer"]
    tx = ctx["transactions"].copy()
    tx["t"] = pd.to_datetime(tx["timestamp"], utc=True, format="ISO8601")
    cps = {x["counterparty_id"]: x for x in ctx["counterparties"]}
    rules = {r["rule_id"]: r for r in ctx["rules"]}
    raised = pd.Timestamp(a["raised_at"]).tz_convert("UTC")
    L = []
    L.append(f"# Alert {a['alert_id']}")
    L.append(f"Raised at: {a['raised_at']} (queue reviewed as of {ctx['as_of']})")
    L.append(f"Account: {a['account_id']}")
    for rid in a["rule_ids"]:
        L.append(f"Rule {rid}: {rules[rid]['description']}")
        L.append(f"  values computed by the rule: {a['rule_values'].get(rid)}")
    L.append("\n# Customer record in force at the alert date")
    for f in CUSTOMER_FIELDS:
        if f in c or f in ("birth_date", "registration_date"):
            v = c.get(f)
            if f in ("birth_date", "age_at_date") and c.get("type") == "business":
                continue
            if f == "registration_date" and c.get("type") == "private":
                continue
            L.append(f"- {f}: {'(empty)' if v is None else v}")
    L.append("\n# Accounts")
    for acc in ctx["accounts"]:
        L.append(f"- {acc['account_id']}: {acc['product']}, opened {acc['opened']}, overdraft limit SEK {acc['overdraft_limit_sek']}")
    trig = tx[tx["transaction_id"].isin(set(a["triggering_transaction_ids"]))]
    L.append(f"\n# Triggering transactions ({len(trig)})")
    L.append("timestamp | channel | direction | amount SEK | counterparty (bank, country, first seen) | reference | balance after")
    for r in trig.itertuples():
        cp = cps.get(r.counterparty_id) if isinstance(r.counterparty_id, str) else None
        who = f"{cp['name']} ({cp['bank']}, {cp['bank_country']}, first seen {cp['first_seen']})" if cp else \
            (f"own account {r.own_account_id}" if isinstance(r.own_account_id, str) else
             (f"ATM postal area {r.atm_postal_area}" if isinstance(r.atm_postal_area, str) else "-"))
        cur = f" ({r.original_currency} {r.original_amount})" if isinstance(r.original_currency, str) else ""
        L.append(f"{r.timestamp} | {r.channel} | {r.direction} | {sek(r.amount_sek)}{cur} | {who} | {r.reference or '-'} | {sek(r.balance_after_sek)}")
    if len(trig):
        inn, out = trig[trig["direction"] == "in"], trig[trig["direction"] == "out"]
        L.append(f"Totals: in {len(inn)} transactions SEK {sek(inn['amount_sek'].astype(float).sum())}; "
                 f"out {len(out)} transactions SEK {sek(out['amount_sek'].astype(float).sum())}; "
                 f"distinct counterparties {trig['counterparty_id'].dropna().nunique()}")
    ext = tx[tx["own_account_id"].isna()]
    L.append("\n# Activity before the alert (external transactions)")
    for days in (30, 90):
        w = ext[(ext["t"] > raised - pd.Timedelta(days=days)) & (ext["t"] <= raised)]
        L.append(f"- last {days} days: in SEK {sek(w.loc[w['direction'] == 'in', 'amount_sek'].astype(float).sum())}, "
                 f"out SEK {sek(w.loc[w['direction'] == 'out', 'amount_sek'].astype(float).sum())}, {len(w)} transactions")
    w90 = tx[(tx["t"] > raised - pd.Timedelta(days=90)) & (tx["t"] <= raised)]
    mix = w90.groupby(["channel", "direction"]).size()
    L.append("- last 90 days by channel: " + ", ".join(f"{ch} {d} {n}" for (ch, d), n in mix.items()))
    cat = w90["counterparty_id"].map(lambda x: cps.get(x, {}).get("category", "") if isinstance(x, str) else "")
    L.append(f"- everyday card purchases (groceries, transport, fuel, pharmacy) in the last 90 days: "
             f"{int(((w90['channel'] == 'card') & cat.isin(EVERYDAY)).sum())}")
    atm = w90[w90["channel"] == "atm"]
    L.append(f"- ATM withdrawals in the last 90 days: {len(atm)}, SEK {sek(atm['amount_sek'].astype(float).sum())}")
    # the same calendar month a year earlier, for comparison
    if len(trig):
        m0 = trig["t"].min().tz_convert("Europe/Stockholm")
        lt = tx["t"].dt.tz_convert("Europe/Stockholm")
        prev = tx[(lt.dt.year == m0.year - 1) & (lt.dt.month == m0.month)]
        kinds = set(zip(trig["channel"], trig["direction"]))
        prev = prev[pd.Series([k in kinds for k in zip(prev["channel"], prev["direction"])], index=prev.index, dtype=bool)]
        L.append(f"- same month a year earlier ({m0.year - 1}-{m0.month:02d}), same channels: {len(prev)} transactions, "
                 f"SEK {sek(prev['amount_sek'].astype(float).sum())}")
    L.append("\n# PEP screening hits (score at least 0.75; 0.85 counts as a hit)")
    entries = {e["entry_id"]: e for e in ctx["pep_list_entries"]}
    if not ctx["screening_hits"]:
        L.append("- none")
    for h in sorted(ctx["screening_hits"], key=lambda h: h["screened_at"]):
        e = entries.get(h["list_entry_id"], {})
        L.append(f"- {h['screened_at']}: {h['list_entry_id']} score {h['match_score']} on {h['matched_on']}: "
                 f"{e.get('name')}, born {e.get('birth_year')}, {e.get('category')}, {e.get('role')}, {e.get('country')}")
    L.append("\n# Earlier alerts on this customer")
    if not ctx["alert_history"]:
        L.append("- none")
    for h in ctx["alert_history"]:
        L.append(f"- {h['raised_at'][:10]}: rules {h['rule_ids']}, outcome {h['outcome']}")
    return ctx, "\n".join(L)
