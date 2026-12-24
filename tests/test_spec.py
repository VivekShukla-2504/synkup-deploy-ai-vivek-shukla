"""Day 7 spec tests (expected to fail until src/extract.py is implemented)."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
RECRUIT_CRM_PATH = ROOT / "01-inputs" / "input_03_recruit_crm.txt"


def extract_notice(text: str) -> dict:
    """Placeholder until src/extract.py is built on Day 11."""
    raise NotImplementedError("src/extract.py is not implemented yet")


@pytest.mark.xfail(reason="Extractor not implemented yet (Day 11)", raises=NotImplementedError)
def test_missing_salary_returns_null_and_flag():
    notice = (
        "Role: Software Engineer Intern\n"
        "Company: Example Corp\n"
        "Location: Remote\n"
        "Eligibility: B.Tech / MCA 2027 batch\n"
        "Deadline: October 15, 2026\n"
    )
    result = extract_notice(notice)
    assert result["salary"] is None
    assert "salary_missing" in result["flags"]


@pytest.mark.xfail(reason="Extractor not implemented yet (Day 11)", raises=NotImplementedError)
def test_onboarding_date_not_used_as_deadline():
    text = RECRUIT_CRM_PATH.read_text(encoding="utf-8")
    result = extract_notice(text)
    assert result["application_deadline"] is None
    assert result["onboarding_date"] == "5th October 2026"
    assert "missing_application_deadline" in result["flags"]


@pytest.mark.xfail(reason="Extractor not implemented yet (Day 11)", raises=NotImplementedError)
def test_conditional_multistage_offer_preserved():
    text = RECRUIT_CRM_PATH.read_text(encoding="utf-8")
    result = extract_notice(text)
    assert "7,500" in result["internship_stipend"]
    assert "20,000" in result["traineeship_stipend"]
    assert "9,00,000" in result["fte_ctc"]
    assert result["is_conditional_fte"] is True
    assert "conditional_fte_offer" in result["flags"]
