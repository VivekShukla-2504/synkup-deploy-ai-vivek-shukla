"""Day 18 evaluator: counts exact matches per field across evals/cases.jsonl."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES_PATH = ROOT / "evals" / "cases.jsonl"
PREDICTIONS_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "outputs" / "d18_preds.json"

cases = [json.loads(line) for line in CASES_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
preds = json.loads(PREDICTIONS_PATH.read_text(encoding="utf-8"))
fields = list(cases[0]["expected"].keys())

print(f"n = {len(cases)}")
for field in fields:
    correct = sum(1 for c in cases if preds.get(c["id"], {}).get(field) == c["expected"][field])
    print(f"{field}: {correct}/{len(cases)}")
