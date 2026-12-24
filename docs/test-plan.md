# Test Plan — Campus Placement Notice Extractor

Started on **Day 7** from [`docs/spec.md`](spec.md). All three tests start as `xfail` until `src/extract.py` is built (Day 11).

| # | Spec Requirement | Input | Expected Output | Falsifying Output | Test | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Missing salary stays empty and is flagged (`Extract` track rule) | Notice with no salary, stipend, or CTC | `salary` is `null`; `"salary_missing"` in `flags` | Any invented number/range or missing `"salary_missing"` flag | `tests/test_spec.py::test_missing_salary_returns_null_and_flag` | `xfail` (Day 7) |
| 2 | Onboarding date is not treated as `application_deadline` | `01-inputs/input_03_recruit_crm.txt` | `application_deadline` is `null`; `onboarding_date == "5th October 2026"`; `"missing_application_deadline"` in `flags` | `application_deadline == "5th October 2026"` | `tests/test_spec.py::test_onboarding_date_not_used_as_deadline` | `xfail` (Day 7) |
| 3 | Conditional multi-stage offer keeps stipends and conditional flag | `01-inputs/input_03_recruit_crm.txt` | `internship_stipend` has `"7,500"`, `traineeship_stipend` has `"20,000"`, `fte_ctc` has `"9,00,000"`, `is_conditional_fte is True`, `"conditional_fte_offer"` in `flags` | Only `"INR 9,00,000 per annum"` or `is_conditional_fte is False` | `tests/test_spec.py::test_conditional_multistage_offer_preserved` | `xfail` (Day 7) |

## What Counts as a Pass
- Every `xfail` test flips to **passing** once `src/extract.py` implements the contract without weakening assertions.
- No existing smoke test (`tests/test_smoke.py`) regresses.
