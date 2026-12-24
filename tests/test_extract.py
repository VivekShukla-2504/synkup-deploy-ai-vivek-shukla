"""Day 11 unit tests for src/extract.py (deterministic, no API quota used)."""

from types import SimpleNamespace

import pytest

from src.extract import REQUIRED_KEYS, extract_notice


class _FakeModels:
    def __init__(self, reply_text: str):
        self._reply_text = reply_text

    def generate_content(self, *, model: str, contents: str):
        return SimpleNamespace(text=self._reply_text)


class _FakeClient:
    def __init__(self, reply_text: str):
        self.models = _FakeModels(reply_text)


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
    result = extract_notice(notice, client=_FakeClient(fake_reply))

    assert set(REQUIRED_KEYS).issubset(result.keys())
    assert len(result) == len(REQUIRED_KEYS)
    assert result["company_name"] == "SecPod"
    assert result["application_link"] == "https://forms.example.com/placement-registration-01"
    assert result["eligibility"] is None
    assert result["application_deadline"] is None
    assert "missing_application_deadline" in result["flags"]


def test_missing_salary_adds_flag_and_keeps_null():
    fake_reply = '{"company_name": "Example Corp", "job_role": "Intern"}'
    notice = "Example Corp Intern notice. No pay mentioned."
    result = extract_notice(notice, client=_FakeClient(fake_reply))

    assert result["internship_stipend"] is None
    assert result["traineeship_stipend"] is None
    assert result["fte_ctc"] is None
    assert "salary_missing" in result["flags"]


def test_empty_input_is_rejected():
    with pytest.raises(ValueError, match="invalid_input_file"):
        extract_notice("   \n  ", client=_FakeClient("{}"))
