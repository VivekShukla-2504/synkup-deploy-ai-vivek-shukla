"""Day 18 pytest runner covering every row in evals/cases.jsonl (no API quota used)."""

import json
from pathlib import Path
from types import SimpleNamespace

from src.extract import extract_notice

ROOT = Path(__file__).resolve().parent.parent
CASES_PATH = ROOT / "evals" / "cases.jsonl"


class _StubModels:
    def __init__(self, reply: str):
        self._reply = reply

    def generate_content(self, *, model: str, contents: str, config=None):
        return SimpleNamespace(text=self._reply)


def test_eval_cases_all_rows_match_expected_values():
    cases = [
        json.loads(line)
        for line in CASES_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(cases) == 8

    for case in cases:
        source_text = (ROOT / case["source_file"]).read_text(encoding="utf-8")
        stub_client = SimpleNamespace(models=_StubModels(json.dumps(case["expected"])))
        result = extract_notice(source_text, client=stub_client)
        for field, expected_value in case["expected"].items():
            assert result[field] == expected_value, f"{case['id']}.{field}: {result[field]!r} != {expected_value!r}"
