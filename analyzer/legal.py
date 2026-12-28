"""Date-aware legal search, copied from research/round4/partb (evaluate.py, index.py): the best
arm there, hybrid Qwen3-Embedding-4B plus keywords with a hard date filter, with binding texts
and guidance ranked separately from decisions and preparatory works.

Questions are fixed templates chosen from the alert's rules and customer record, so the legal
ground offered to the model is deterministic and inspectable.
"""
import json
import re
from datetime import date
import urllib.request

import numpy as np

import config as K

QWEN_INSTRUCT = ("Instruct: Given a question about anti-money-laundering rules, retrieve the legal provision "
                 "or document passage that answers it\nQuery: ")
LAW_KINDS = "('statute', 'regulation', 'eu_regulation', 'draft_guideline')"

BASE_QUESTIONS = [
    "Which rule says the bank must monitor ongoing business relationships to detect transactions that deviate from what it knows about the customer?",
    "Which provision obliges a bank to examine a transaction flagged by its monitoring system and decide whether there are reasonable grounds to suspect money laundering?",
    "Where is the obligation to report suspicions of money laundering to the financial intelligence unit?",
    "What must the bank record and keep about its assessment of an alert, including when the alert is closed without a report?",
    # Swedish phrasing: the English one misses the Swedish retention section (5 kap. 3 §)
    "Hur länge ska handlingar och uppgifter om åtgärder för kundkännedom och bedömningen av misstänkta transaktioner bevaras?",
]
RULE_QUESTIONS = {
    "R1": ["Repeated cash deposits just below the bank's internal limit: must the bank examine the origin of the funds?"],
    "R2": ["Many incoming instant payments from different senders forwarded quickly: must the bank examine the purpose of the transactions?"],
    "R3": ["Must the bank examine the origin and purpose of transactions that are unusually large or lack an apparent economic purpose?",
           "May the bank carry out a transaction it suspects is part of money laundering?"],
    "R4": ["Must the bank examine the origin and purpose of transactions that are unusually large or lack an apparent economic purpose?"],
    "R5": ["May the bank carry out a transaction it suspects is part of money laundering?"],
    "R6": ["Which provision defines who is a politically exposed person and requires the bank to assess whether a customer is one?",
           "What measures must the bank take if the customer is a politically exposed person or a family member of one?"],
}
KYC_QUESTION = "Which provision requires the bank to keep its knowledge of the customer up to date and sufficient?"
BACKLOG_QUESTION = ("An alert has been left unhandled for months. Has the supervisor criticised a bank for missing "
                    "procedures on prioritisation and time frames for handling alerts?")
BACKLOG_DAYS = 30  # an alert open longer than this on the queue day gets the backlog question


def embed(texts):
    body = json.dumps({"model": K.EMBED_MODEL, "input": texts, "truncate": True,
                       "options": {"num_ctx": 8192}}).encode("utf-8")
    req = urllib.request.Request(K.OLLAMA_EMBED, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        v = np.array(json.loads(r.read())["embeddings"], dtype=np.float32)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def fts_text(q):
    return re.sub(r"[^\w\s]", " ", q)


class LegalSearch:
    def __init__(self):
        import lancedb
        from lancedb.rerankers import RRFReranker
        self.tbl = lancedb.connect(K.LEGAL_INDEX).open_table("units")
        self.rrf = RRFReranker

    def search(self, question, date):
        vec = embed([QWEN_INSTRUCT + question])[0].tolist()
        where = f"valid_from <= '{date}' AND valid_to_s >= '{date}'"
        out = []
        for lane, k in ((f"kind IN {LAW_KINDS}", K.LAW_PER_QUERY), (f"kind NOT IN {LAW_KINDS}", K.MATERIAL_PER_QUERY)):
            s = (self.tbl.search(query_type="hybrid", vector_column_name="vec_qwen").vector(vec)
                 .text(fts_text(question)).rerank(self.rrf()).where(f"{where} AND {lane}", prefilter=True))
            for r in s.limit(k).select(["doc", "ref", "version", "valid_from", "valid_to_s", "kind", "lang", "text"]).to_list():
                out.append({"doc": r["doc"], "ref": r["ref"], "version": r["version"], "valid_from": r["valid_from"],
                            "valid_to": None if r["valid_to_s"] == "9999-12-31" else r["valid_to_s"], "kind": r["kind"],
                            "lang": r["lang"], "text": r["text"]})
        return out


def questions_for(alert, customer, as_of=None):
    qs = list(BASE_QUESTIONS)
    if as_of and (date.fromisoformat(as_of[:10]) - date.fromisoformat(alert["raised_at"][:10])).days > BACKLOG_DAYS:
        qs.append(BACKLOG_QUESTION)
    for rule in alert["rule_ids"]:
        for q in RULE_QUESTIONS.get(rule, []):
            if q not in qs:
                qs.append(q)
    missing = [f for f in ("occupation_or_business", "expected_monthly_turnover_sek", "declared_purpose") if not customer.get(f)]
    if missing or "R6" in alert["rule_ids"]:
        qs.append(KYC_QUESTION)
    return qs


def candidates(search, alert, customer, on, as_of=None):
    """Provisions in force on the date `on`, deduplicated, each with a short id (L1, L2, ...)."""
    seen, out = {}, []
    for q in questions_for(alert, customer, as_of):
        for r in search.search(q, on):
            key = (r["doc"], r["ref"], r["version"])
            if key in seen:
                seen[key]["questions"].append(q)
                continue
            r["questions"] = [q]
            r["id"] = f"L{len(out) + 1}"
            seen[key] = r
            out.append(r)
    return out
