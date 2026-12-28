"""Score the two-lane arms per lane: a question whose answer is a binding text or guidance counts
as found when it is in the law lane (results 1-5); a decision or bill page when it is in the
material lane (results 6-10). Prints one line per arm and the questions missed.
Run: python -I lanes.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LAW = ("SFS 2017:630", "FFFS 2017:11", "AMLR 2024/1624", "AMLA draft GL Art. 26(5)")
qs = {json.loads(l)["qid"]: json.loads(l) for l in open(os.path.join(HERE, "questions.jsonl"), encoding="utf-8")}
runs = [json.loads(l) for l in open(os.path.join(HERE, "results", "runs.jsonl"), encoding="utf-8")]
for arm in sorted({r["arm"] for r in runs if "two lanes" in r["arm"]}):
    found, at1, missed = 0, 0, []
    for r in (x for x in runs if x["arm"] == arm):
        q = qs[r["qid"]]
        gold = {tuple(g) for g in q["gold"]}
        lane = r["results"][:5] if q["gold"][0][0] in LAW else r["results"][5:]
        hits = [i for i, x in enumerate(lane) if (x[0], x[1]) in gold and x[3] <= q["date"] <= x[4]]
        if hits:
            found += 1
            at1 += hits[0] == 0
        else:
            missed.append(r["qid"])
    print(f"{arm}: found in its lane {found}/{len(qs)}, first in its lane {at1}/{len(qs)}; missed {' '.join(missed)}")
