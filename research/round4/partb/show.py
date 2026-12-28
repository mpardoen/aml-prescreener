"""Print units matching a document and reference, with their validity: python -I show.py "SFS 2017:630" "4 kap. 9 §" [chars]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
doc, ref = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 300
for line in open(os.path.join(HERE, "data", "units.jsonl"), encoding="utf-8"):
    r = json.loads(line)
    if r["doc"] == doc and r["ref"] == ref:
        print(f"[{r['id']}] {r['lang']} {r['version']} {r['valid_from']}..{r['valid_to']}")
        print("   " + r["text"][:n].replace("\n", " | "))
