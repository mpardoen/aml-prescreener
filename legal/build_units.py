"""Turn the source texts into retrieval units with validity dates (the "base data" of design B).

One row per unit and version: an article, a section (paragraf), a guideline paragraph, or a page.
A new version row is written only when a unit's text changes. Output: data/units.jsonl.

Dates and simplifications (prototype; see README.md in this directory):
- Lag (2017:630): one consolidation per amending act from lagen.nu, ordered by in-force date
  (`ikraft`). lagen.nu keys consolidations by SFS number, so an act published earlier but in
  force later can leak into an earlier consolidation; SFS 2019:774, 2021:517 and the 2026 acts
  have no archived consolidation. The current text is used from 2026-07-01 (SFS 2026:1075).
- Working assumption of rounds 2-3: the Swedish act and FFFS 2017:11 stop applying on
  2027-07-09; the AMLR applies from 2027-07-10 (all articles; Art. 90 exceptions ignored).
- FFFS 2017:11: original text and the consolidation through FFFS 2024:4 only. A section whose
  text differs is given the original until 2019-12-31 and the consolidation from 2024-03-26;
  the years between are a gap, so no test question asks about FFFS in 2020-2024.
- AMLA draft guideline: from its consultation date 2026-06-03, open-ended.
- FI decisions and the government bill: one row per PDF page, from the document's date.
Run: python -I build_units.py   (from anywhere)
"""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.environ.get("LEGAL_RAW", os.path.join(HERE, "data", "raw", "lagennu"))
# Corpus: extracted texts (round 3) plus raw/amlr-2024-1624.xhtml; see research/SOURCES.md.
CORPUS = os.environ.get("LEGAL_CORPUS", os.path.join(ROOT, "research", "round3", "corpus"))
OUT = os.path.join(HERE, "data", "units.jsonl")

SWEDISH_END = "2027-07-09"
AMLR_START = "2027-07-10"


def flat(t):
    """Text of a lagen.nu node's `text` list (strings and link objects)."""
    if t is None:
        return ""
    if isinstance(t, str):
        return t
    if isinstance(t, dict):
        return flat(t.get("text"))
    return "".join(flat(x) for x in t)


def node_text(n):
    """Text of a node and all its children, one line per block."""
    lines = []

    def walk(x):
        if isinstance(x, list):
            for y in x:
                walk(y)
            return
        if not isinstance(x, dict):
            return
        own = flat(x.get("text"))
        prefix = x.get("beteckning") or ""
        if x.get("type") == "punkt" and x.get("ordinal"):
            prefix = x["ordinal"] + "."
        if x.get("type") == "point" and x.get("num"):
            prefix = f"({x['num']})"
        if x.get("type") == "stycke" and x.get("num"):
            prefix = x["num"] + "."
        if own:
            lines.append((prefix + " " + own).strip())
        walk(x.get("children") or [])

    walk(n.get("children") or [])
    return "\n".join(lines)


def sfs_sections(structure):
    """{(chapter, section): (heading context, text)} from a lagen.nu statute structure."""
    out = {}
    chapter_title = {}
    sub = {}

    def walk(nodes, current_chapter, current_sub):
        for n in nodes:
            if not isinstance(n, dict):
                continue
            t = n.get("type")
            if t == "rubrik":
                txt = flat(n.get("text"))
                m = re.match(r"(\d+ ?[a-z]?) kap\.", txt)
                if n.get("level") == 1 and m:
                    current_chapter = m.group(1).replace(" ", "")
                    chapter_title[current_chapter] = txt.strip()
                    current_sub = ""
                else:
                    current_sub = txt.strip()
            elif t == "kapitel":
                walk(n.get("children") or [], current_chapter, current_sub)
                continue
            elif t == "paragraf" and n.get("id"):
                m = re.match(r"K(\d+[a-z]?)P(\d+[a-z]?)$", n["id"])
                if m:
                    ch, par = m.group(1), m.group(2)
                    ctx = " / ".join(x for x in (chapter_title.get(ch, ""), current_sub) if x)
                    out[(ch, par)] = (ctx, node_text(n))
            if t not in ("paragraf",):
                walk(n.get("children") or [], current_chapter, current_sub)
        return current_chapter, current_sub

    walk(structure, None, "")
    return out


def sfs_ref(ch, par):
    ch_s = re.sub(r"(\d+)([a-z])", r"\1 \2", ch)
    par_s = re.sub(r"(\d+)([a-z])", r"\1 \2", par)
    return f"{ch_s} kap. {par_s} §"


def versioned_rows(doc, title, lang, kind, snapshots, end):
    """snapshots: list of (valid_from, version_label, {key: (ctx, text)}) in date order."""
    rows = []
    open_rows = {}
    for i, (start, label, secs) in enumerate(snapshots):
        for key in list(open_rows):
            if key not in secs:  # section repealed in this snapshot
                r = open_rows.pop(key)
                r["valid_to"] = prev_day(start)
        for key, (ctx, text) in secs.items():
            r = open_rows.get(key)
            if r and norm(r["text_only"]) == norm(text):
                continue
            if r:
                r["valid_to"] = prev_day(start)
            ref = sfs_ref(*key)
            r = {"doc": doc, "title": title, "ref": ref, "lang": lang, "kind": kind,
                 "version": label, "valid_from": start, "valid_to": None, "page": None,
                 "context": ctx, "text_only": text}
            rows.append(r)
            open_rows[key] = r
    for r in open_rows.values():
        r["valid_to"] = end
    return rows


def norm(t):
    """Text compared without line breaks and spacing, which differ between renderings."""
    return re.sub(r"\s+", " ", t).strip()


def prev_day(d):
    import datetime
    return (datetime.date.fromisoformat(d) - datetime.timedelta(days=1)).isoformat()


def build_sfs():
    vers = json.load(open(os.path.join(RAW, "2017-630-versions.json"), encoding="utf-8"))["versions"]
    snaps = []
    for v in vers:
        if not v["ikraft"]:
            continue  # SFS 2025:637 has no in-force date on lagen.nu; covered by the current text
        f = os.path.join(RAW, "2017-630_" + v["version"].replace(":", "-") + ".json")
        d = json.load(open(f, encoding="utf-8"))
        snaps.append((v["ikraft"], "SFS " + v["version"], sfs_sections(d["artifact"]["structure"])))
    cur = json.load(open(os.path.join(RAW, "2017-630_current.json"), encoding="utf-8"))
    snaps.append(("2026-07-01", "SFS 2026:1075 (current)", sfs_sections(cur["artifact"]["structure"])))
    snaps.sort(key=lambda s: (s[0], s[1]))
    # Same in-force date: keep the last consolidation of that date only.
    by_date = {}
    for s in snaps:
        by_date[s[0]] = s
    snaps = [by_date[d] for d in sorted(by_date)]
    return versioned_rows("SFS 2017:630", "Lag (2017:630) om åtgärder mot penningtvätt och finansiering av terrorism",
                          "sv", "statute", snaps, SWEDISH_END)


def build_fffs():
    d = json.load(open(os.path.join(RAW, "fffs-2017-11.json"), encoding="utf-8"))
    orig = sfs_sections(d["artifact"]["structure"])
    cons = sfs_sections(d["artifact"]["consolidations"][0]["structure"])
    title = "Finansinspektionens föreskrifter (FFFS 2017:11) om åtgärder mot penningtvätt och finansiering av terrorism"
    rows = []
    for key in sorted(set(orig) | set(cons), key=lambda k: (int(re.match(r"\d+", k[0]).group()), k[0], int(re.match(r"\d+", k[1]).group()), k[1])):
        base = {"doc": "FFFS 2017:11", "title": title, "ref": sfs_ref(*key), "lang": "sv",
                "kind": "regulation", "page": None}
        o, c = orig.get(key), cons.get(key)
        if o and c and norm(o[1]) == norm(c[1]):
            rows.append(dict(base, version="FFFS 2017:11", valid_from="2017-08-01", valid_to=SWEDISH_END,
                             context=c[0], text_only=c[1]))
            continue
        if o:
            rows.append(dict(base, version="FFFS 2017:11 (original)", valid_from="2017-08-01",
                             valid_to="2019-12-31", context=o[0], text_only=o[1]))
        if c:
            rows.append(dict(base, version="FFFS 2017:11 t.o.m. FFFS 2024:4", valid_from="2024-03-26",
                             valid_to=SWEDISH_END, context=c[0], text_only=c[1]))
    return rows


def build_amlr_sv():
    d = json.load(open(os.path.join(RAW, "amlr-sv.json"), encoding="utf-8"))
    rows = []

    def walk(nodes, heading):
        for n in nodes:
            if not isinstance(n, dict):
                continue
            if n.get("type") == "heading":
                walk(n.get("children") or [], flat(n.get("text")).strip() or heading)
            elif n.get("type") == "article":
                rows.append({"doc": "AMLR 2024/1624", "title": "Förordning (EU) 2024/1624 (AMLR), svensk text",
                             "ref": f"Art. {n['num']}", "lang": "sv", "kind": "eu_regulation",
                             "version": "32024R1624", "valid_from": AMLR_START, "valid_to": None, "page": None,
                             "context": (n.get("label", "") + " " + flat(n.get("text"))).strip() + (" / " + heading if heading else ""),
                             "text_only": node_text(n)})

    walk(d["artifact"]["structure"], "")
    return rows


def strip_tags(s):
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S)
    s = re.sub(r"</(p|div|tr|li|h\d)>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t ]+", " ", s)
    return "\n".join(x.strip() for x in s.split("\n") if x.strip())


def build_amlr_en():
    x = open(os.path.join(CORPUS, "raw", "amlr-2024-1624.xhtml"), encoding="utf-8").read()
    starts = [(m.start(), m.group(1)) for m in re.finditer(r'<div class="eli-subdivision" id="art_(\d+[a-z]?)"', x)]
    end_all = x.find('id="anx_')
    rows = []
    for i, (pos, num) in enumerate(starts):
        nxt = starts[i + 1][0] if i + 1 < len(starts) else (end_all if end_all > 0 else len(x))
        text = strip_tags(x[pos:nxt])
        lines = text.split("\n")
        # "Article N" then the article title
        title = lines[1] if len(lines) > 1 and not lines[1][:1].isdigit() else ""
        body = "\n".join(lines[2:] if title else lines[1:])
        rows.append({"doc": "AMLR 2024/1624", "title": "Regulation (EU) 2024/1624 (AMLR), English text",
                     "ref": f"Art. {num}", "lang": "en", "kind": "eu_regulation", "version": "32024R1624",
                     "valid_from": AMLR_START, "valid_to": None, "page": None,
                     "context": f"Article {num} {title}".strip(), "text_only": body})
    return rows


def build_amla():
    t = open(os.path.join(CORPUS, "amla-gl-26-5-draft.txt"), encoding="utf-8").read()
    pages = t.split("\f")
    paras, cur = [], None
    expected = 1
    for pno, ptxt in enumerate(pages, 1):
        for line in ptxt.split("\n"):
            m = re.match(r"\s{0,14}(\d{1,3})\.\s+\S", line)
            if m and int(m.group(1)) == expected:
                cur = {"n": expected, "page": pno, "lines": [line.strip()]}
                paras.append(cur)
                expected += 1
            elif cur is not None and line.strip():
                cur["lines"].append(line.strip())
    rows = []
    for p in paras:
        rows.append({"doc": "AMLA draft GL Art. 26(5)", "title": "AMLA consultation paper: draft guidelines on ongoing monitoring under Article 26(5) AMLR",
                     "ref": f"para {p['n']}", "lang": "en", "kind": "draft_guideline", "version": "CP 2026-06-03",
                     "valid_from": "2026-06-03", "valid_to": None, "page": p["page"], "context": "",
                     "text_only": " ".join(p["lines"])[:6000]})
    return rows


def build_pages(fname, doc, title, lang, kind, date, version):
    t = open(os.path.join(CORPUS, fname), encoding="utf-8").read()
    parts = re.split(r"=== PDF page (\d+) ===", t)
    rows = []
    for i in range(1, len(parts), 2):
        txt = re.sub(r"[ \t]+", " ", parts[i + 1]).strip()
        if len(txt) < 80:
            continue
        rows.append({"doc": doc, "title": title, "ref": f"p. {parts[i]}", "lang": lang, "kind": kind,
                     "version": version, "valid_from": date, "valid_to": None, "page": int(parts[i]),
                     "context": "", "text_only": txt})
    return rows


def main():
    rows = []
    rows += build_sfs()
    rows += build_fffs()
    rows += build_amlr_en()
    rows += build_amlr_sv()
    rows += build_amla()
    rows += build_pages("fi-trustly-2022.txt", "FI Trustly 2022", "FI beslut Trustly Group AB, 2022-02-22 (dnr 20-20967)", "sv", "decision", "2022-02-22", "dnr 20-20967")
    rows += build_pages("fi-lansforsakringar-2022.txt", "FI Länsförsäkringar Bank 2022", "FI beslut Länsförsäkringar Bank AB, 2022-12-13 (dnr 21-15795)", "sv", "decision", "2022-12-13", "dnr 21-15795")
    rows += build_pages("fi-seb-order-2020.txt", "FI SEB order 2020", "FI beslut SEB, föreläggande 2020-06-25 (FI ref. 18-19413)", "sv", "decision", "2020-06-25", "18-19413")
    rows += build_pages("prop-2016-17-173-del1.txt", "Prop. 2016/17:173", "Prop. 2016/17:173 Ny penningtvättslag, del 1", "sv", "bill", "2017-03-30", "del 1")
    rows += build_pages("prop-2016-17-173-del2.txt", "Prop. 2016/17:173 del 2", "Prop. 2016/17:173 Ny penningtvättslag, del 2", "sv", "bill", "2017-03-30", "del 2")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        for i, r in enumerate(rows):
            r["id"] = i
            r["text"] = ((r["context"] + "\n") if r["context"] else "") + r["ref"] + "\n" + r.pop("text_only")
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    from collections import Counter
    print(len(rows), "units")
    for k, v in Counter(r["doc"] + " " + r["lang"] for r in rows).items():
        print(f"  {v:5d} {k}")
    print("chars", sum(len(r["text"]) for r in rows))


if __name__ == "__main__":
    main()
