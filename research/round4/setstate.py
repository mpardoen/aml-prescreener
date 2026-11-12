# Orchestrator helper: python -I setstate.py <task> key=value ...  (updates research/round4/state.json)
import json, sys, os, datetime
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'state.json')
s = json.load(open(p, encoding='utf-8'))
t = s['tasks'].setdefault(sys.argv[1], {})
for kv in sys.argv[2:]:
    k, v = kv.split('=', 1)
    t[k] = int(v) if v.isdigit() else v
s['updated'] = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
json.dump(s, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print(sys.argv[1], t)
