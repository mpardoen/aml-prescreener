"""Step 1: summary figures from SynthAML (figshare collection 6504421, CC0), spec section 5.

Reads the two raw files from config.SYNTHAML_DIR (outside the repo) and writes only summary
figures to datagen/calibration.json:
- transactions per alerted customer in the 365 days before the alert;
- per-customer channel mix (card / cash / international / wire).

SynthAML amounts are standardised log-DKK and dates are reliable only to the quarter, so amounts
are not used. Run once: .venv/Scripts/python datagen/calibration.py
"""
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config  # noqa: E402

FILES = {
    "synthetic_alerts.csv": "c2b84f8de684c6dc1cfdb3d2bde17cd5",
    "synthetic_transactions.csv": "a7769f595209870ea86ce302bf2bf0da",
}
TYPES = ["Card", "Cash", "International", "Wire"]
QUANTILES = [0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95]


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def qdict(values):
    return {f"p{int(q * 100):02d}": round(float(np.quantile(values, q)), 4) for q in QUANTILES}


def main():
    for name, digest in FILES.items():
        got = md5(os.path.join(config.SYNTHAML_DIR, name))
        if got != digest:
            raise SystemExit(f"{name}: md5 {got}, expected {digest}")
    alerts = pd.read_csv(os.path.join(config.SYNTHAML_DIR, "synthetic_alerts.csv"), parse_dates=["Date"])
    alert_date = alerts.set_index("AlertID")["Date"]
    counts = {}  # AlertID -> per-type counts within 365 days before the alert
    per_alert = np.zeros((len(alerts) + 1, len(TYPES)), dtype=np.int64)
    entries = {"Credit": 0, "Debit": 0}
    for chunk in pd.read_csv(os.path.join(config.SYNTHAML_DIR, "synthetic_transactions.csv"),
                             usecols=["AlertID", "Timestamp", "Entry", "Type"], parse_dates=["Timestamp"],
                             chunksize=2_000_000):
        d = chunk["AlertID"].map(alert_date)
        keep = (chunk["Timestamp"] <= d) & (chunk["Timestamp"] > d - pd.Timedelta(days=365))
        c = chunk[keep]
        for e, n in c["Entry"].value_counts().items():
            entries[e] = entries.get(e, 0) + int(n)
        g = c.groupby(["AlertID", "Type"]).size()
        for (aid, t), n in g.items():
            per_alert[aid, TYPES.index(t)] += n
        print(f"  chunk done, rows {len(chunk)}", flush=True)
    per_alert = per_alert[1:]
    totals = per_alert.sum(axis=1)
    ok = totals > 0
    shares = per_alert[ok] / totals[ok, None]
    out = {
        "source": "SynthAML, figshare collection 6504421 (CC0); synthetic_alerts.csv and synthetic_transactions.csv",
        "md5": FILES,
        "alerts": int(len(alerts)),
        "alerts_with_history": int(ok.sum()),
        "reported_share": round(float((alerts["Outcome"] == "Report").mean()), 4),
        "note": "Each SynthAML alert is one alerted client; history is the 365 days up to the alert date. "
                "Amounts are standardised log-DKK and are not used. Type 'Wire' covers all non-card, non-cash, "
                "domestic transfers.",
        "transactions_per_alerted_customer_365d": {"mean": round(float(totals[ok].mean()), 1), **qdict(totals[ok])},
        "channel_mix_pooled": {t: round(float(per_alert[:, i].sum() / per_alert.sum()), 4) for i, t in enumerate(TYPES)},
        "channel_mix_per_customer": {t: qdict(shares[:, i]) for i, t in enumerate(TYPES)},
        "credit_share": round(entries.get("Credit", 0) / sum(entries.values()), 4),
    }
    with open(config.CALIBRATION_FILE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
