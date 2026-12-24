# HARDENING — Failure Paths, User Messages & Reality Check

Started on **Day 22**, implementing the 6 failure rows from [`docs/spec.md`](docs/spec.md) (`Day 9`). Every user message is **≤ 20 words**, with **no stack trace** and **no secrets**.

| Trigger / Flag | Response | Code Path | Test | User Message | Where Reality Differed from Spec |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `invalid_input_file` *(empty, wrong ext, missing, image renamed to `.txt`)* | `reject` | `validate_input_file()` / `extract_notice()` | `tests/test_hardening.py::test_garbage_image_renamed_to_txt_is_rejected` | `"Invalid input file. Please provide a non-empty UTF-8 .txt placement notice."` *(11 words)* | Day 9 spec didn't explicitly mention NUL bytes in binary files disguised as `.txt`; added `b"\x00"` + UTF-8 decode check. |
| `field_parse_error` | `partial with a flag` | `normalize_output()` | `tests/test_hardening.py::test_field_parse_error_returns_partial_with_flag` | `"Some fields could not be parsed cleanly. Please review flagged values manually."` *(12 words)* | Non-bool `is_conditional_fte` is now flagged directly instead of silently coerced to `null`. |
| `api_unavailable` *(timeout / down)* | `retry` *(timeouts only, max 2)* | `_call_model()` / `_classify_retryable()` | `test_timeout_retries_then_raises_api_unavailable`, `test_non_retryable_500_does_not_retry` | `"Model service timed out or is unavailable. Please try again later."` *(11 words)* | Tightened from Day 9 spec: **only timeouts and 429 retry**; non-timeout 500 errors fail fast without burning retries. |
| `rate_limited_429` | `retry` *(max 2, backoff)* | `_call_model()` / `_classify_retryable()` | `tests/test_hardening.py::test_429_retries_then_raises_rate_limited` | `"Rate limit reached (429). Please wait a moment and try again."` *(11 words)* | Matches spec; backoff uses `0.5 * 2**attempt` seconds with injected `sleep_fn` for fast tests. |
| `invalid_json_response` *(invalid or cut-off reply)* | `retry` *(once)* | `extract_notice()` | `tests/test_hardening.py::test_cutoff_model_reply_flags_invalid_json_response` | `"Model reply was invalid or cut off. Please review this notice manually."` *(12 words)* | After the 2nd failure, returns explicit `flags: ["shape_invalid", "invalid_json_response"]` rather than raw unparsed text. |
| `input_too_long` | `reject` | `extract_notice()` | `tests/test_hardening.py::test_input_too_long_is_rejected` | `"Notice is too long to process in one call. Shorten or split the file."` *(14 words)* | Uses `MAX_INPUT_CHARS = 40,000` (simple character guard) instead of calling a tokenizer before the API call. |

## Log Excerpt (`run.log`)

Verified with `Select-String -Pattern "notice-d23-demo" run.log` (zero API keys, zero raw notices, zero PII):

```text
ts=2026-12-24T08:11:26.573998+00:00 event=run_start input_id=notice-d23-demo
ts=2026-12-24T08:11:26.673348+00:00 event=retry_warning input_id=notice-d23-demo flag=rate_limited_429 attempt=1 wait_s=0.635 source=backoff_jitter
ts=2026-12-24T08:11:26.674401+00:00 event=run_end input_id=notice-d23-demo status=ok flags=missing_application_deadline
```

## Cost per Run (Day 24 Measured, `gemini-3.5-flash-lite`, `n = 10`)

- **Before compact prompt (`src/prompt.txt`):** `₹0.013815 / input` (`₹13.81 / 1,000`, `₹138.15 / 10,000`)
- **After compact prompt (`src/prompt_compact.txt`):** **`₹0.011543 / input`** (**`-16.4%`**, `₹11.54 / 1,000`, `₹115.43 / 10,000`)
- Pricing ref date: `2026-12-24` (`$0.10/1M` in, `$0.40/1M` out, `USD/INR = 84.0`; actual Free Tier charge = **₹0**).

## Secret & History Audit (Day 25)

- `git log --all --stat -- .env data/private/` → **empty** (never committed).
- `git log -p` pattern scan (`AIza|sk-|GEMINI_API_KEY=.{5,}`) → **only** `.env.example` placeholder (`your_gemini_api_key_here`), now blank (`GEMINI_API_KEY=`).
- **Status:** **PASS — repo holds no live API keys or private originals.**
