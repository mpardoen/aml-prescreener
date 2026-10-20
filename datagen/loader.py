"""Loader for the Fiktivbanken dataset: what the AML analyzer is allowed to see.

    ds = Fiktivbanken("data/synthetic/v1.1", queue=1)
    for alert in ds.queue():
        ctx = ds.context(alert["alert_id"])

Everything is served as of the queue moment (06:00 on the queue day): no transaction, alert,
screening hit, list entry or account from later is visible. Customer records are served only as
the version in force at the alert's raised-at time, with age and relationship length computed at
that date. The evaluation files (ground truth, showcases, facts, segments, manifest) are refused.
Needs pandas and pyarrow.
"""
import json
import os
from datetime import date, datetime

import pandas as pd

QUEUE_TIMES = {1: "2026-04-10T06:00:00+02:00", 2: "2028-04-10T06:00:00+02:00"}
READABLE = ["customers.csv", "accounts.csv", "counterparties.csv", "transactions.parquet", "pep_list.csv",
            "screening_hits.csv", "rules.csv", "alert_history.csv", "alerts.csv"]
EVALUATION = ["ground_truth.csv", "showcase.csv", "facts.csv", "segments.csv", "manifest.json"]
HISTORY_DAYS = 365


class EvaluationFileRefused(PermissionError):
    pass


def _ts(s):
    return pd.to_datetime(s, utc=True, format="ISO8601")


def _blank(v):
    return None if v is None or (isinstance(v, float) and pd.isna(v)) or v == "" else v


def years_between(a, b):
    return b.year - a.year - ((b.month, b.day) < (a.month, a.day))


class Fiktivbanken:
    def __init__(self, path, queue):
        if queue not in QUEUE_TIMES:
            raise ValueError("queue must be 1 or 2")
        self.path = path
        self.queue_no = queue
        self.as_of = _ts(QUEUE_TIMES[queue])
        self.as_of_date = date.fromisoformat(QUEUE_TIMES[queue][:10])
        self._cache = {}

    # --- raw access, filtered to the queue moment ---
    def _raw(self, name):
        if name not in self._cache:
            p = os.path.join(self.path, name)
            if name.endswith(".parquet"):
                df = pd.read_parquet(p)
                df["_ts"] = _ts(df["timestamp"])
            else:
                df = pd.read_csv(p, dtype=str, keep_default_na=False)
            self._cache[name] = df
        return self._cache[name]

    def read(self, name):
        """A readable file as of the queue moment. customers.csv is served only per version
        (customer()); evaluation files are refused."""
        if name in EVALUATION:
            raise EvaluationFileRefused(f"{name} is for evaluation only")
        if name not in READABLE:
            raise FileNotFoundError(name)
        if name == "customers.csv":
            raise EvaluationFileRefused("customer records are served per version: use customer(id, at)")
        df = self._raw(name)
        d = self.as_of_date.isoformat()
        if name == "transactions.parquet":
            return df[df["_ts"] < self.as_of].drop(columns="_ts")
        if name == "accounts.csv":
            return df[df["opened"] <= d]
        if name == "counterparties.csv":
            return df[df["first_seen"] <= d]
        if name == "pep_list.csv":
            return df[df["from"] <= d]
        if name == "screening_hits.csv":
            return df[df["screened_at"] <= d]
        if name in ("alert_history.csv", "alerts.csv"):
            return df[_ts(df["raised_at"]) <= self.as_of] if name == "alerts.csv" else df[_ts(df["raised_at"]) < self.as_of]
        return df

    # --- the analyzer's view ---
    def queue(self):
        """The open alerts at the queue moment, sorted by raised-at time."""
        df = self.read("alerts.csv")
        if self.queue_no == 2:
            df = df[_ts(df["raised_at"]) > _ts(QUEUE_TIMES[1])]
        out = []
        for r in df.to_dict("records"):
            r["rule_ids"] = r["rule_ids"].split(";")
            r["triggering_transaction_ids"] = r["triggering_transaction_ids"].split(";") if r["triggering_transaction_ids"] else []
            r["rule_values"] = json.loads(r["rule_values"])
            out.append(r)
        return out

    def customer(self, customer_id, at):
        """The customer version in force at `at` (a date or ISO timestamp), with age and
        relationship length computed at that date."""
        at = date.fromisoformat(str(at)[:10])
        if at > self.as_of_date:
            raise ValueError("date after the queue moment")
        df = self._raw("customers.csv")
        rows = df[(df["customer_id"] == customer_id) & (df["valid_from"] <= at.isoformat())
                  & ((df["valid_to"] == "") | (df["valid_to"] > at.isoformat()))]
        if len(rows) != 1:
            raise KeyError(f"{customer_id}: no version in force on {at}")
        v = {k: _blank(x) for k, x in rows.iloc[0].to_dict().items()}
        v.pop("valid_to")
        if v["birth_date"]:
            v["age_at_date"] = years_between(date.fromisoformat(v["birth_date"]), at)
        if v["registration_date"]:
            v["company_age_years_at_date"] = years_between(date.fromisoformat(v["registration_date"]), at)
        onb = date.fromisoformat(v["onboarding_date"])
        v["relationship_years_at_date"] = round((at - onb).days / 365.25, 2)
        v["as_of_date"] = at.isoformat()
        return v

    def context(self, alert_id):
        """Everything the analyzer may use for one queue alert."""
        a = next((x for x in self.queue() if x["alert_id"] == alert_id), None)
        if a is None:
            raise KeyError(alert_id)
        cid = a["customer_id"]
        accounts = self.read("accounts.csv")
        accounts = accounts[accounts["customer_id"] == cid]
        start = self.as_of - pd.Timedelta(days=HISTORY_DAYS)
        raw = self._raw("transactions.parquet")
        tx = raw[(raw["account_id"].isin(set(accounts["account_id"]))) & (raw["_ts"] >= start) & (raw["_ts"] < self.as_of)]
        cps = self.read("counterparties.csv")
        cps = cps[cps["counterparty_id"].isin(set(tx["counterparty_id"].dropna()))]
        hits = self.read("screening_hits.csv")
        hits = hits[hits["customer_id"] == cid]
        pep = self.read("pep_list.csv")
        pep = pep[pep["entry_id"].isin(set(hits["list_entry_id"])) | pep["entry_id"].isin(set(pep[pep["entry_id"].isin(set(hits["list_entry_id"]))]["linked_pep_id"]))]
        hist = self.read("alert_history.csv")
        hist = hist[hist["customer_id"] == cid]
        return {
            "alert": a,
            "customer": self.customer(cid, a["raised_at"]),
            "accounts": accounts.to_dict("records"),
            "transactions": tx.drop(columns="_ts").sort_values(["timestamp", "transaction_id"]).reset_index(drop=True),
            "counterparties": cps.to_dict("records"),
            "screening_hits": hits.to_dict("records"),
            "pep_list_entries": pep.to_dict("records"),
            "alert_history": hist.to_dict("records"),
            "rules": self.read("rules.csv").to_dict("records"),
            "as_of": QUEUE_TIMES[self.queue_no],
        }
