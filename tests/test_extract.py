"""Day 11 & Day 13 unit tests for src/extract.py (deterministic, no API quota used)."""

from types import SimpleNamespace

import pytest

from src.extract import REQUIRED_KEYS, extract_notice, parse_cgpa


class _SequenceModels:
    def __init__(self, replies: list[str]):
        self._replies = list(replies)
        self.calls: list[str] = []

    def generate_content(self, *, model: str, contents: str, config=None):
        self.calls.append(contents)
        reply = self._replies.pop(0) if self._replies else ""
        return SimpleNamespace(text=reply)


class _SequenceClient:
    def __init__(self, replies: list[str]):
        self.models = _SequenceModels(replies)


def test_output_contains_every_required_key():
    fake_reply = """```json
    {
      "company_name": "SecPod",
      "job_role": "Software Engineer – Python/C++ (Fresher)",
      "fte_ctc": "₹8 LPA"
    }
    ```"""
    notice = (
        "SecPod hiring notice.\n"
        "Register here: https://forms.example.com/placement-registration-01\n"
    )
    result = extract_notice(notice, client=_SequenceClient([fake_reply]))

    assert set(REQUIRED_KEYS) == set(result.keys())
    assert result["company_name"] == "SecPod"
    assert result["application_link"] == "https://forms.example.com/placement-registration-01"
    assert result["eligibility"] is None
    assert result["application_deadline"] is None
    assert "missing_application_deadline" in result["flags"]


def test_missing_salary_adds_flag_and_keeps_null():
    fake_reply = '{"company_name": "Example Corp", "job_role": "Intern"}'
    notice = "Example Corp Intern notice. No pay mentioned."
    result = extract_notice(notice, client=_SequenceClient([fake_reply]))

    assert result["internship_stipend"] is None
    assert result["traineeship_stipend"] is None
    assert result["fte_ctc"] is None
    assert "salary_missing" in result["flags"]


def test_empty_input_is_rejected():
    with pytest.raises(ValueError, match="invalid_input_file"):
        extract_notice("   \n  ", client=_SequenceClient(["{}"]))


# --- Day 13: 3 broken-output tests ---


def test_broken_json_retries_once_and_recovers():
    client = _SequenceClient(
        [
            '{"company_name": "SecPod", "job_role": "SE"',  # cut-off JSON
            '{"company_name": "SecPod", "job_role": "SE", "fte_ctc": "₹8 LPA"}',
        ]
    )
    result = extract_notice("SecPod SE ₹8 LPA", client=client)

    assert len(client.models.calls) == 2
    assert "failed JSON schema validation" in client.models.calls[1]
    assert result["company_name"] == "SecPod"
    assert "shape_invalid" not in result["flags"]


def test_broken_json_twice_flags_shape_invalid():
    client = _SequenceClient(["not json at all", "{still broken"])
    result = extract_notice("SecPod notice", client=client)

    assert len(client.models.calls) == 2
    assert "shape_invalid" in result["flags"]
    assert "salary_missing" in result["flags"]
    assert result["company_name"] is None


def test_wrong_field_type_twice_flags_shape_invalid():
    bad = '{"company_name": "SecPod", "is_conditional_fte": "maybe"}'
    client = _SequenceClient([bad, bad])
    result = extract_notice("SecPod notice", client=client)

    assert len(client.models.calls) == 2
    assert "shape_invalid" in result["flags"]
    assert result["is_conditional_fte"] is None


# --- Day 14: 4 CGPA rule checks ---


def test_cgpa_rule_checks():
    assert parse_cgpa("CGPA 7.5") == 7.5
    assert parse_cgpa("7.5 CGPA") == 7.5
    assert parse_cgpa("min CGPA: 8.25") == 8.25
    assert parse_cgpa("6 LPA") is None
