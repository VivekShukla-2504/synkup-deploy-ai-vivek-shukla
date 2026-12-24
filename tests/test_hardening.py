"""Day 22 hardening tests covering all 6 failure paths and short user messages."""

import tempfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.extract import (
    MAX_INPUT_CHARS,
    USER_MESSAGES,
    ExtractionError,
    extract_notice,
    normalize_output,
    validate_input_file,
)


class _RaisingModels:
    def __init__(self, exc: Exception):
        self._exc = exc
        self.attempts = 0

    def generate_content(self, *, model: str, contents: str, config=None):
        self.attempts += 1
        raise self._exc


def test_user_messages_are_20_words_or_fewer():
    for flag, msg in USER_MESSAGES.items():
        assert len(msg.split()) <= 20, f"{flag} message too long: {msg}"
        assert "Traceback" not in msg


def test_garbage_image_renamed_to_txt_is_rejected():
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as td:
        fake_png = Path(td) / "notice.txt"
        fake_png.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\xff\xfe")
        with pytest.raises(ExtractionError) as exc_info:
            validate_input_file(fake_png)
        assert exc_info.value.flag == "invalid_input_file"


def test_input_too_long_is_rejected():
    long_text = "A" * (MAX_INPUT_CHARS + 1)
    with pytest.raises(ExtractionError) as exc_info:
        extract_notice(long_text, client=SimpleNamespace(models=_RaisingModels(RuntimeError("unused"))))
    assert exc_info.value.flag == "input_too_long"


def test_field_parse_error_returns_partial_with_flag():
    out = normalize_output(
        {"company_name": "SecPod", "is_conditional_fte": "not-a-bool"},
        "SecPod notice",
    )
    assert out["company_name"] == "SecPod"
    assert out["is_conditional_fte"] is None
    assert "field_parse_error" in out["flags"]


def test_timeout_retries_then_raises_api_unavailable():
    models = _RaisingModels(TimeoutError("request timed out"))
    with pytest.raises(ExtractionError) as exc_info:
        extract_notice("SecPod notice", client=SimpleNamespace(models=models), sleep_fn=lambda _: None)
    assert exc_info.value.flag == "api_unavailable"
    assert models.attempts == 3  # 1 initial + 2 retries


def test_429_retries_then_raises_rate_limited():
    models = _RaisingModels(RuntimeError("429 RESOURCE_EXHAUSTED: too many requests"))
    with pytest.raises(ExtractionError) as exc_info:
        extract_notice("SecPod notice", client=SimpleNamespace(models=models), sleep_fn=lambda _: None)
    assert exc_info.value.flag == "rate_limited_429"
    assert models.attempts == 3  # 1 initial + 2 retries


def test_non_retryable_500_does_not_retry():
    models = _RaisingModels(RuntimeError("500 INTERNAL: server error"))
    with pytest.raises(ExtractionError) as exc_info:
        extract_notice("SecPod notice", client=SimpleNamespace(models=models), sleep_fn=lambda _: None)
    assert exc_info.value.flag == "api_unavailable"
    assert models.attempts == 1  # Only timeouts and 429 retry


def test_cutoff_model_reply_flags_invalid_json_response():
    class _CutoffModels:
        def generate_content(self, *, model: str, contents: str, config=None):
            return SimpleNamespace(text='{"company_name": "SecPod", "job_role": "Soft')

    out = extract_notice("SecPod notice", client=SimpleNamespace(models=_CutoffModels()))
    assert "shape_invalid" in out["flags"]
    assert "invalid_json_response" in out["flags"]


# --- Day 23: retry-after, backoff+jitter, and safe structured run.log ---


class _RateLimitError(RuntimeError):
    def __init__(self, msg: str, retry_after: float):
        super().__init__(msg)
        self.retry_after = retry_after


def test_429_respects_retry_after_and_stops_after_3_tries():
    waits: list[float] = []
    models = _RaisingModels(_RateLimitError("429 too many requests", retry_after=1.5))
    with pytest.raises(ExtractionError) as exc_info:
        extract_notice(
            "SecPod notice",
            client=SimpleNamespace(models=models),
            sleep_fn=waits.append,
        )
    assert exc_info.value.flag == "rate_limited_429"
    assert models.attempts == 3
    assert waits == [1.5, 1.5]


def test_timeout_uses_backoff_plus_jitter_and_stops_after_3_tries():
    waits: list[float] = []
    models = _RaisingModels(TimeoutError("timed out"))
    with pytest.raises(ExtractionError) as exc_info:
        extract_notice(
            "SecPod notice",
            client=SimpleNamespace(models=models),
            sleep_fn=waits.append,
            jitter_fn=lambda: 0.1,
        )
    assert exc_info.value.flag == "api_unavailable"
    assert models.attempts == 3
    assert waits == [0.6, 1.1]  # 0.5*2^0+0.1, 0.5*2^1+0.1


def test_run_log_contains_full_story_without_pii_or_keys():
    class _FlakyModels:
        def __init__(self):
            self.calls = 0

        def generate_content(self, *, model: str, contents: str, config=None):
            self.calls += 1
            if self.calls == 1:
                raise _RateLimitError("429 too many requests", retry_after=0.2)
            return SimpleNamespace(text='{"company_name": "SecPod", "fte_ctc": "₹8 LPA"}')

    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as td:
        log_file = Path(td) / "run.log"
        extract_notice(
            "Contact secret.student@university.edu phone +91-9876543210 SecPod ₹8 LPA",
            client=SimpleNamespace(models=_FlakyModels()),
            sleep_fn=lambda _: None,
            input_id="notice-d23-01",
            log_path=log_file,
        )
        lines = [line for line in log_file.read_text(encoding="utf-8").splitlines() if "notice-d23-01" in line]
        assert any("event=run_start" in line for line in lines)
        assert any("event=retry_warning" in line and "flag=rate_limited_429" in line for line in lines)
        assert any("event=run_end" in line and "status=ok" in line for line in lines)
        joined = "\n".join(lines)
        assert "secret.student@university.edu" not in joined
        assert "9876543210" not in joined
        assert "GEMINI_API_KEY" not in joined
