"""Show the top results of one arm for given questions: python -I top.py "hybrid qwen3-4b + date" Q03 Q11 ..."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
arm, qids = sys.argv[1], set(sys.argv[2:])
for line in open(os.path.join(HERE, "results", "runs.jsonl"), encoding="utf-8"):
    r = json.loads(line)
    if r["arm"] == arm and r["qid"] in qids:
        print(r["qid"], "strict rank", r["strict_rank"])
        for i, x in enumerate(r["results"], 1):
            print(f"   {i:2d} {x[0]} | {x[1]} | {x[2]} {x[3]}..{x[4]}")
