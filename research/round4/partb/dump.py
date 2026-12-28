"""Write the full text of selected units to a file for reading.
python -I dump.py out.txt "SFS 2017:630|4 kap. 2 §" "AMLR 2024/1624|Art. 69|en" ..."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(HERE, "data", "units.jsonl"), encoding="utf-8")]
with open(sys.argv[1], "w", encoding="utf-8") as f:
    for spec in sys.argv[2:]:
        parts = spec.split("|")
        for r in rows:
            if r["doc"] == parts[0] and r["ref"] == parts[1] and (len(parts) < 3 or r["lang"] == parts[2]):
                f.write(f"===== [{r['id']}] {r['doc']} {r['ref']} {r['lang']} {r['version']} {r['valid_from']}..{r['valid_to']}\n{r['text'][:3500]}\n\n")
