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
