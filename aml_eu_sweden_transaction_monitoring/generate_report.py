#!/usr/bin/env python3
import json
import os

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
OUT_PATH = os.path.join(os.path.dirname(__file__), "_condensed.md")

FIELD_ORDER = [
    "summary",
    "key_facts",
    "regulatory_status_and_dates",
    "red_flags_indicators",
    "quantitative_benchmarks",
    "data_requirements_synthetic_mapping",
    "implications_for_prototype",
    "prototype_risk_flags",
    "sources",
    "source_authority_tier",
    "cross_references",
    "last_verified_date",
]

def is_uncertain(val):
    if val is None:
        return True
    if isinstance(val, str):
        return "[uncertain]" in val or val.strip() == ""
    return False

def fmt(val):
    if isinstance(val, list):
        return "\n".join(f"  - {v}" for v in val)
    return str(val)

def main():
    files = sorted(f for f in os.listdir(RESULTS_DIR) if f.endswith(".json"))
    with open(OUT_PATH, "w") as out:
        for fname in files:
            path = os.path.join(RESULTS_DIR, fname)
            with open(path) as fh:
                data = json.load(fh)
            uncertain_fields = set(data.get("uncertain", []) or [])
            item_name = fname[:-5]
            out.write(f"\n\n{'='*100}\n## ITEM: {item_name}\n{'='*100}\n")
            for field in FIELD_ORDER:
                if field in uncertain_fields:
                    out.write(f"\n### {field}\n[SKIPPED - marked uncertain]\n")
                    continue
                val = data.get(field)
                if is_uncertain(val):
                    out.write(f"\n### {field}\n[SKIPPED - empty or contains uncertain marker]\n")
                    continue
                out.write(f"\n### {field}\n{fmt(val)}\n")
    print(f"Wrote condensed data for {len(files)} items to {OUT_PATH}")

if __name__ == "__main__":
    main()
