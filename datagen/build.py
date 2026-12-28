"""Build the Fiktivbanken synthetic AML dataset (docs/dataset-spec.md), one fixed seed.

    .venv/Scripts/python datagen/build.py [--out DIR] [--check-repro]

Steps (spec section 10), each ending with its checks: 2 calendar and parameters (config.py,
calendar_se.py), 3 population, 4 background, 5 injected cases, 6 rules and alerts, 7 gold
citations (read from gold_citations.json, made by citations.py), 8 IDs, export and loader,
9 facts and baselines, 10 leakage and reproducibility, 11 README (publication checks are in
publication.md). Step 1 (calibration.py) is run once by hand; its output calibration.json is read.
"""
import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import citations  # noqa: E402
import config as C  # noqa: E402
import export as X  # noqa: E402
import facts as F  # noqa: E402
import leakage as L  # noqa: E402
import readme  # noqa: E402
import scoring as S  # noqa: E402
from generate import CheckFailed, generate, require  # noqa: E402
from loader import EvaluationFileRefused, Fiktivbanken  # noqa: E402


def check_gold(W, gold):
    errors = []
    for c in W.cases:
        if c.showcase and c.showcase not in gold:
            errors.append(f"showcase {c.showcase}: no gold citations")
    for sid, g in gold.items():
        for cit in g["citations"]:
            if not (cit["valid_from"] <= g["date"] <= (cit["valid_to"] or "9999-12-31")):
                errors.append(f"{sid}: {cit['doc']} {cit['ref']} not in force on {g['date']}")
            if g["date"] >= C.AMLR_SWITCH.isoformat() and cit["doc"] == "SFS 2017:630":
                errors.append(f"{sid}: Swedish act cited after the switch")
            if g["date"] < C.AMLR_SWITCH.isoformat() and cit["doc"] == "AMLR 2024/1624":
                errors.append(f"{sid}: AMLR cited before it applies")
    return errors


def check_export(out_dir, W):
    """Step 8 checks: ID formats, sort orders, the loader's version and file rules."""
    import pandas as pd
    errors = []
    prefixes = {"customers.csv": ("customer_id", "CU-"), "accounts.csv": ("account_id", "AC-"),
                "counterparties.csv": ("counterparty_id", "CP-"), "alerts.csv": ("alert_id", "AL-"),
                "pep_list.csv": ("entry_id", "PL-")}
    for name, (col, pre) in prefixes.items():
        df = pd.read_csv(os.path.join(out_dir, name), dtype=str, keep_default_na=False)
        bad = df[~df[col].str.fullmatch(pre + "[A-Z2-7]{10}")]
        if len(bad):
            errors.append(f"{name}: {len(bad)} malformed ids")
    tx = pd.read_parquet(os.path.join(out_dir, "transactions.parquet"))
    if not tx["transaction_id"].str.fullmatch("TX-[A-Z2-7]{10}").all():
        errors.append("transactions: malformed ids")
    if tx["transaction_id"].duplicated().any():
        errors.append("transactions: duplicate ids")
    ts = pd.to_datetime(tx["timestamp"], utc=True, format="ISO8601")
    if not ts.is_monotonic_increasing:
        errors.append("transactions: not sorted by time")
    if not tx["timestamp"].str.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+0[12]:00").all():
        errors.append("transactions: timestamps without offset")
    if (tx["amount_sek"].astype(float) <= 0).any():
        errors.append("transactions: non-positive amounts")
    al = pd.read_csv(os.path.join(out_dir, "alerts.csv"), dtype=str, keep_default_na=False)
    if list(al["raised_at"]) != sorted(al["raised_at"]):
        errors.append("alerts.csv: not sorted by raised_at")
    for col in ("status", "priority", "score", "comment", "note"):
        if col in al.columns:
            errors.append(f"alerts.csv has an analyst field '{col}'")
    for q, n in ((1, 35), (2, 15)):
        ds = Fiktivbanken(out_dir, q)
        if len(ds.queue()) != n:
            errors.append(f"loader: queue {q} has {len(ds.queue())} alerts, expected {n}")
        for name in X.EVALUATION:
            try:
                ds.read(name)
                errors.append(f"loader served evaluation file {name}")
            except EvaluationFileRefused:
                pass
        try:
            ds.read("customers.csv")
            errors.append("loader served customers.csv whole")
        except EvaluationFileRefused:
            pass
        if (pd.to_datetime(ds.read("transactions.parquet")["timestamp"], utc=True, format="ISO8601") >= ds.as_of).any():
            errors.append(f"loader: queue {q} sees transactions after the queue moment")
        if q == 1 and ds.read("pep_list.csv")["from"].max() > "2026-04-10":
            errors.append("loader: queue 1 sees later PEP list entries")
    # the version in force: a customer whose record changed on the queue day is served the new version
    P = W.P
    cust_id = X_ids["customer"]
    for c in W.cases:
        if c.cid in ("S10", "S12"):
            q = 2 if c.cid == "S12" else 1
            a = next(x for x in Fiktivbanken(out_dir, q).queue() if x["customer_id"] == cust_id[c.cust])
            v = Fiktivbanken(out_dir, q).customer(a["customer_id"], a["raised_at"])
            want = "yes" if c.cid == "S10" else "no"
            if v["declared_pep"] != want:
                errors.append(f"loader: {c.cid} served version declares PEP '{v['declared_pep']}', expected '{want}'")
            earlier = Fiktivbanken(out_dir, q).customer(a["customer_id"], "2026-01-01" if q == 1 else "2028-01-01")
            if c.cid == "S10" and earlier["declared_pep"] == "yes":
                errors.append("loader: S10's earlier version should not declare PEP")
    return errors


def sha_dir(d):
    return {n: hashlib.sha256(open(os.path.join(d, n), "rb").read()).hexdigest() for n in sorted(os.listdir(d))}


X_ids = {}


def build(out_dir, log=print):
    t0 = time.time()
    W = generate(log=log)
    gold = json.load(open(C.GOLD_CITATIONS_FILE, encoding="utf-8"))
    require("step 7 gold citations", check_gold(W, gold))
    log(f"step 7: gold citations for {len(gold)} showcases")
    if os.path.isdir(out_dir):
        for n in os.listdir(out_dir):
            os.remove(os.path.join(out_dir, n))
    ids = X.export(W, out_dir, gold, log=log)
    X_ids.update(ids.maps)
    require("step 8 export and loader", check_export(out_dir, W))
    rows = F.build(out_dir)
    X.write_facts(out_dir, rows)
    baselines = {name: S.evaluate_ranking(out_dir, {q: fn(Fiktivbanken(out_dir, q)) for q in (1, 2)})
                 for name, fn in (("B0 rules only", S.b0), ("B1 declared-field heuristic", S.b1))}
    facts = S.load_facts(out_dir)
    empty = [a for a, f in facts.items() if f.get("customer.occupation_or_business", ("", ""))[1] == "empty"]
    require("step 9 facts", [] if len(facts) == 50 and empty else [f"facts for {len(facts)} alerts; empty-field alerts {len(empty)}"])
    with open(os.path.join(out_dir, "showcase.csv"), encoding="utf-8", newline="") as f:
        show = {r["showcase_id"]: r["alert_id"] for r in csv.DictReader(f) if r["alert_id"]}
    stale = citations.stale_from_facts(facts, show)
    require("step 9 stale records", [] if stale == citations.STALE_RECORD else
            [f"gold STALE_RECORD {sorted(citations.STALE_RECORD)} but facts give {sorted(stale)}"])
    log(f"step 9: {len(rows)} facts for {len(facts)} alerts; baselines: " + "; ".join(
        f"{k}: pooled AUC {v['pooled (within-queue rank)']['auc']}" for k, v in baselines.items()))
    lk = L.run(out_dir)
    require("step 10 leakage", L.check(lk))
    log(f"step 10 leakage: classifier AUC {lk['classifier_auc']}, single features {lk['single_feature_auc']}, "
        f"counterparty first-seen AUC {lk['counterparty_first_seen_auc']}")
    X.write_manifest(W, out_dir, {"baselines": baselines, "leakage": lk})
    require("step 11 publication checks", readme.publication_checks(out_dir))
    readme.write(out_dir, W, baselines, lk)
    log("step 11: postal areas coarse, institutions from the fictional lists; README written; "
        "names for the register check in datagen/publication_names.csv")
    log(f"done in {time.time() - t0:.0f}s")
    return W


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=C.OUT_DIR)
    ap.add_argument("--check-repro", action="store_true", help="build again in a separate process and compare bytes")
    args = ap.parse_args()
    try:
        build(args.out)
        if args.check_repro:
            tmp = tempfile.mkdtemp(prefix="fiktivbanken-")
            try:
                # a separate process with a different string-hash seed, so set ordering cannot hide
                env = dict(os.environ, PYTHONHASHSEED="12345")
                subprocess.run([sys.executable, os.path.abspath(__file__), "--out", tmp], env=env, check=True,
                               stdout=subprocess.DEVNULL)
                a, b = sha_dir(args.out), sha_dir(tmp)
                diff = [n for n in sorted(set(a) | set(b)) if a.get(n) != b.get(n)]
                require("step 10 reproducibility", [f"{n} differs between two builds" for n in diff])
                print(f"step 10 reproducibility: {len(a)} files byte-identical across two builds")
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
    except CheckFailed as e:
        print(f"CHECK FAILED - {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
