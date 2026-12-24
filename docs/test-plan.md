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

## Eval Set & Exact-Match Scores (Day 18)

- **`n`:** `8` cases stored in [`evals/cases.jsonl`](../evals/cases.jsonl)
- **How they were picked:** All 5 real anonymized notices plus 3 targeted broken variants:
  - **3 normal:** `input_01_secpod.txt`, `input_04_aihifusion.txt`, `input_05_unlox.txt`
  - **4 edge:** `input_02_epam.txt` (missing eligibility & deadline), `input_03_recruit_crm.txt` (multi-stage conditional pay & onboarding date), `dirty_01_removed_salary.txt` (no salary), `dirty_02_empty_deadline.txt` (blank deadline)
  - **1 failure/regression:** `dirty_05_second_role.txt` (unconditional second role from `FOUND.md`)
- **Measured scores (`python evals/score.py`, raw predictions in `outputs/d18_preds.json`):**

| Field | Exact Match Score |
| :--- | :---: |
| `company_name` | **8/8** |
| `fte_ctc` | **7/8** |
| `internship_stipend` | **6/8** |
| `location` | **8/8** |
| `application_deadline` | **8/8** |
| `is_conditional_fte` | **8/8** |

- **Automated check:** `tests/test_evals.py::test_eval_cases_all_rows_match_expected_values` runs every row in `evals/cases.jsonl` in CI with no API quota.
- **What we did not test:** Binary PDF/OCR parsing (out of scope per Day 8), non-English/Devanagari notices, live API outages/`429` rate limits inside `evals/score.py`, `eligibility` exact wording (varies across runs — tested via property test instead), and unit normalization (e.g., `Rs 8,00,000 p.a.` vs `₹8 LPA`).

## Failure Path Tests (Days 22–25 — `tests/test_hardening.py`)

Every test asserts the specific `ExtractionError.flag` or output flag (never a generic `Exception`):

| Failure Flag | Test | Status |
| :--- | :--- | :--- |
| `invalid_input_file` | `test_garbage_image_renamed_to_txt_is_rejected` | `PASS` |
| `input_too_long` | `test_input_too_long_is_rejected` | `PASS` |
| `field_parse_error` | `test_field_parse_error_returns_partial_with_flag` | `PASS` |
| `api_unavailable` (timeout) | `test_timeout_retries_then_raises_api_unavailable`, `test_timeout_uses_backoff_plus_jitter_and_stops_after_3_tries`, `test_non_retryable_500_does_not_retry` | `PASS` |
| `rate_limited_429` | `test_429_retries_then_raises_rate_limited`, `test_429_respects_retry_after_and_stops_after_3_tries` | `PASS` |
| `invalid_json_response` | `test_cutoff_model_reply_flags_invalid_json_response` | `PASS` |
| User messages ≤ 20 words | `test_user_messages_are_20_words_or_fewer` | `PASS` |
| Safe `run.log` (no PII/keys) | `test_run_log_contains_full_story_without_pii_or_keys` | `PASS` |
