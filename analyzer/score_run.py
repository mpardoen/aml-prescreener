"""Score a run: narrative faithfulness (claims against facts.csv), citation accuracy (against the
gold citations in showcase.csv), the recommendation against the label, and the KYC action.

    .venv/Scripts/python analyzer/score_run.py RUN [--no-extract]

Claims are extracted once per alert and cached in the run folder (claims_<alert>.json).
Writes RUN/report.md and prints it.

When the run holds drafts for both the 11 showcases (dev set) and other alerts (unseen set), a
"By set" section repeats the aggregate lines per set. When the run covers a whole queue, a
"Ranking" section scores the risk scores per queue and pooled, for the unseen alerts (headline),
the dev alerts and all, next to the baselines B0 and B1, with ties shown as a worst-best range
(analyzer/ranking.py, docs/eval-protocol.md). Several repeats of a run: analyzer/score_runs.py.
"""
import argparse
import csv
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import config as K  # noqa: E402

sys.path.insert(0, K.DATAGEN)
import scoring as S  # noqa: E402

import claims as CL  # noqa: E402
import ranking as RK  # noqa: E402
from loader import Fiktivbanken  # noqa: E402


def read_csv(name):
    with open(os.path.join(K.DATASET, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# The recommendation that fits each label best. Only escalation is scored against the label (crime
# against the rest); the investigator decides (draft.py), and a KYC review on a legitimate alert is a
# cost, not an error (datagen/scoring.py review_needed).
EXPECTED ={"crime": "escalate", "legitimate": "explained", "review needed": "kyc_review"}


def recommendation(d):
    return d.get("recommendation") or {"close": "explained"}.get(d.get("assessment"), d.get("assessment"))


def checked_text(d):
    """The narrative plus the examples given in the points, which are fact claims too."""
    pts = d.get("points_for_explanation", []) + d.get("points_against_explanation", [])
    return d["narrative"] + ("\n\nExamples:\n" + "\n".join(f"- {p['point']}: {p['example']}" for p in pts) if pts else "")


def counterparty_labels(f):
    """Label counterparty.<id>.* facts with the counterparty's name, so the extractor can tell
    which id a sentence is about (it sees no other fact values)."""
    names = {k.split(".")[1]: v[0] for k, v in f.items() if k.startswith("counterparty.") and k.endswith(".name")}
    return {k: f"counterparty {names[k.split('.')[1]]}" for k in f if k.startswith("counterparty.") and k.split(".")[1] in names}


def citation_score(rec, gold):
    """Recall of the required citations; precision against required + acceptable; every cited
    version in force on the alert's date."""
    req = {(c["doc"], c["ref"]) for c in gold if c["tier"] == "required"}
    ok = {(c["doc"], c["ref"]) for c in gold}
    cited = {(c["doc"], c["ref"]) for c in rec.get("citations_resolved", []) if "doc" in c}
    unknown = sum(1 for c in rec.get("citations_resolved", []) if c.get("unknown_id"))
    in_force = all(c["valid_from"] <= rec["date"] <= (c["valid_to"] or "9999-12-31")
                   for c in rec.get("citations_resolved", []) if "doc" in c)
    offered = {(s["doc"], s["ref"]) for s in rec["sources"]}
    return {"required": len(req), "required_cited": len(req & cited), "required_offered": len(req & offered),
            "cited": len(cited), "cited_correct": len(cited & ok), "unknown_ids": unknown, "versions_in_force": in_force,
            "missing": sorted(" ".join(x) for x in req - cited), "wrong": sorted(" ".join(x) for x in cited - ok)}


def aggregate(rows, all_claims):
    """Escalation, KYC action, faithfulness and citation lines for the given rows and claims."""
    lines = []
    judged = [r for r in rows if "error" not in r and r["label"]]
    if judged:
        crime = [r for r in judged if r["label"] == "crime"]
        other = [r for r in judged if r["label"] != "crime"]
        by_label = {lab: {} for lab in EXPECTED}
        for r in judged:
            by_label[r["label"]][r["assessment"]] = by_label[r["label"]].get(r["assessment"], 0) + 1
        rn = S.review_needed({r["alert"]: r["kyc_action"] for r in judged}, {r["alert"]: r["label"] for r in judged})
        lines += ["", f"**Escalation:** crime escalated {sum(1 for r in crime if r['assessment'] == 'escalate')}/{len(crime)}, "
                  f"other alerts escalated {sum(1 for r in other if r['assessment'] == 'escalate')}/{len(other)}. "
                  "Recommendations by label: " + "; ".join(f"{lab} {by_label[lab]}" for lab in EXPECTED if by_label[lab]),
                  f"**KYC action:** on {rn['review_needed_with_kyc_action']}/{rn['review_needed']} review-needed alerts, "
                  f"and on {rn['kyc_action_on_other_alerts']} other alerts; profile update suggested on "
                  f"{sum(1 for r in judged if r.get('profile_update'))} alerts (not scored)"]
    if all_claims:
        n = len(all_claims)
        lines += ["", f"**Faithfulness, all claims ({n}):** " + ", ".join(
            f"{k} {sum(1 for x in all_claims if x['verdict'] == k) / n:.1%}" for k in ("supported", "contradicted", "uncheckable"))]
    cs = [r["citations"] for r in rows if r.get("citations")]
    if cs:
        req = sum(c["required"] for c in cs)
        lines += [f"**Citations, showcases ({len(cs)}):** required cited {sum(c['required_cited'] for c in cs)}/{req}, "
                  f"required offered by the search {sum(c['required_offered'] for c in cs)}/{req}, "
                  f"citations correct {sum(c['cited_correct'] for c in cs)}/{sum(c['cited'] for c in cs)}, "
                  f"unknown ids {sum(c['unknown_ids'] for c in cs)}, all versions in force: {all(c['versions_in_force'] for c in cs)}"]
        for r in rows:
            c = r.get("citations")
            if c and (c["missing"] or c["wrong"]):
                lines.append(f"- {r['showcase']}: missing {c['missing'] or '-'}; not in gold {c['wrong'] or '-'}")
    return lines


def ranking_section(rows, lab):
    """Ranking lines when the rows hold a draft for every alert of at least one whole queue."""
    scored = {r["alert"]: r["risk"] for r in rows if "error" not in r}
    ds = {q: Fiktivbanken(K.DATASET, q) for q in (1, 2)}
    qids = {q: [a["alert_id"] for a in ds[q].queue()] for q in ds}
    covered = [q for q in (1, 2) if all(a in scored for a in qids[q])]
    if not covered:
        return []
    sources = {"analyzer": {q: {a: scored[a] for a in qids[q]} for q in covered},
               "B0 rules only": {q: S.b0(ds[q]) for q in covered},
               "B1 declared fields": {q: S.b1(ds[q]) for q in covered}}
    return ["", "## Ranking by risk score", "",
            "Headline: the unseen set. Ranges are worst-best with score ties ordered against and for the crimes; "
            "pooled ranks within each queue first. The dev set was used for tuning.", "",
            RK.table_md(RK.rows_for(sources, lab))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--no-extract", action="store_true", help="use cached claims only")
    args = ap.parse_args()
    run_dir = args.run if os.path.isdir(args.run) else os.path.join(K.RUNS, args.run)
    facts = S.load_facts(K.DATASET)
    labels = S.labels(K.DATASET)
    show = {r["alert_id"]: r for r in read_csv("showcase.csv") if r["alert_id"]}
    client = None
    recs = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(run_dir, "AL-*.json")))]
    rows, all_claims, claim_versions = [], [], set()
    for rec in recs:
        aid = rec["alert_id"]
        if "draft" not in rec:
            rows.append({"alert": aid, "error": rec.get("error", "no draft")})
            continue
        cache = os.path.join(run_dir, f"claims_{aid}.json")
        if os.path.exists(cache):
            cl = json.load(open(cache, encoding="utf-8"))
            claim_versions.add(cl.get("prompt_version", "claims-v2"))
        elif args.no_extract:
            cl = None
        else:
            if client is None:
                client = K.client()
            kinds = {k: v[1] for k, v in facts[aid].items()}
            extracted, meta = CL.extract(client, checked_text(rec["draft"]), kinds, counterparty_labels(facts[aid]))
            cl = {"prompt_version": CL.PROMPT_VERSION, "model": CL.EXTRACTOR_MODEL, "claims": extracted, "meta": meta}
            claim_versions.add(CL.PROMPT_VERSION)
            with open(cache, "w", encoding="utf-8", newline="\n") as f:
                json.dump(cl, f, indent=1, ensure_ascii=False)
        row = {"alert": aid, "showcase": show[aid]["showcase_id"] if aid in show else "", "label": labels.get(aid, ""),
               "assessment": recommendation(rec["draft"]), "risk": rec["draft"]["risk_score"],
               "kyc_action": rec["draft"]["kyc_action"], "profile_update": rec["draft"].get("profile_update")}
        if cl is not None:
            claims = [{"alert_id": aid, "fact": c["fact"], "value": c["value"], "approx": c["approx"], "quote": c["quote"]}
                      for c in cl["claims"]]
            verdicts, shares = S.score_claims(facts, claims)
            row.update(claims=len(verdicts), **shares)
            all_claims += verdicts
        cr = rec.get("citations_resolved", [])
        row["cited_ids"] = len(cr)
        row["cited_resolved"] = sum(1 for c in cr if "doc" in c)
        row["cited_in_force"] = sum(1 for c in cr if "doc" in c and c["valid_from"] <= rec["date"] <= (c["valid_to"] or "9999-12-31"))
        if aid in show:
            row["citations"] = citation_score(rec, json.loads(show[aid]["expected_citations"]))
        rows.append(row)
    lines = [f"# Run {os.path.basename(run_dir)}", "",
             f"Model {recs[0].get('model')} (effort {recs[0].get('effort')}), prompt {recs[0].get('prompt_version')}; "
             f"claims extracted by {CL.EXTRACTOR_MODEL} ({', '.join(sorted(claim_versions)) or CL.PROMPT_VERSION}), "
             f"scored by {S.SCORER_VERSION}.", "",
             "| Alert | Showcase | Label | Recommendation | Risk | KYC action | Claims | Supported | Contradicted | Uncheckable | Required citations | Citations correct |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if "error" in r:
            lines.append(f"| {r['alert']} | | | error: {r['error']} | | | | | | | | |")
            continue
        c = r.get("citations")
        lines.append(f"| {r['alert']} | {r['showcase']} | {r['label']} | {r['assessment']} | {r['risk']} | {r['kyc_action']} | "
                     f"{r.get('claims', '')} | {r.get('supported', '')} | {r.get('contradicted', '')} | {r.get('uncheckable', '')} | "
                     + (f"{c['required_cited']}/{c['required']} (offered {c['required_offered']}) | {c['cited_correct']}/{c['cited']} |" if c else " | |"))
    lines += aggregate(rows, all_claims)
    contra = [x for x in all_claims if x["verdict"] == "contradicted"]
    if contra:
        lines += ["", "## Contradicted claims", ""]
        for x in contra:
            v = facts[x["alert_id"]][x["fact"]][0]
            lines.append(f"- {x['alert_id']} `{x['fact']}`: claimed {x['value']!r}, data {v!r} - \"{x['quote']}\"")
    ok_rows = [r for r in rows if "error" not in r]
    sets = RK.split([r["alert"] for r in ok_rows])
    if sets["dev"] and sets["unseen"]:
        lines += ["", "## By set"]
        for name in ("unseen", "dev"):
            sub = [r for r in ok_rows if r["alert"] in sets[name]]
            lines += ["", f"### {name} ({len(sub)} alerts)"] + aggregate(sub, [x for x in all_claims if x["alert_id"] in sets[name]])
            ci = sum(r["cited_ids"] for r in sub)
            lines.append(f"**Cited ids:** {sum(r['cited_resolved'] for r in sub)}/{ci} resolve to an offered source, "
                         f"{sum(r['cited_in_force'] for r in sub)}/{ci} were in force on the alert's date")
    lines += ranking_section(rows, labels)
    text = "\n".join(lines) + "\n"
    open(os.path.join(run_dir, "report.md"), "w", encoding="utf-8", newline="\n").write(text)
    print(text)


if __name__ == "__main__":
    main()
