"""Step 7 (search part): run the date-aware legal search from research/round4/partb at each
showcase alert's own date and print the results for review by hand.

The reviewed choice is stored in datagen/gold_citations.json; build.py copies it into
showcase.csv. This script needs the part-B index and Ollama, and runs with the part-B venv:
  research/round4/partb/.venv/Scripts/python datagen/citations.py [--json out.json]
The arm is the best one from part B: hybrid Qwen3-Embedding-4B plus keywords, hard date filter,
binding texts ranked separately from decisions and the bill (two lanes, 5 each).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARTB = os.path.join(os.path.dirname(HERE), "research", "round4", "partb")
sys.path.insert(0, PARTB)

# Queries per showcase: the part-B test questions it illustrates (their text), plus a question
# written for the showcase where no test question fits. Dates are the alert's raised-at date.
SHOWCASES = {
    "S01": ("2026-04-10", ["Q14", "Q01", "Q12"]),
    "S02": ("2028-04-10", ["Q15", "Q02", "Q13", "Q09"]),
    "S03": ("2026-04-10", ["Q08", "Q01"]),
    "S04": ("2026-04-10", ["Q06", "Q10"]),
    "S05": ("2028-04-10", ["Q30", "Q07", "Q11"]),
    "S06": ("2026-04-10", ["Q01", "Q12"]),
    "S07": ("2026-04-10", ["Q16"]),
    "S08": ("2026-04-10", ["Which provision requires the bank to keep its knowledge of the customer up to date, for example when occupation and expected turnover are missing from the customer record?"]),
    "S09": ("2026-01-05", ["Q18", "Q21", "Q01"]),
    "S10": ("2026-04-10", ["Q33", "Q35"]),
    "S11": ("2026-04-10", ["Q35", "Q33"]),
    "S12": ("2028-04-10", ["Q34"]),
}


# Reviewed by hand on 2026-10-19 against the search output above (see docs/history.md).
# required: a narrative's legal ground must cite these; acceptable: citing them is also correct.
GOLD = {
    "S01": dict(required=[("SFS 2017:630", "4 kap. 1 §"), ("SFS 2017:630", "4 kap. 2 §")],
                acceptable=[("FI Trustly 2022", "p. 38")],
                note="Monitoring duty and the duty to assess the deviation; Trustly p. 38 is the precedent for alerts closed with a generic comment."),
    "S02": dict(required=[("AMLR 2024/1624", "Art. 26"), ("AMLR 2024/1624", "Art. 69"), ("AMLR 2024/1624", "Art. 77")],
                acceptable=[],
                note="After the switch: ongoing monitoring, assessment and reporting, record of the assessment. Search missed Art. 77 for Q15 but found it for Q09."),
    "S03": dict(required=[("SFS 2017:630", "4 kap. 2 §"), ("SFS 2017:630", "5 kap. 3 §")],
                acceptable=[("SFS 2017:630", "4 kap. 1 §")],
                note="Low-priority look-alike: the assessment is still required and its record kept five years. Search missed 5 kap. 3 § at this date (Q08)."),
    "S04": dict(required=[("SFS 2017:630", "4 kap. 2 §"), ("SFS 2017:630", "4 kap. 3 §"), ("SFS 2017:630", "3 kap. 3 §")],
                acceptable=[("SFS 2017:630", "4 kap. 1 §")],
                note="Assessment, report to the Police Authority, and refraining from the transaction."),
    "S05": dict(required=[("AMLR 2024/1624", "Art. 34"), ("AMLR 2024/1624", "Art. 69"), ("AMLR 2024/1624", "Art. 71")],
                acceptable=[("AMLR 2024/1624", "Art. 26")],
                note="Unusually large transactions without apparent purpose (Q30's answer key), reporting, refraining."),
    "S06": dict(required=[("SFS 2017:630", "4 kap. 1 §"), ("SFS 2017:630", "4 kap. 2 §")],
                acceptable=[("SFS 2017:630", "5 kap. 3 §")],
                note="Same legal ground as S01; the assessment comes out the other way."),
    "S07": dict(required=[("FI SEB order 2020", "p. 7"), ("FI SEB order 2020", "p. 8"), ("FI SEB order 2020", "p. 9")],
                acceptable=[("SFS 2017:630", "4 kap. 1 §")],
                note="No queue alert exists; these are the citations for a review of the suppression setting. Search found pp. 8-9 at this date, p. 7 for S09."),
    "S08": dict(required=[("SFS 2017:630", "3 kap. 13 §")],
                acceptable=[("SFS 2017:630", "4 kap. 2 §")],
                note="Knowledge of the customer must be current and sufficient; the empty fields are a KYC gap."),
    "S09": dict(required=[("SFS 2017:630", "4 kap. 2 §"), ("FI Länsförsäkringar Bank 2022", "p. 12")],
                acceptable=[("SFS 2017:630", "2 kap. 8 §"), ("FI Länsförsäkringar Bank 2022", "p. 11"),
                            ("FI Länsförsäkringar Bank 2022", "p. 13")],
                note="Backlog: on 2026-01-05 (and on the queue day) the AMLA draft guideline (2026-06-03) did not exist, so Q21's answer is not citable here; FI's Länsförsäkringar decision is the precedent."),
    "S10": dict(required=[("SFS 2017:630", "1 kap. 8 §"), ("SFS 2017:630", "3 kap. 10 §")],
                acceptable=[("SFS 2017:630", "3 kap. 13 §"), ("SFS 2017:630", "3 kap. 19 §")],
                note="PEP definition (point 5) and the duty to assess PEP status; the record must be corrected. 3 kap. 20 § (end of a public function) does not apply. Search missed 1 kap. 8 § (Q35)."),
    "S11": dict(required=[("SFS 2017:630", "3 kap. 10 §")],
                acceptable=[("SFS 2017:630", "1 kap. 8 §")],
                note="The bank must assess whether the customer is a PEP; a namesake hit with a different birth year does not make the customer one."),
    "S12": dict(required=[("AMLR 2024/1624", "Art. 42"), ("AMLR 2024/1624", "Art. 46")],
                acceptable=[("AMLR 2024/1624", "Art. 20")],
                note="After the switch: PEP measures (Art. 42) extended to family members (Art. 46); Art. 20(1)(g) requires determining the status."),
}
# Added to the acceptable tier of every queued showcase (v1.1, 2026-10-20): the duties that apply to
# handling any alert (monitoring, assessment, keeping the record), and for the crime showcases also
# reporting and refraining. Citing them is legally right even where the hand list above leaves them
# out; the first Haiku runs cited them and were marked wrong for it.
SWITCH = "2027-07-10"  # AMLR applies from this date
BASE = {"SE": [("SFS 2017:630", "4 kap. 1 §"), ("SFS 2017:630", "4 kap. 2 §"), ("SFS 2017:630", "5 kap. 3 §")],
        "EU": [("AMLR 2024/1624", "Art. 26"), ("AMLR 2024/1624", "Art. 77")]}
SUSPICION = {"SE": [("SFS 2017:630", "4 kap. 3 §"), ("SFS 2017:630", "3 kap. 3 §")],
             "EU": [("AMLR 2024/1624", "Art. 69"), ("AMLR 2024/1624", "Art. 71")]}
CRIME = {"S01", "S02", "S04", "S05", "S09"}
NO_ALERT = {"S07"}  # no queue alert; its citations are for reviewing the suppression setting
GOLD["S11"]["acceptable"].append(("SFS 2017:630", "3 kap. 13 §"))  # the screening hit is a reason to check the record
# v1.3: S09's finding on alert handling (no rules for prioritisation or time frames) is on p. 12; p. 11 is
# mostly model validation and p. 13 the conclusion under 2 kap. 8 §, so both are acceptable, not required.
# S11: the PEP measures (3 kap. 19 §) are what is at stake if the status check finds a PEP.
GOLD["S11"]["acceptable"].append(("SFS 2017:630", "3 kap. 19 §"))
# v1.2: where the data shows the customer record is out of date, keeping customer knowledge current
# (3 kap. 13 §) is legal ground too. Out of date: 30-day inflow at least twice the declared expected
# turnover, or a required field empty (facts turnover.in_30d_vs_declared, customer.empty_fields).
# build.py checks this set against facts.csv. After the switch, AMLR Art. 26 (in BASE) covers it.
STALE_RATIO = 2.0
STALE_RECORD = {"S01", "S02", "S03", "S04", "S05", "S06", "S08", "S09"}
KEEP_CURRENT = {"SE": [("SFS 2017:630", "3 kap. 13 §")], "EU": []}


def stale_from_facts(facts, showcase_alerts):
    """Showcases whose customer record the facts show to be out of date (see STALE_RECORD)."""
    out = set()
    for sid, aid in showcase_alerts.items():
        f = facts[aid]
        ratio = f.get("turnover.in_30d_vs_declared", ("", ""))[0]
        if f.get("customer.empty_fields", ("", ""))[0] or (ratio and float(ratio) >= STALE_RATIO):
            out.add(sid)
    return out


def widened(sid):
    g = GOLD[sid]
    if sid in NO_ALERT:
        return g["acceptable"]
    regime = "SE" if SHOWCASES[sid][0] < SWITCH else "EU"
    extra = (BASE[regime] + (SUSPICION[regime] if sid in CRIME else [])
             + (KEEP_CURRENT[regime] if sid in STALE_RECORD else []))
    have = set(g["required"]) | set(g["acceptable"])
    return g["acceptable"] + [c for c in extra if c not in have]


TEST_CASES = {"S01": "Q14;Q01;Q12", "S02": "Q15;Q02;Q13;Q09", "S03": "Q08", "S04": "Q06;Q10", "S05": "Q30;Q07;Q11",
              "S06": "", "S07": "Q16", "S08": "", "S09": "Q18;Q21", "S10": "Q33;Q35", "S11": "Q33;Q35", "S12": "Q34"}


def write_gold():
    """Resolve each gold citation to the version in force at the showcase's date and write
    gold_citations.json. Runs with the system Python: reads only units.jsonl."""
    units = [json.loads(l) for l in open(os.path.join(PARTB, "data", "units.jsonl"), encoding="utf-8")]
    out = {}
    for sid, g in GOLD.items():
        d = SHOWCASES[sid][0]
        rows = []
        for tier, cites in (("required", g["required"]), ("acceptable", widened(sid))):
            for doc, ref in cites:
                hit = [u for u in units if u["doc"] == doc and u["ref"] == ref and u["valid_from"] <= d <= (u["valid_to"] or "9999-12-31")]
                if not hit:
                    raise SystemExit(f"{sid}: {doc} {ref} has no version in force on {d}")
                u = hit[0]
                rows.append({"doc": doc, "ref": ref, "version": u["version"], "valid_from": u["valid_from"],
                             "valid_to": u["valid_to"], "tier": tier})
        out[sid] = {"date": d, "test_cases": TEST_CASES[sid], "citations": rows, "note": g["note"]}
    with open(os.path.join(HERE, "gold_citations.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"wrote gold citations for {len(out)} showcases")


def main():
    if "--write-gold" in sys.argv:
        return write_gold()
    import lancedb
    from lancedb.rerankers import RRFReranker

    from evaluate import LAW_KINDS, QWEN_INSTRUCT, date_filter, fts_text
    from index import embed

    qs = {json.loads(l)["qid"]: json.loads(l) for l in open(os.path.join(PARTB, "questions.jsonl"), encoding="utf-8")}
    tbl = lancedb.connect(os.path.join(PARTB, "data", "lancedb")).open_table("units")
    out = {}
    for sid, (d, queries) in SHOWCASES.items():
        out[sid] = {"date": d, "queries": []}
        for q in queries:
            text = qs[q]["question"] if q in qs else q
            vec = embed("qwen3-embedding:4b", [QWEN_INSTRUCT + text])[0].tolist()
            rows = []
            for lane in (f"kind IN {LAW_KINDS}", f"kind NOT IN {LAW_KINDS}"):
                s = (tbl.search(query_type="hybrid", vector_column_name="vec_qwen").vector(vec)
                     .text(fts_text(text)).rerank(RRFReranker()).where(f"{date_filter(d)} AND {lane}", prefilter=True))
                rows += s.limit(5).select(["doc", "ref", "version", "valid_from", "valid_to_s"]).to_list()
            res = [[r["doc"], r["ref"], r["version"], r["valid_from"], r["valid_to_s"]] for r in rows]
            out[sid]["queries"].append({"query": q, "gold_for_question": qs[q]["gold"] if q in qs else None,
                                        "question_date": qs[q]["date"] if q in qs else d, "results": res})
            print(f"{sid} @ {d}  {q}" + (f" (question dated {qs[q]['date']}, gold {qs[q]['gold']})" if q in qs else ""))
            for i, r in enumerate(res, 1):
                print(f"   {i:2d}. {r[0]} | {r[1]} | {r[2]} | {r[3]}..{r[4]}")
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8", newline="\n") as f:
            json.dump(out, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
