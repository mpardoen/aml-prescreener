"""Step 8: shuffled public IDs and the published files (spec section 3).

IDs are a prefix plus 10 random base32 characters, assigned after generation in a shuffled order,
so neither the value nor the order of an ID carries information. Rows are sorted by ID, or by
time with the random ID as tiebreak.
"""
import csv
import hashlib
import json
import os
from datetime import timedelta

import pyarrow as pa
import pyarrow.parquet as pq

import config as C
from calendar_se import iso, local_date
from rng import rng

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
READABLE = ["customers.csv", "accounts.csv", "counterparties.csv", "transactions.parquet", "pep_list.csv",
            "screening_hits.csv", "rules.csv", "alert_history.csv", "alerts.csv"]
EVALUATION = ["ground_truth.csv", "showcase.csv", "facts.csv", "segments.csv", "manifest.json"]


class Ids:
    def __init__(self):
        self.r = rng("export/ids")
        self.used = set()
        self.maps = {}

    def assign(self, kind, prefix, keys):
        keys = list(keys)
        order = self.r.permutation(len(keys))
        m = {}
        for i in order:
            while True:
                s = prefix + "".join(ALPHABET[j] for j in self.r.integers(0, 32, 10))
                if s not in self.used:
                    break
            self.used.add(s)
            m[keys[i]] = s
        self.maps[kind] = m
        return m


def sek(ore):
    return "" if ore is None else f"{ore / 100:.2f}"


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def d(x):
    return "" if x is None else x.isoformat()


def export(W, out_dir, gold, facts_rows=None, log=print):
    os.makedirs(out_dir, exist_ok=True)
    P = W.P
    ids = Ids()
    cust_id = ids.assign("customer", "CU-", [c.idx for c in P.customers])
    acc_id = ids.assign("account", "AC-", [a.idx for a in P.accounts])
    used_cps = sorted(W.first_seen)
    cp_id = ids.assign("counterparty", "CP-", used_cps)
    all_tx = [e for evs in W.txs.values() for e in evs]
    tx_id = ids.assign("transaction", "TX-", [e["eid"] for e in all_tx])
    al_id = ids.assign("alert", "AL-", list(range(len(W.alerts))))
    pl_id = ids.assign("pep", "PL-", [e["idx"] for e in P.pep_list])
    for i, a in enumerate(W.alerts):
        a["id"] = al_id[i]
    files = {}

    # customers.csv: one row per version; valid_to is exclusive (the next version's start)
    rows = []
    for c in P.customers:
        for k, v in enumerate(c.versions):
            nxt = c.versions[k + 1]["valid_from"] if k + 1 < len(c.versions) else None
            rows.append([cust_id[c.idx], d(v["valid_from"]), d(nxt), c.type, c.name, d(c.birth_date), d(c.reg_date),
                         v["occupation"], d(c.onboarding), d(v["valid_from"]), v["risk_class"], v["purpose"],
                         "" if v["expected_turnover"] is None else v["expected_turnover"], v["cash_use"], v["pep"],
                         v["pep_role"], c.postal_area, "yes" if c.co_address else "no"])
    rows.sort(key=lambda r: (r[0], r[1]))
    write_csv(os.path.join(out_dir, "customers.csv"),
              ["customer_id", "valid_from", "valid_to", "type", "name", "birth_date", "registration_date",
               "occupation_or_business", "onboarding_date", "last_kyc_review", "risk_class", "declared_purpose",
               "expected_monthly_turnover_sek", "declared_cash_use", "declared_pep", "declared_pep_role",
               "postal_area", "co_address"], rows)

    rows = [[acc_id[a.idx], cust_id[a.cust], a.product, d(a.opened), d(a.closed), sek(a.opening_balance), sek(a.overdraft)]
            for a in P.accounts]
    rows.sort()
    write_csv(os.path.join(out_dir, "accounts.csv"),
              ["account_id", "customer_id", "product", "opened", "closed", "opening_balance_sek", "overdraft_limit_sek"], rows)

    rows = []
    for k in used_cps:
        cp = P.cps[k]
        rows.append([cp_id[k], cp.name, cp.kind, cp.bank, cp.bank_country, cp.iban_country, cp.swish_alias, cp.category,
                     d(local_date(W.first_seen[k]))])
    rows.sort()
    write_csv(os.path.join(out_dir, "counterparties.csv"),
              ["counterparty_id", "name", "kind", "bank", "bank_country", "iban_country", "swish_alias", "category", "first_seen"], rows)

    # transactions.parquet, sorted by time with the random id as tiebreak
    all_tx.sort(key=lambda e: (e["ts"], tx_id[e["eid"]]))
    dec = pa.decimal128(14, 2)
    from decimal import Decimal
    D = lambda ore: None if ore is None else Decimal(ore).scaleb(-2)
    table = pa.table({
        "transaction_id": pa.array([tx_id[e["eid"]] for e in all_tx], pa.string()),
        "account_id": pa.array([acc_id[e["acc"]] for e in all_tx], pa.string()),
        "timestamp": pa.array([iso(e["ts"]) for e in all_tx], pa.string()),
        "channel": pa.array([e["channel"] for e in all_tx], pa.string()),
        "direction": pa.array([e["dir"] for e in all_tx], pa.string()),
        "amount_sek": pa.array([D(e["amount"]) for e in all_tx], dec),
        "original_currency": pa.array([e["cur"] or None for e in all_tx], pa.string()),
        "original_amount": pa.array([D(e["cur_amount"]) if e["cur"] else None for e in all_tx], dec),
        "counterparty_id": pa.array([cp_id[e["cp"]] if e["cp"] is not None else None for e in all_tx], pa.string()),
        "own_account_id": pa.array([acc_id[e["own"]] if e["own"] is not None else None for e in all_tx], pa.string()),
        "reference": pa.array([e["ref"] for e in all_tx], pa.string()),
        "atm_postal_area": pa.array([e["atm_area"] or None for e in all_tx], pa.string()),
        "balance_after_sek": pa.array([D(e["balance"]) for e in all_tx], dec),
    })
    pq.write_table(table, os.path.join(out_dir, "transactions.parquet"), compression="zstd")

    rows = [[pl_id[e["idx"]], e["name"], e["birth_year"], e["role"], e["category"],
             pl_id[e["linked"]] if e["linked"] is not None else "", e["country"], d(e["valid_from"]), d(e["valid_to"])]
            for e in P.pep_list]
    rows.sort()
    write_csv(os.path.join(out_dir, "pep_list.csv"),
              ["entry_id", "name", "birth_year", "role", "category", "linked_pep_id", "country", "from", "to"], rows)

    rows = []
    for s in P.screenings:
        for e, score, on in s["hits"]:
            rows.append([cust_id[s["cust"]], d(s["date"]), pl_id[e], f"{score:.3f}", on])
    rows.sort()
    write_csv(os.path.join(out_dir, "screening_hits.csv"),
              ["customer_id", "screened_at", "list_entry_id", "match_score", "matched_on"], rows)

    write_csv(os.path.join(out_dir, "rules.csv"), ["rule_id", "description", "parameters"],
              [[k, v["description"], json.dumps(v["params"], sort_keys=True)] for k, v in C.RULES.items()])

    def values(a):
        out = {}
        for k, v in a["rules"].items():
            v = dict(v)
            if k == "R6" and v.get("best_entry") is not None:
                v["best_entry"] = pl_id[v["best_entry"]]
            out[k] = v
        return json.dumps(out, sort_keys=True, ensure_ascii=False)

    hist = [a for a in W.alerts if a["queue"] is None]
    rows = sorted([[a["id"], cust_id[a["cust"]], ";".join(a["rules"]), iso(a["t"]), a["outcome"]] for a in hist],
                  key=lambda r: (r[3], r[0]))
    write_csv(os.path.join(out_dir, "alert_history.csv"), ["alert_id", "customer_id", "rule_ids", "raised_at", "outcome"], rows)

    q = [a for a in W.alerts if a["queue"] is not None]
    rows = sorted([[a["id"], cust_id[a["cust"]], acc_id[a["acc"]], ";".join(a["rules"]), iso(a["t"]),
                    ";".join(sorted(tx_id[i] for i in a["tx"])), values(a)] for a in q], key=lambda r: (r[4], r[0]))
    write_csv(os.path.join(out_dir, "alerts.csv"),
              ["alert_id", "customer_id", "account_id", "rule_ids", "raised_at", "triggering_transaction_ids", "rule_values"], rows)

    # --- evaluation files ---
    by_case = {}
    for a in W.alerts:
        if a["case"]:
            by_case.setdefault(a["case"], []).append(a)
    rows = []
    for c in W.cases:
        evs = sorted(c.events, key=lambda e: e["ts"])
        eids = [e["eid"] for e in W.txs[c.cust] if e["case"] == c.cid]
        mine = by_case.get(c.cid, [])
        qa = [a for a in mine if a["queue"]]
        ha = [a for a in mine if not a["queue"]]
        rows.append([c.cid, cust_id[c.cust], c.ctype, c.label, d(local_date(evs[0]["ts"])) if evs else "",
                     d(local_date(evs[-1]["ts"])) if evs else "", ";".join(sorted(tx_id[i] for i in eids)),
                     qa[0]["id"] if qa else "", ";".join(a["id"] for a in sorted(ha, key=lambda a: a["t"])),
                     qa[0]["queue"] if qa else ""])
    n = 0
    for a in sorted(q, key=lambda a: a["id"]):
        if not a["case"]:
            n += 1
            rows.append([f"BG-{n:02d}", cust_id[a["cust"]], "background", "legitimate", d(local_date(a["t"])),
                         d(local_date(a["t"])), "", a["id"], "", a["queue"]])
    rows.sort(key=lambda r: r[0])
    write_csv(os.path.join(out_dir, "ground_truth.csv"),
              ["case_id", "customer_id", "case_type", "label", "start", "end", "transaction_ids", "alert_id",
               "history_alert_ids", "queue"], rows)

    rows = []
    for c in sorted([c for c in W.cases if c.showcase], key=lambda c: c.showcase):
        g = gold[c.showcase]
        qa = [a for a in by_case.get(c.cid, []) if a["queue"]]
        rows.append([c.showcase, qa[0]["id"] if qa else "", g["test_cases"], c.what, g["date"],
                     json.dumps(g["citations"], ensure_ascii=False), g["note"]])
    write_csv(os.path.join(out_dir, "showcase.csv"),
              ["showcase_id", "alert_id", "test_case_ids", "what_it_shows", "citation_date", "expected_citations",
               "citation_note"], rows)

    rows = []
    for c in P.customers:
        notes = []
        for a, b, kinds in c.profile.get("suppress", []):
            notes.append(f"background {'/'.join(sorted(kinds))} off {a}..{b}")
        rows.append([cust_id[c.idx], c.segment, c.case, "; ".join(notes)])
    rows.sort()
    write_csv(os.path.join(out_dir, "segments.csv"), ["customer_id", "segment", "case_id", "case_overrides"], rows)

    if facts_rows is not None:
        write_facts(out_dir, facts_rows)
    log(f"step 8: wrote {len(READABLE)} readable files and the evaluation files to {out_dir}")
    return ids


def write_facts(out_dir, facts_rows):
    write_csv(os.path.join(out_dir, "facts.csv"), ["alert_id", "fact", "value", "kind"], facts_rows)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_manifest(W, out_dir, extra):
    import pyarrow.parquet as pq_
    counts = {}
    for name in READABLE + EVALUATION[:-1]:
        p = os.path.join(out_dir, name)
        if name.endswith(".parquet"):
            counts[name] = pq_.ParquetFile(p).metadata.num_rows
        else:
            with open(p, encoding="utf-8") as f:
                counts[name] = sum(1 for _ in csv.reader(f)) - 1
    m = {
        "dataset": f"Fiktivbanken synthetic AML dataset {C.VERSION}",
        "version": C.VERSION, "seed": C.SEED, "licence": C.LICENCE, "credit_line": C.CREDIT_LINE,
        "fictional": "Fiktivbanken AB, its customers, counterparties, banks and PEP list are invented.",
        "eur_sek": C.EUR_SEK,
        "time_zone": "Europe/Stockholm",
        "windows": [[iso_dt(s), iso_dt(e)] for s, e in C.WINDOWS],
        "queue_times": [iso_dt(t) for t in C.QUEUE_TIMES],
        "amlr_applies_from": C.AMLR_SWITCH.isoformat(),
        "parameters": {
            "customers": C.N_CUSTOMERS, "segments": C.SEGMENTS, "new_customer_share": C.NEW_CUSTOMER_SHARE,
            "declared_pep_share": C.DECLARED_PEP_SHARE, "pep_list_mix": C.PEP_LIST_MIX,
            "atm_daily_limit_sek": C.ATM_DAILY_LIMIT, "swish_daily_limit_sek": C.SWISH_DAILY_LIMIT,
            "screening_threshold": C.SCREEN_THRESHOLD, "screening_record_floor": C.SCREEN_RECORD_FLOOR,
            "birth_year_mismatch_factor": C.BIRTH_YEAR_MISMATCH_FACTOR, "history_days": C.HISTORY_DAYS,
            "queue_targets": {str(k): v for k, v in C.QUEUE_TARGETS.items()},
            "history_reported_share": C.HISTORY_REPORTED_SHARE, "t3_text_company_share": C.T3_TEXT_COMPANY_SHARE,
            "rules": {k: v["params"] for k, v in C.RULES.items()},
        },
        "calibration": {"source": W.calibration["source"], "alerted_customers_here": W.calibration_figures},
        "row_counts": counts,
        "sha256": {name: sha256(os.path.join(out_dir, name)) for name in READABLE + EVALUATION[:-1]},
        **extra,
    }
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(m, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return m


def iso_dt(dt):
    return dt.isoformat()
