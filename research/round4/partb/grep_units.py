"""Find units whose text matches a regex: python -I grep_units.py out.txt DOC_PREFIX REGEX [context_chars]"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
out, doc, pat = sys.argv[1], sys.argv[2], re.compile(sys.argv[3], re.I)
ctx = int(sys.argv[4]) if len(sys.argv) > 4 else 250
with open(out, "a", encoding="utf-8") as f:
    f.write(f"##### {doc} /{sys.argv[3]}/\n")
    for line in open(os.path.join(HERE, "data", "units.jsonl"), encoding="utf-8"):
        r = json.loads(line)
        if not r["doc"].startswith(doc):
            continue
        for m in pat.finditer(r["text"]):
            s = max(0, m.start() - ctx)
            f.write(f"[{r['id']}] {r['doc']} {r['ref']} {r['valid_from']}: ...{r['text'][s:m.end() + ctx].replace(chr(10), ' ')}...\n")
            break
