"""Offline tests of the ranking code (analyzer/ranking.py) with made-up scores, and of the
dev / unseen split against the real dataset.

    .venv/Scripts/python analyzer/test_scoring.py
"""
import io
import contextlib
import json
import os
import random
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config as K  # noqa: E402

sys.path.insert(0, K.DATAGEN)
import scoring as S  # noqa: E402
from loader import Fiktivbanken  # noqa: E402

import ranking as RK  # noqa: E402
import score_run as SR  # noqa: E402
import score_runs as SRS  # noqa: E402


def labs(crimes, others, rn=0):
    lab = {f"c{i}": "crime" for i in range(crimes)}
    lab.update({f"o{i}": "legitimate" for i in range(others)})
    lab.update({f"r{i}": "review needed" for i in range(rn)})
    return lab


def test_no_ties_matches_scoring():
    rng = random.Random(7)
    for n_crime, n_other in ((3, 27), (1, 14), (4, 31), (2, 8)):
        lab = labs(n_crime, n_other)
        scores = {k: rng.random() for k in lab}
        old = S.ranking(scores, lab)
        new = RK._scope(scores, lab)
        assert new["auc"] == old["auc"], (new["auc"], old["auc"])
        for mode in ("best", "worst"):
            m = new[mode]
            assert round(m["average_precision"], 3) == old["average_precision"]
            assert m["crimes_in_top_decile"] == old["crimes_in_top_decile"] and m["top_decile_size"] == old["top_decile_size"]
            assert round(m["share_reviewed_to_find_all_crimes"], 3) == old["share_reviewed_to_find_all_crimes"]
            assert round(m["share_reviewed_to_find_80pct"], 3) == old["share_reviewed_to_find_80pct"]
            assert m["crime_positions"] == old["crime_ranks"]
    print("ranking: without ties best = worst = datagen/scoring.ranking()")


def test_ties():
    lab = labs(1, 9)
    flat = {k: 50 for k in lab}  # everything tied
    s = RK._scope(flat, lab)
    assert s["auc"] == 0.5
    assert s["best"]["average_precision"] == 1.0 and s["worst"]["average_precision"] == 0.1
    assert (s["best"]["crimes_in_top_decile"], s["worst"]["crimes_in_top_decile"], s["best"]["top_decile_size"]) == (1, 0, 1)
    assert s["best"]["share_reviewed_to_find_all_crimes"] == 0.1 and s["worst"]["share_reviewed_to_find_all_crimes"] == 1.0
    # a tie group in the middle: 2 crimes and 2 others tied at 70, one crime clearly first, rest low
    lab = labs(3, 7)
    sc = {"c0": 90, "c1": 70, "c2": 70, "o0": 70, "o1": 70, **{f"o{i}": 10 for i in range(2, 7)}}
    pb = RK.positions(sc, lab, "best")
    pw = RK.positions(sc, lab, "worst")
    assert sorted(pb[k] for k in ("c0", "c1", "c2")) == [1, 2, 3]
    assert sorted(pw[k] for k in ("c0", "c1", "c2")) == [1, 4, 5]
    pm = RK.positions(sc, lab, "mid")
    assert pm["c1"] == pm["o0"] == 3.5 and pm["c0"] == 1 and pm["o2"] == 8  # the five at 10 hold positions 6-10
    print("ranking: ties ordered best and worst, mid positions")


def test_mid_position_of_trailing_group():
    lab = labs(1, 4)
    sc = {"c0": 9, "o0": 1, "o1": 1, "o2": 1, "o3": 1}
    assert RK.positions(sc, lab, "mid")["o0"] == 3.5  # positions 2-5
    print("ranking: mid position of a trailing group")


def test_pooled():
    lab = {**{f"a{i}": "legitimate" for i in range(9)}, "ac": "crime", **{f"b{i}": "legitimate" for i in range(4)}, "bc": "crime"}
    q1 = {**{f"a{i}": 10 + i for i in range(9)}, "ac": 99}  # crime first in queue 1
    q2 = {**{f"b{i}": 10 + i for i in range(4)}, "bc": 5}  # crime last in queue 2
    ev = RK.evaluate({1: q1, 2: q2}, lab)
    assert set(ev) == {"queue 1", "queue 2", "pooled"}
    assert ev["queue 1"]["auc"] == 1.0 and ev["queue 2"]["auc"] == 0.0
    p = ev["pooled"]
    assert p["alerts"] == 15 and p["crimes"] == 2 and p["best"]["top_decile_size"] == 2
    assert p["best"]["crimes_in_top_decile"] == 1 and p["worst"]["crimes_in_top_decile"] == 1
    # queue 2 crime is last of 5 -> pooled score 0.2, tied with queue 1's 9th of 10: position 13 (best) or 14 (worst) of 15
    assert p["best"]["share_reviewed_to_find_all_crimes"] == round(13 / 15, 3)
    assert p["worst"]["share_reviewed_to_find_all_crimes"] == round(14 / 15, 3)
    # a queue without crimes keeps counts and has no metrics
    ev = RK.evaluate({1: q1, 2: {k: v for k, v in q2.items() if k != "bc"}}, lab)
    assert ev["queue 2"]["crimes"] == 0 and "best" not in ev["queue 2"] and ev["queue 2"]["auc"] is None
    print("ranking: pooled and empty scopes")


def test_split_real_dataset():
    ids = {q: [a["alert_id"] for a in Fiktivbanken(K.DATASET, q).queue()] for q in (1, 2)}
    lab = S.labels(K.DATASET)
    sets = RK.split([a for v in ids.values() for a in v])
    assert (len(sets["dev"]), len(sets["unseen"]), len(sets["all"])) == (11, 39, 50)
    assert not sets["dev"] & sets["unseen"]

    def count(group):
        return tuple(sum(1 for a in group if lab[a] == x) for x in ("crime", "review needed", "legitimate"))
    assert count(sets["dev"]) == (5, 2, 4) and count(sets["unseen"]) == (4, 1, 34) and count(sets["all"]) == (9, 3, 38)
    # the same split through the table builder: made-up scores, B0 as a stand-in source
    sc = {q: {a: float(i) for i, a in enumerate(v)} for q, v in ids.items()}
    rows = RK.rows_for({"made-up": sc}, lab)
    by = {(r["set"], r["scope"]): r for r in rows}
    assert by[("unseen", "pooled")]["alerts"] == 39 and by[("unseen", "pooled")]["crimes"] == 4
    assert by[("dev", "queue 1")]["alerts"] == 8 and by[("all", "queue 2")]["alerts"] == 15
    assert RK.table_md(rows).count("\n") == len(rows) + 1
    print("ranking: dev/unseen split 11 + 39 (crimes 5 + 4) on the real dataset")


def fake_run(root, name, risk_of):
    """A whole-queue run with made-up drafts: risk_of(alert_id, label) -> risk score."""
    lab = S.labels(K.DATASET)
    d = os.path.join(root, name)
    os.makedirs(d)
    for q in (1, 2):
        for a in Fiktivbanken(K.DATASET, q).queue():
            aid = a["alert_id"]
            risk = risk_of(aid, lab[aid])
            rec = {"alert_id": aid, "label": "", "queue": q, "date": a["raised_at"][:10], "model": "fake", "effort": "-",
                   "prompt_version": "fake", "evidence_version": "fake", "evidence": "", "sources": [],
                   "draft": {"recommendation": "escalate" if risk >= 70 else "explained", "risk_score": risk, "kyc_action": False,
                             "narrative": "n", "points_for_explanation": [], "points_against_explanation": [], "citations": []},
                   "citations_resolved": [], "meta": {"usage": {"input_tokens": 1, "output_tokens": 1}}}
            with open(os.path.join(d, aid + ".json"), "w", encoding="utf-8") as f:
                json.dump(rec, f)


def run_cli(module, argv):
    old = sys.argv
    sys.argv = ["x"] + argv
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            module.main()
    finally:
        sys.argv = old
    return buf.getvalue()


def test_whole_queue_reports():
    lab = S.labels(K.DATASET)
    legit = sorted(a for a, v in lab.items() if v == "legitimate" and a in {x["alert_id"] for q in (1, 2) for x in Fiktivbanken(K.DATASET, q).queue()})
    flip_alert, noisy = legit[0], set(legit[1:3])
    base = {"crime": 85, "review needed": 55, "legitimate": 40}

    def r1(a, l):
        return 85 if a in noisy else base[l]

    def r3(a, l):
        return 85 if a == flip_alert else (70 if l == "crime" else r1(a, l))
    old_runs = K.RUNS
    with tempfile.TemporaryDirectory() as tmp:
        K.RUNS = tmp
        try:
            fake_run(tmp, "x-r1", r1)
            fake_run(tmp, "x-r2", r1)
            fake_run(tmp, "x-r3", r3)
            text = run_cli(SR, ["x-r1", "--no-extract"])
            assert "## Ranking by risk score" in text and "## By set" in text and "### unseen (39 alerts)" in text
            assert "| unseen | analyzer | pooled | 39 | 4 |" in text and "| all | B0 rules only | queue 1 | 35 | 6 |" in text
            run_cli(SRS, ["x-r1", "x-r2", "x-r3"])
            out = os.path.join(tmp, "x-summary")
            sm = json.load(open(os.path.join(out, "summary.json"), encoding="utf-8"))
            assert os.path.exists(os.path.join(out, "summary.md")) and sm["failures"] == []
            assert [f["alert"] for f in sm["flips"]] == [flip_alert] and sm["flips"][0]["set"] in ("dev", "unseen")
            esc = sm["escalation"]["all"]
            assert esc["majority"]["crimes"] == 9 and esc["majority"]["crimes_escalated"] == 9
            assert esc["majority"]["others"] == 41 and esc["majority"]["others_escalated"] == 2  # the two noisy alerts; the flip is 1 of 3
            assert esc["per_repeat"]["x-r3"]["others_escalated"] == 3 and esc["per_repeat"]["x-r3"]["crimes_escalated"] == 9
            by = {(r["set"], r["source"], r["scope"]): r for r in sm["ranking"]}
            pooled = by[("all", "mean of 3 repeats", "pooled")]
            assert pooled["alerts"] == 50 and pooled["crimes"] == 9
            # crimes (mean 80 or 85) tie with the noisy alerts only in r1 and r2, so best and worst differ
            assert by[("all", "x-r1", "queue 1")]["best"]["average_precision"] >= by[("all", "x-r1", "queue 1")]["worst"]["average_precision"]
            rr = {(r["set"], r["scope"]): r for r in sm["ranking_repeat_range"]}
            assert rr[("unseen", "pooled")]["auc"][0] <= rr[("unseen", "pooled")]["auc"][1]
            assert sm["faithfulness"] is None
        finally:
            K.RUNS = old_runs
    print("scoring: whole-queue report sections, repeat summary, flips, majority escalation")


def main():
    test_no_ties_matches_scoring()
    test_ties()
    test_mid_position_of_trailing_group()
    test_pooled()
    test_split_real_dataset()
    test_whole_queue_reports()
    print("all scoring tests passed")


if __name__ == "__main__":
    main()
