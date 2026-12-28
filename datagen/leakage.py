"""Step 10: leakage checks on the published files.

Injected cases sit near the queue days by design (the queues are enriched, spec section 1), so the
calendar date separates them trivially. The checks therefore compare like with like: every
injected transaction against background transactions on the same channel on the same day.
Inside those matched sets, a trivial classifier on the ID, the row position and the time of day
must do no better than chance. For counterparties, first-seen dates and reference texts must not
separate the parties used by injected cases from the others. Digits in reference texts (invoice
and OCR numbers) are masked before texts are compared.
"""
import csv
import os
import re

import numpy as np
import pandas as pd

AUC_BAND = (0.40, 0.60)
B32 = {c: i for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ234567")}


def auc(score, y):
    """Mann-Whitney AUC with ties counted half."""
    score, y = np.asarray(score, float), np.asarray(y, bool)
    order = score.argsort(kind="mergesort")
    ranks = np.empty(len(score))
    s = score[order]
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    p, n = y.sum(), (~y).sum()
    return float((ranks[y].sum() - p * (p + 1) / 2) / (p * n))


def nb_classifier_auc(feats, y, seed=0, folds=2):
    """A trivial classifier: per-feature binned log-likelihood ratios (naive Bayes with add-one
    smoothing), cross-validated. Features must be small non-negative integers (bins)."""
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(y))
    out = np.zeros(len(y))
    for f in range(folds):
        test = idx[f::folds]
        train = np.setdiff1d(idx, test)
        sc = np.zeros(len(test))
        for col in feats.T:
            nb = int(col.max()) + 1
            pos = np.bincount(col[train][y[train]], minlength=nb) + 1
            neg = np.bincount(col[train][~y[train]], minlength=nb) + 1
            llr = np.log(pos / pos.sum()) - np.log(neg / neg.sum())
            sc += llr[col[test]]
        out[test] = sc
    return auc(out, y)


def injected_ids(out_dir):
    ids = set()
    with open(os.path.join(out_dir, "ground_truth.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            ids.update(x for x in r["transaction_ids"].split(";") if x)
    return ids


def run(out_dir):
    tx = pd.read_parquet(os.path.join(out_dir, "transactions.parquet"))
    tx["row"] = np.arange(len(tx))
    inj = injected_ids(out_dir)
    tx["injected"] = tx["transaction_id"].isin(inj)
    t = pd.to_datetime(tx["timestamp"], utc=True, format="ISO8601").dt.tz_convert("Europe/Stockholm")
    tx["day"] = t.dt.strftime("%Y-%m-%d")
    tx["hour"], tx["minute"], tx["second"] = t.dt.hour, t.dt.minute, t.dt.second
    tx["text"] = tx["reference"].map(lambda x: re.sub(r"\d", "#", x))
    keys = set(zip(tx.loc[tx["injected"], "channel"], tx.loc[tx["injected"], "day"]))
    m = tx[pd.Series([k in keys for k in zip(tx["channel"], tx["day"])], index=tx.index)].copy()
    y = m["injected"].to_numpy()
    # row position within the matched (channel, day) group, as a rank in (0, 1]
    m["row_in_group"] = m.groupby(["channel", "day"])["row"].rank(pct=True)
    m["id_value"] = m["transaction_id"].map(lambda s: sum(B32[c] * 32 ** (9 - i) for i, c in enumerate(s[3:]))) / 32 ** 10
    res = {"transactions": len(tx), "injected": int(tx["injected"].sum()), "matched_background": int((~m["injected"]).sum())}
    single = {}
    for f in ("id_value", "row_in_group", "hour", "minute", "second"):
        single[f] = round(auc(m[f], y), 3)
    res["single_feature_auc"] = single
    bins = np.column_stack([
        (m["id_value"] * 32).astype(int), (m["row_in_group"] * 20).clip(0, 19).astype(int),
        m["hour"], m["minute"] // 5, m["second"] // 5,
    ]).astype(int)
    res["classifier_auc"] = round(nb_classifier_auc(bins, y), 3)
    # reference texts: share of injected transactions whose text never occurs in background ones
    bg_texts = set(tx.loc[~tx["injected"], "text"])
    inj_tx = tx[tx["injected"]]
    res["injected_texts_absent_from_background"] = round(float((~inj_tx["text"].isin(bg_texts)).mean()), 4)
    freq = tx.loc[~tx["injected"], "text"].value_counts()
    # reported, not required: on the matched transactions, how common each text is in background
    res["reference_text_frequency_auc_transactions"] = round(auc(m["text"].map(freq).fillna(0), y), 3)
    for text in ("koncernlån", "aktieägartillskott"):
        res[f"background_uses_of_{text}"] = int(((~tx["injected"]) & tx["reference"].str.contains(text, case=False)).sum())
    # counterparties
    cps = pd.read_csv(os.path.join(out_dir, "counterparties.csv"), dtype=str, keep_default_na=False)
    used_inj = set(tx.loc[tx["injected"], "counterparty_id"].dropna())
    cps["injected"] = cps["counterparty_id"].isin(used_inj)
    fs = pd.to_datetime(cps["first_seen"]).astype("int64") // 86400_000_000_000
    res["counterparties"] = len(cps)
    res["counterparties_used_by_cases"] = int(cps["injected"].sum())
    res["counterparty_first_seen_auc"] = round(auc(fs, cps["injected"]), 3)
    # per counterparty: how common (in background) the texts on its transactions are
    cp_text = tx.dropna(subset=["counterparty_id"]).assign(f=lambda x: x["text"].map(freq).fillna(0))
    mean_f = cp_text.groupby("counterparty_id")["f"].mean()
    res["counterparty_reference_text_auc"] = round(auc(cps["counterparty_id"].map(mean_f).fillna(0), cps["injected"]), 3)
    kinds = cps[cps["injected"]][["kind", "bank_country"]].drop_duplicates()
    sub = cps.merge(kinds, on=["kind", "bank_country"])
    res["counterparty_first_seen_auc_same_kind_and_country"] = round(
        auc(pd.to_datetime(sub["first_seen"]).astype("int64") // 86400_000_000_000, sub["injected"]), 3)
    return res


def check(res):
    errors = []
    lo, hi = AUC_BAND
    for f, v in res["single_feature_auc"].items():
        if not lo <= v <= hi:
            errors.append(f"transactions: feature {f} separates injected from background (AUC {v})")
    if not lo <= res["classifier_auc"] <= hi:
        errors.append(f"transactions: trivial classifier AUC {res['classifier_auc']}")
    if res["injected_texts_absent_from_background"] > 0.01:
        errors.append(f"{res['injected_texts_absent_from_background']:.1%} of injected transactions use a reference text background never uses")
    for k in ("counterparty_first_seen_auc", "counterparty_first_seen_auc_same_kind_and_country",
              "counterparty_reference_text_auc"):
        if not lo <= res[k] <= hi:
            errors.append(f"{k} = {res[k]}")
    return errors


if __name__ == "__main__":
    import json
    import sys
    r = run(sys.argv[1])
    print(json.dumps(r, indent=1, ensure_ascii=False))
    print(check(r))
