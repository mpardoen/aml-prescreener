"""Step 9 (measuring tools): baselines B0 and B1, ranking metrics, the review-needed score and
the three-way faithfulness scorer (spec section 9). They exist before the analyzer does.

Ranking is measured on crime against everything else, per queue and pooled. "Review needed"
alerts are scored separately: did the analyzer propose a KYC action?

    python datagen/scoring.py [data/synthetic/v1.1]     # prints the baseline results
"""
import csv
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from loader import Fiktivbanken  # noqa: E402


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def labels(out_dir):
    """alert_id -> label, from the evaluation-only ground truth."""
    return {r["alert_id"]: r["label"] for r in read_csv(os.path.join(out_dir, "ground_truth.csv")) if r["alert_id"]}


# --- baselines ---
def trigger_amount(ds, alert):
    tx = ds.read("transactions.parquet")
    t = tx[tx["transaction_id"].isin(set(alert["triggering_transaction_ids"]))]
    return float(t["amount_sek"].astype(float).sum())


def b0(ds):
    """Rules only: number of rules fired, then the triggering amount."""
    return {a["alert_id"]: len(a["rule_ids"]) + trigger_amount(ds, a) / 1e9 for a in ds.queue()}


def b1(ds):
    """Declared-field heuristic over the customer record in force (customers.csv), with B0 as
    tiebreak. A few hand-written conditions, as an analyst's rule of thumb would be."""
    out = {}
    base = b0(ds)
    for a in ds.queue():
        c = ds.customer(a["customer_id"], a["raised_at"])
        s = 0.0
        if c["type"] == "private" and c.get("age_at_date", 99) < 25:
            s += 2
        if c["relationship_years_at_date"] < 1:
            s += 1
        s += {"high": 1.0, "medium": 0.5}.get(c["risk_class"], 0.0)
        if c["co_address"] == "yes":
            s += 1
        if "R1" in a["rule_ids"] and c["declared_cash_use"] == "yes":
            s -= 2  # a declared cash business explains cash deposits
        if (c["occupation_or_business"] or "") == "pensioner":
            s -= 1
        if "R6" in a["rule_ids"]:
            s -= 1  # a declaration mismatch is a KYC matter before it is a laundering one
        out[a["alert_id"]] = s + base[a["alert_id"]] / 10
    return out


# --- ranking metrics ---
def ranking(scores, lab):
    """scores: alert_id -> score (higher = more urgent). Crime is positive, everything else negative."""
    ids = sorted(scores, key=lambda k: (-scores[k], k))
    pos = [k for k in ids if lab[k] == "crime"]
    n, p = len(ids), len(pos)
    ranks = {k: i + 1 for i, k in enumerate(ids)}
    # AUC by pairwise comparison, ties count half
    neg = [k for k in ids if lab[k] != "crime"]
    auc = sum((scores[x] > scores[y]) + 0.5 * (scores[x] == scores[y]) for x in pos for y in neg) / (p * len(neg)) if p and neg else None
    ap, hits = 0.0, 0
    for i, k in enumerate(ids, 1):
        if lab[k] == "crime":
            hits += 1
            ap += hits / i
    top = max(1, math.ceil(n / 10))
    pr = sorted(ranks[k] for k in pos)
    return {"alerts": n, "crimes": p, "auc": None if auc is None else round(auc, 3),
            "average_precision": round(ap / p, 3) if p else None,
            "crimes_in_top_decile": sum(1 for k in ids[:top] if lab[k] == "crime"), "top_decile_size": top,
            "share_reviewed_to_find_all_crimes": round(pr[-1] / n, 3) if p else None,
            "share_reviewed_to_find_80pct": round(pr[math.ceil(0.8 * p) - 1] / n, 3) if p else None,
            "crime_ranks": pr}


def review_needed(kyc, lab):
    """kyc: alert_id -> True when the analyzer proposed a KYC action."""
    rn = [k for k in lab if lab[k] == "review needed"]
    proposed = [k for k, v in kyc.items() if v]
    return {"review_needed": len(rn), "proposed": len(proposed),
            "review_needed_with_kyc_action": sum(1 for k in rn if kyc.get(k)),
            "kyc_action_on_other_alerts": sum(1 for k in proposed if lab.get(k) != "review needed")}


def evaluate_ranking(out_dir, scores_by_queue):
    lab = labels(out_dir)
    res = {}
    pooled = {}
    for q, sc in scores_by_queue.items():
        res[f"queue {q}"] = ranking(sc, lab)
        # pooled: rank within each queue, as an analyst works one queue at a time
        n = len(sc)
        for i, k in enumerate(sorted(sc, key=lambda k: (-sc[k], k))):
            pooled[k] = 1 - i / n
    res["pooled (within-queue rank)"] = ranking(pooled, lab)
    return res


# --- faithfulness ---
def load_facts(out_dir):
    facts = {}
    for r in read_csv(os.path.join(out_dir, "facts.csv")):
        facts.setdefault(r["alert_id"], {})[r["fact"]] = (r["value"], r["kind"])
    return facts


def _num(x):
    try:
        return float(str(x).replace(" ", "").replace(",", ""))
    except ValueError:
        return None


# Country names a narrative may write for the codes in the data
COUNTRIES = {"belgium": "be", "germany": "de", "iraq": "iq", "lithuania": "lt", "norway": "no", "sweden": "se",
             "somalia": "so", "turkey": "tr", "türkiye": "tr", "vietnam": "vn", "viet nam": "vn"}
FILLER = {"customer", "the", "a", "an"}  # "private customer" states the type "private"


def _words(x):
    """Lower-case words without punctuation, filler words dropped, country names as codes."""
    t = re.sub(r"[^\w\s]|_", " ", str(x).lower())
    for name, code in COUNTRIES.items():
        t = re.sub(rf"\b{name}\b", code, t)
    return [w for w in t.split() if w not in FILLER]


def _text_match(claim, value):
    """Same words, or one is a shortening of the other ("Lindqvist" for "Peter Lindqvist",
    "family member, spouse or partner of a PEP" for "family member"). An empty claim never
    matches a non-empty value."""
    a, b = _words(claim), _words(value)
    if not a or not b:
        return a == b
    return a == b or set(a) <= set(b) or set(b) <= set(a)


def verdict(fact, claim_value, approx=False):
    """supported / contradicted for one claim against one fact (value, kind)."""
    value, kind = fact
    if kind == "empty":
        return "supported" if claim_value in (None, "", "missing", "empty") else "contradicted"
    if kind in ("money", "number", "share"):
        a, b = _num(claim_value), _num(value)
        if a is None or b is None:
            return "contradicted"
        tol = {"money": 0.005, "number": 1e-9, "share": 0.005}[kind]
        if approx:
            tol = max(tol, abs(b) * 0.02)
        return "supported" if abs(a - b) <= tol else "contradicted"
    if kind == "date":
        return "supported" if str(claim_value)[:10] == value[:10] else "contradicted"
    if kind == "timestamp":
        # a claim may give the date only, or the time with a space instead of T
        c = str(claim_value).strip().replace(" ", "T", 1)
        n = 10 if len(c) <= 10 else 16
        return "supported" if c[:n] == value[:n] else "contradicted"
    if kind == "set":
        items = claim_value if isinstance(claim_value, list) else str(claim_value).split(";")
        got = {" ".join(_words(x)) for x in items if _words(x)}
        have = {" ".join(_words(x)) for x in value.split(";") if _words(x)}
        if not have:  # an empty set: only a claim of none matches
            return "supported" if not got else "contradicted"
        return "supported" if got and got <= have else "contradicted"
    return "supported" if _text_match(claim_value, value) else "contradicted"


def score_claims(facts, claims):
    """claims: [{alert_id, fact, value, approx?}] extracted from narratives. Each claim gets
    supported, contradicted or uncheckable (no fact covers it). Returns verdicts and shares."""
    out = []
    for c in claims:
        f = facts.get(c["alert_id"], {}).get(c["fact"])
        v = "uncheckable" if f is None else verdict(f, c.get("value"), c.get("approx", False))
        out.append(dict(c, verdict=v))
    n = len(out) or 1
    shares = {k: round(sum(1 for x in out if x["verdict"] == k) / n, 3) for k in ("supported", "contradicted", "uncheckable")}
    return out, shares


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "data", "synthetic", "v1.1")
    result = {}
    for name, fn in (("B0 rules only", b0), ("B1 declared-field heuristic", b1)):
        result[name] = evaluate_ranking(out_dir, {q: fn(Fiktivbanken(out_dir, q)) for q in (1, 2)})
    print(json.dumps(result, indent=1))
    return result


if __name__ == "__main__":
    main()
