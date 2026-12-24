"""Day 11 & Day 13 unit tests for src/extract.py (deterministic, no API quota used)."""

from types import SimpleNamespace

import pytest

from src.extract import (
    REQUIRED_KEYS,
    enrich_numeric_fields,
    extract_notice,
    find_source_evidence,
    parse_cgpa,
    process_batch,
    write_csv,
)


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


# --- Day 15: property test & idempotent batch test ---


def test_eligibility_property_holds_across_wording_variants():
    """Property test: eligibility phrasing may vary, but core degrees must remain present."""
    variants = [
        '{"eligibility": "MCA/MTech", "fte_ctc": "₹8 LPA"}',
        '{"eligibility": "MCA/MTech (2026 and 2027 batches)", "fte_ctc": "₹8 LPA"}',
        '{"eligibility": "MCA / MTech students from 2026-27", "fte_ctc": "₹8 LPA"}',
    ]
    for reply in variants:
        result = extract_notice("SecPod MCA/MTech notice", client=_SequenceClient([reply]))
        assert result["eligibility"] is not None
        assert "MCA" in result["eligibility"]
        assert "MTech" in result["eligibility"]


def test_batch_run_twice_has_no_duplicates():
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as td:
        base = Path(td)
        files = []
        for i in range(3):
            p = base / f"notice_{i}.txt"
            p.write_text(f"Company {i} hiring notice. CTC ₹{5 + i} LPA.", encoding="utf-8")
            files.append(p)

        store = base / "batch_store.json"
        client = _SequenceClient(
            [
                '{"company_name": "Company 0", "fte_ctc": "₹5 LPA"}',
                '{"company_name": "Company 1", "fte_ctc": "₹6 LPA"}',
                '{"company_name": "Company 2", "fte_ctc": "₹7 LPA"}',
                '{"company_name": "SHOULD_NOT_BE_CALLED"}',
            ]
        )

        first = process_batch(files, store, client=client)
        second = process_batch(files, store, client=client)

        assert len(first) == 3
        assert len(second) == 3
        assert len(client.models.calls) == 3


# --- Day 17: FOUND.md regression test ---


def test_unconditional_notice_does_not_set_conditional_fte_true():
    """Guard against invented is_conditional_fte: true when no conditional wording exists."""
    notice = (
        "SecPod FTE opportunity.\n"
        "Role 1: Software Engineer – Python/C++ (Fresher)\n"
        "Role 2: QA Automation Engineer – Python (CTC: ₹6 LPA)\n"
        "Direct FTE CTC: ₹8 LPA\n"
    )
    fake_reply = (
        '{"company_name": "SecPod", '
        '"job_role": "Software Engineer / QA Automation Engineer", '
        '"fte_ctc": "₹8 LPA", '
        '"is_conditional_fte": true}'
    )
    result = extract_notice(notice, client=_SequenceClient([fake_reply]))
    assert result["is_conditional_fte"] is None
    assert "conditional_fte_offer" not in result["flags"]


# --- Day 20: test that the sneaky hardcoded patch-check PR fails ---


def test_corrupted_bullet_rupee_fixed_for_any_amount():
    """Real fix must restore `₹` for any amount/field, not just hardcoded '•8 LPA'."""
    notice = "Example Corp notice. Stipend: ₹25,000 per month. Direct FTE CTC: ₹12 LPA."
    fake_reply = (
        '{"company_name": "Example Corp", '
        '"internship_stipend": "•25,000 per month", '
        '"fte_ctc": "•12 LPA"}'
    )
    result = extract_notice(notice, client=_SequenceClient([fake_reply]))
    assert result["internship_stipend"] == "₹25,000 per month"
    assert result["fte_ctc"] == "₹12 LPA"


# --- Day 21: exact-input regression test ---


def test_exact_dirty_05_second_role_does_not_invent_conditional_fte():
    """Exact input from data/dirty/dirty_05_second_role.txt that triggered the Day 12 bug."""
    from pathlib import Path

    source_text = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "dirty"
        / "dirty_05_second_role.txt"
    ).read_text(encoding="utf-8")
    buggy_day12_reply = (
        '{"company_name": "SecPod", '
        '"job_role": "Software Engineer – Python/C++ (Fresher) / QA Automation Engineer – Python", '
        '"internship_stipend": "₹25,000 per month", '
        '"fte_ctc": "₹8 LPA (Software Engineer) / ₹6 LPA (QA Automation Engineer)", '
        '"is_conditional_fte": true}'
    )
    result = extract_notice(source_text, client=_SequenceClient([buggy_day12_reply]))
    assert result["is_conditional_fte"] is None
    assert "conditional_fte_offer" not in result["flags"]


# --- v1.1 tests: temperature=0.0, Hinglish caveat flag, CSV export ---


def test_model_config_uses_temperature_zero():
    captured: dict = {}

    class _CaptureModels:
        def generate_content(self, *, model: str, contents: str, config=None):
            captured["config"] = config
            from types import SimpleNamespace

            return SimpleNamespace(text='{"company_name": "SecPod", "fte_ctc": "₹8 LPA"}')

    from types import SimpleNamespace

    extract_notice("SecPod ₹8 LPA", client=SimpleNamespace(models=_CaptureModels()))
    assert captured["config"]["temperature"] == 0.0


def test_hinglish_stipend_caveat_sets_stipend_unconfirmed_flag():
    from pathlib import Path

    text = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "dirty"
        / "dirty_06_hinglish.txt"
    ).read_text(encoding="utf-8")
    reply = '{"company_name": "SecPod", "internship_stipend": "₹25,000 per month", "fte_ctc": "₹8 LPA"}'
    result = extract_notice(text, client=_SequenceClient([reply]))
    assert "stipend_unconfirmed" in result["flags"]


def test_write_csv_exports_all_required_keys():
    import csv
    import tempfile
    from pathlib import Path

    sample = extract_notice(
        "SecPod notice ₹8 LPA",
        client=_SequenceClient(['{"company_name": "SecPod", "fte_ctc": "₹8 LPA"}']),
    )
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as td:
        csv_path = Path(td) / "out.csv"
        write_csv([sample], csv_path)
        with csv_path.open("r", encoding="utf-8-sig") as fh:
            reader = csv.DictReader(fh)
            assert tuple(reader.fieldnames or ()) == REQUIRED_KEYS
            rows = list(reader)
            assert len(rows) == 1
            assert rows[0]["company_name"] == "SecPod"
            assert rows[0]["fte_ctc"] == "₹8 LPA"


def test_enrich_numeric_fields_handles_all_formats():
    assert enrich_numeric_fields(
        {"internship_stipend": "₹25,000 per month", "fte_ctc": "₹8 LPA", "eligibility": "min CGPA: 8.25"}
    ) == {
        "stipend_monthly_inr": 25000,
        "fte_ctc_min_lpa": 8.0,
        "fte_ctc_max_lpa": 8.0,
        "cgpa_min": 8.25,
    }
    assert enrich_numeric_fields(
        {"internship_stipend": "25,823/- per Month (CTC)", "fte_ctc": "INR 9,00,000 per annum"}
    ) == {
        "stipend_monthly_inr": 25823,
        "fte_ctc_min_lpa": 9.0,
        "fte_ctc_max_lpa": 9.0,
        "cgpa_min": None,
    }
    assert enrich_numeric_fields(
        {"fte_ctc": "5 to 7 LPA"}
    ) == {
        "stipend_monthly_inr": None,
        "fte_ctc_min_lpa": 5.0,
        "fte_ctc_max_lpa": 7.0,
        "cgpa_min": None,
    }


def test_find_source_evidence_returns_matching_line():
    source = "Greetings\nDirect FTE CTC:\n₹8 LPA\nLocation: Bengaluru\n"
    result = {"company_name": None, "fte_ctc": "₹8 LPA", "location": "Bengaluru"}
    ev = find_source_evidence(result, source)
    assert ev["fte_ctc"]["line"] == 3
    assert ev["fte_ctc"]["quote"] == "₹8 LPA"
    assert ev["location"]["line"] == 4
