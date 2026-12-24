import os
from pathlib import Path
from typing import Any, Callable, Optional

from pydantic import BaseModel, ValidationError


class NoticeExtraction(BaseModel):
    source_file: str
    company_name: Optional[str] = None
    roles: list[str] = []
    location: Optional[str] = None
    ctc_raw: Optional[str] = None
    ctc_min_lpa: Optional[float] = None
    ctc_max_lpa: Optional[float] = None
    stipend_raw: Optional[str] = None
    stipend_monthly_inr: Optional[int] = None
    deadline_date: Optional[str] = None
    apply_link: Optional[str] = None
    company_website: Optional[str] = None
    flags: list[str] = []


def read_notice(path: str | Path) -> str:
    p = Path(path)
    return p.read_text(encoding="utf-8") if p.exists() else ""


def validate_or_retry(raw_json: str, source_file: str, retry_fn: Optional[Callable[[str], str]] = None) -> dict[str, Any]:
    """Validate JSON shape with Pydantic; retry once with the error, else flag shape_invalid."""
    try:
        return NoticeExtraction.model_validate_json(raw_json).model_dump()
    except ValidationError as first_err:
        if retry_fn is not None:
            fixed_raw = retry_fn(str(first_err))
            try:
                return NoticeExtraction.model_validate_json(fixed_raw).model_dump()
            except ValidationError:
                pass
        return NoticeExtraction(source_file=source_file, flags=["shape_invalid"]).model_dump()


def extract_notice(text: str, source_file: str = "input.txt", model_name: str = "gemini-3.5-flash-lite") -> dict[str, Any]:
    """Call Gemini with structured JSON schema + prompt.txt, validate shape, retry once on failure."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return NoticeExtraction(source_file=source_file, flags=["api_key_missing"]).model_dump()

    from google import genai
    from google.genai import types

    prompt_template = Path("src/prompt.txt").read_text(encoding="utf-8")
    client = genai.Client(api_key=api_key)

    def _call(extra_error: str = "") -> str:
        contents = f"{prompt_template}\n\nSource file: {source_file}\nNotice:\n{text}"
        if extra_error:
            contents += f"\n\nPrevious JSON failed validation:\n{extra_error}\nFix and return valid JSON only."
        resp = client.models.generate_content(
            model=model_name,
            contents=contents,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=NoticeExtraction,
                temperature=0.0,
            ),
        )
        return resp.text or ""

    return validate_or_retry(_call(), source_file=source_file, retry_fn=lambda err: _call(err))

import re

def extract_cgpa(text: str) -> float | None:
    patterns = [
        r"(?i)(?:min(?:imum)?\s*)?cgpa\s*[:\-]?\s*(\d+(?:\.\d{1,2})?)",
        r"(?i)(\d+(?:\.\d{1,2})?)\s*cgpa",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return float(match.group(1))
    return None

import hashlib

def input_hash(source_file: str, content: str) -> str:
    """Short fingerprint of source + content to skip already-processed inputs."""
    return hashlib.sha256(f"{source_file}\n{content}".encode("utf-8")).hexdigest()[:16]


def run_batch(items: list[tuple[str, str]], seen: set[str] | None = None) -> tuple[list[dict[str, Any]], set[str]]:
    """Process each (source_file, text) only once using input_hash."""
    seen = set() if seen is None else seen
    results: list[dict[str, Any]] = []
    for source_file, text in items:
        h = input_hash(source_file, text)
        if h in seen:
            continue
        seen.add(h)
        results.append(extract_notice(text, source_file))
    return results, seen
