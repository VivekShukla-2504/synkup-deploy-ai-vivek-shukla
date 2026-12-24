"""Campus Placement Notice Extractor (v3 — Day 22 hardened).

Hybrid extractor:
- Prompt loaded from src/prompt.txt
- Structured JSON schema via Gemini response_schema
- Strict Pydantic model_validate_json validation
- Retries ONLY timeouts and 429 errors (bounded backoff, max 2 retries)
- Explicit user messages (<= 20 words, no stack trace, no secrets)
- Deterministic rules: CGPA (2 decimals), conditional-FTE grounding, `₹` repair, hash dedup
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import random
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, ValidationError

ROOT = Path(__file__).resolve().parent.parent
PROMPT_PATH = ROOT / "src" / "prompt.txt"
DEFAULT_LOG_PATH = ROOT / "run.log"
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_INPUT_CHARS = 40_000
MAX_RETRIES = 2  # 1 initial try + 2 retries = 3 tries total


def _log_event(
    log_path: Path | None,
    event: str,
    input_id: str,
    **fields: Any,
) -> None:
    """Append one safe structured event line to run.log (no API keys, no raw notice/PII)."""
    if log_path is None:
        return
    ts = datetime.now(timezone.utc).isoformat()
    parts = [f"ts={ts}", f"event={event}", f"input_id={input_id}"]
    for k, v in fields.items():
        if v is not None:
            parts.append(f"{k}={v}")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(" ".join(parts) + "\n")

USER_MESSAGES = {
    "invalid_input_file": "Invalid input file. Please provide a non-empty UTF-8 .txt placement notice.",
    "input_too_long": "Notice is too long to process in one call. Shorten or split the file.",
    "rate_limited_429": "Rate limit reached (429). Please wait a moment and try again.",
    "api_unavailable": "Model service timed out or is unavailable. Please try again later.",
    "invalid_json_response": "Model reply was invalid or cut off. Please review this notice manually.",
    "field_parse_error": "Some fields could not be parsed cleanly. Please review flagged values manually.",
}


class ExtractionError(ValueError):
    """Structured error carrying a spec flag and short user-facing message."""

    def __init__(self, flag: str, detail: str = "") -> None:
        self.flag = flag
        self.user_message = USER_MESSAGES[flag]
        self.detail = detail
        super().__init__(f"{flag}: {self.user_message}")


class NoticeExtraction(BaseModel):
    model_config = ConfigDict(extra="ignore")

    company_name: str | None = None
    job_role: str | None = None
    employment_type: str | None = None
    internship_stipend: str | None = None
    internship_duration: str | None = None
    traineeship_stipend: str | None = None
    fte_ctc: str | None = None
    is_conditional_fte: bool | None = None
    bond_amount: str | None = None
    location: str | None = None
    eligibility: str | None = None
    application_deadline: str | None = None
    onboarding_date: str | None = None
    application_link: str | None = None


REQUIRED_KEYS = tuple(NoticeExtraction.model_fields.keys()) + ("flags",)

URL_RE = re.compile(r"https?://\S+")
UNRESOLVED_LINK_RE = re.compile(r"where to apply\?\s*[-:]\s*link\b", re.IGNORECASE)
FENCE_RE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.DOTALL | re.IGNORECASE)
CGPA_RE = re.compile(
    r"(?:(?:min(?:imum)?\s+)?cgpa\s*[:=-]?\s*(\d+(?:\.\d{1,2})?)|(\d+(?:\.\d{1,2})?)\s*cgpa\b)",
    re.IGNORECASE,
)
CONDITIONAL_FTE_RE = re.compile(
    r"\b(?:may be offered|based on (?:your )?performance|subject to performance|upon successful completion|pre-placement offer|ppo)\b",
    re.IGNORECASE,
)
BULLET_RUPEE_RE = re.compile(r"^•(?=\s*\d)")
STIPEND_UNCONFIRMED_RE = re.compile(
    r"(?:confirm\s+hoga|interview\s+ke\s+baad|baad\s+mein\s+confirm|tentative|to\s+be\s+confirmed|subject\s+to\s+interview|\btbc\b|\btbd\b)",
    re.IGNORECASE,
)


def parse_cgpa(text: str) -> float | None:
    """Extract numeric CGPA preserving up to 2 decimal places (e.g. 8.25 stays 8.25)."""
    match = CGPA_RE.search(text or "")
    if not match:
        return None
    raw = match.group(1) or match.group(2)
    return float(raw)


_AMOUNT_INR_RE = re.compile(r"(?:₹|rs\.?|inr)?\s*(\d{1,3}(?:,\d{2,3})+|\d+)(?:\.\d+)?", re.IGNORECASE)
_LPA_RANGE_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(?:to|[-–—])\s*(\d+(?:\.\d+)?)\s*lpa\b",
    re.IGNORECASE,
)
_LPA_SINGLE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*lpa\b", re.IGNORECASE)
_ANNUAL_INR_RE = re.compile(
    r"(?:₹|rs\.?|inr)?\s*(\d{1,3}(?:,\d{2,3})+|\d{6,})\s*(?:per\s+annum|p\.?a\.?|/\s*year|/\s*yr)",
    re.IGNORECASE,
)


def parse_monthly_stipend_inr(text: str | None) -> int | None:
    """Extract first monthly stipend integer in INR (e.g. 'INR 7,500/month' -> 7500)."""
    if not isinstance(text, str) or not text.strip():
        return None
    match = _AMOUNT_INR_RE.search(text)
    if not match:
        return None
    return int(match.group(1).replace(",", ""))


def parse_ctc_lpa_range(text: str | None) -> tuple[float | None, float | None]:
    """Parse FTE/PPO CTC into (min_lpa, max_lpa) floats."""
    if not isinstance(text, str) or not text.strip():
        return None, None
    rng = _LPA_RANGE_RE.search(text)
    if rng:
        return float(rng.group(1)), float(rng.group(2))
    single = _LPA_SINGLE_RE.search(text)
    if single:
        val = float(single.group(1))
        return val, val
    annual = _ANNUAL_INR_RE.search(text)
    if annual:
        val = round(int(annual.group(1).replace(",", "")) / 100_000, 2)
        return val, val
    return None, None


def enrich_numeric_fields(result: dict[str, Any], source_text: str = "") -> dict[str, Any]:
    """Derive deterministic numeric columns for sorting/filtering without mutating result."""
    stipend_src = result.get("internship_stipend") or result.get("traineeship_stipend")
    ctc_min, ctc_max = parse_ctc_lpa_range(result.get("fte_ctc"))
    cgpa_min = parse_cgpa(result.get("eligibility") or "") or parse_cgpa(source_text)
    return {
        "stipend_monthly_inr": parse_monthly_stipend_inr(stipend_src),
        "fte_ctc_min_lpa": ctc_min,
        "fte_ctc_max_lpa": ctc_max,
        "cgpa_min": cgpa_min,
    }


def find_source_evidence(result: dict[str, Any], source_text: str) -> dict[str, dict[str, Any]]:
    """Locate the exact source line supporting each non-null extracted field (zero extra tokens)."""
    lines = [(idx + 1, line.strip()) for idx, line in enumerate(source_text.splitlines()) if line.strip()]
    evidence: dict[str, dict[str, Any]] = {}
    for key in REQUIRED_KEYS:
        if key in ("flags", "is_conditional_fte"):
            continue
        val = result.get(key)
        if not isinstance(val, str) or not val.strip():
            continue
        val_low = val.strip().lower()
        matched: tuple[int, str] | None = None
        for lineno, line in lines:
            if val_low in line.lower():
                matched = (lineno, line)
                break
        if matched is None:
            # Token overlap fallback for slightly reformatted extracted strings
            tokens = [t for t in re.split(r"[\s,;/|()–—-]+", val_low) if len(t) >= 3]
            if tokens:
                best_score = 0
                for lineno, line in lines:
                    line_low = line.lower()
                    score = sum(1 for t in tokens if t in line_low)
                    if score > best_score and score >= max(1, len(tokens) // 2):
                        best_score = score
                        matched = (lineno, line)
        if matched is not None:
            snippet = matched[1]
            if len(snippet) > 95:
                snippet = snippet[:92] + "..."
            evidence[key] = {"line": matched[0], "quote": snippet}
    return evidence


def fix_corrupted_rupee(val: str | None, source_text: str) -> str | None:
    """Restore `₹` when the model substitutes bullet `•` before digits and `₹` is in the source."""
    if isinstance(val, str) and "₹" in source_text and BULLET_RUPEE_RE.match(val.strip()):
        return "₹" + val.strip()[1:]
    return val


def load_prompt_template() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def strip_code_fences(raw_text: str) -> str:
    """Remove optional ```json ... ``` markdown fences around model output."""
    match = FENCE_RE.match(raw_text or "")
    return match.group(1).strip() if match else (raw_text or "").strip()


def validate_input_file(path: Path) -> str:
    """Validate that a file path is a non-empty, readable UTF-8 .txt notice."""
    if not path.exists() or not path.is_file():
        raise ExtractionError("invalid_input_file", f"missing file: {path.name}")
    if path.suffix.lower() != ".txt":
        raise ExtractionError("invalid_input_file", f"unsupported extension: {path.suffix}")
    raw_bytes = path.read_bytes()
    if not raw_bytes or b"\x00" in raw_bytes:
        raise ExtractionError("invalid_input_file", "empty or binary file")
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ExtractionError("invalid_input_file", "not valid UTF-8") from exc
    if not text.strip():
        raise ExtractionError("invalid_input_file", "whitespace-only file")
    return text


def normalize_output(
    parsed: dict[str, Any],
    source_text: str,
    *,
    extra_flags: list[str] | None = None,
) -> dict[str, Any]:
    """Guarantee every required key exists and compute deterministic flags."""
    output: dict[str, Any] = {key: parsed.get(key, None) for key in REQUIRED_KEYS if key != "flags"}
    flags: list[str] = list(extra_flags or [])

    for key, val in list(output.items()):
        if key != "is_conditional_fte" and isinstance(val, str) and not val.strip():
            output[key] = None

    for money_key in ("internship_stipend", "traineeship_stipend", "fte_ctc", "bond_amount"):
        output[money_key] = fix_corrupted_rupee(output[money_key], source_text)

    if output["is_conditional_fte"] is not None and not isinstance(output["is_conditional_fte"], bool):
        output["is_conditional_fte"] = None
        if "field_parse_error" not in flags:
            flags.append("field_parse_error")
    elif output["is_conditional_fte"] is True and not CONDITIONAL_FTE_RE.search(source_text):
        output["is_conditional_fte"] = None

    if output["application_link"] is None:
        url_match = URL_RE.search(source_text)
        if url_match:
            output["application_link"] = url_match.group(0).rstrip(".,);")

    if (
        output["application_deadline"] is not None
        and output["onboarding_date"] is not None
        and output["application_deadline"] == output["onboarding_date"]
    ):
        output["application_deadline"] = None

    has_salary = any(
        output[k] is not None
        for k in ("internship_stipend", "traineeship_stipend", "fte_ctc")
    )
    if not has_salary and "salary_missing" not in flags:
        flags.append("salary_missing")
    if output["application_deadline"] is None and "missing_application_deadline" not in flags:
        flags.append("missing_application_deadline")
    if output["is_conditional_fte"] is True and "conditional_fte_offer" not in flags:
        flags.append("conditional_fte_offer")
    if (
        output["internship_stipend"] is not None
        and output["traineeship_stipend"] is not None
        and "multi_stage_compensation" not in flags
    ):
        flags.append("multi_stage_compensation")
    if (
        output["application_link"] is None
        and UNRESOLVED_LINK_RE.search(source_text)
        and "unresolved_link_placeholder" not in flags
    ):
        flags.append("unresolved_link_placeholder")
    if (
        any(output[k] is not None for k in ("internship_stipend", "traineeship_stipend"))
        and STIPEND_UNCONFIRMED_RE.search(source_text)
        and "stipend_unconfirmed" not in flags
    ):
        flags.append("stipend_unconfirmed")

    output["flags"] = flags
    return output


def _build_client() -> Any:
    from google import genai

    load_dotenv(ROOT / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        raise RuntimeError(
            "GEMINI_API_KEY is missing or still set to placeholder in .env"
        )
    return genai.Client(api_key=api_key)


def _classify_retryable(exc: Exception) -> str | None:
    """Return retry flag ONLY for timeouts and 429 rate-limit errors."""
    msg = str(exc).lower()
    if "429" in msg or "rate limit" in msg or "resource_exhausted" in msg or "too many requests" in msg:
        return "rate_limited_429"
    if isinstance(exc, TimeoutError) or "timeout" in msg or "timed out" in msg:
        return "api_unavailable"
    return None


def _call_model(
    client: Any,
    model: str,
    prompt: str,
    *,
    input_id: str = "unknown",
    log_path: Path | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
    jitter_fn: Callable[[], float] = lambda: random.uniform(0.0, 0.25),
) -> str:
    last_flag: str | None = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json",
                        "response_schema": NoticeExtraction,
                        "temperature": 0.0,
                    },
                )
            except TypeError:
                response = client.models.generate_content(model=model, contents=prompt)
            return response.text or ""
        except Exception as exc:
            retry_flag = _classify_retryable(exc)
            if retry_flag is None:
                _log_event(log_path, "error", input_id, flag="api_unavailable", attempt=attempt + 1)
                raise ExtractionError("api_unavailable", type(exc).__name__) from exc
            last_flag = retry_flag
            if attempt < MAX_RETRIES:
                retry_after = getattr(exc, "retry_after", None)
                wait_s = float(retry_after) if retry_after is not None else round(0.5 * (2**attempt) + jitter_fn(), 3)
                _log_event(
                    log_path,
                    "retry_warning",
                    input_id,
                    flag=retry_flag,
                    attempt=attempt + 1,
                    wait_s=wait_s,
                    source="retry_after" if retry_after is not None else "backoff_jitter",
                )
                sleep_fn(wait_s)
            else:
                _log_event(log_path, "retries_exhausted", input_id, flag=last_flag, attempts=attempt + 1)
                raise ExtractionError(last_flag, type(exc).__name__) from exc
    raise ExtractionError(last_flag or "api_unavailable")


def extract_notice(
    text: str,
    *,
    client: Any | None = None,
    model: str | None = None,
    prompt_template: str | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
    jitter_fn: Callable[[], float] = lambda: random.uniform(0.0, 0.25),
    input_id: str | None = None,
    log_path: Path | None = None,
) -> dict[str, Any]:
    """Extract, validate with Pydantic, retry only timeouts/429 (max 3 tries) or single JSON fix."""
    safe_id = input_id or compute_input_hash("notice", text if isinstance(text, str) else "")
    _log_event(log_path, "run_start", safe_id)

    if not isinstance(text, str) or not text.strip():
        _log_event(log_path, "run_end", safe_id, status="rejected", flag="invalid_input_file")
        raise ExtractionError("invalid_input_file", "notice text is empty")
    if "\x00" in text:
        _log_event(log_path, "run_end", safe_id, status="rejected", flag="invalid_input_file")
        raise ExtractionError("invalid_input_file", "binary data in notice text")
    if len(text) > MAX_INPUT_CHARS:
        _log_event(log_path, "run_end", safe_id, status="rejected", flag="input_too_long")
        raise ExtractionError(
            "input_too_long",
            f"{len(text)} chars exceeds limit of {MAX_INPUT_CHARS}",
        )

    active_model = model or DEFAULT_MODEL
    active_client = client if client is not None else _build_client()
    template = prompt_template if prompt_template is not None else load_prompt_template()
    prompt = template.replace("{notice_text}", text)

    try:
        raw_text = _call_model(
            active_client,
            active_model,
            prompt,
            input_id=safe_id,
            log_path=log_path,
            sleep_fn=sleep_fn,
            jitter_fn=jitter_fn,
        )
    except ExtractionError as exc:
        _log_event(log_path, "run_end", safe_id, status="failed", flag=exc.flag)
        raise

    cleaned = strip_code_fences(raw_text)

    try:
        validated = NoticeExtraction.model_validate_json(cleaned)
        result = normalize_output(validated.model_dump(), text)
        _log_event(log_path, "run_end", safe_id, status="ok", flags=",".join(result["flags"]) or "none")
        return result
    except (ValidationError, ValueError) as first_error:
        _log_event(log_path, "retry_warning", safe_id, flag="invalid_json_response", attempt=1)
        retry_prompt = (
            f"{prompt}\n\n"
            f"Your previous reply failed JSON schema validation:\n{first_error}\n"
            "Return ONLY a valid JSON object matching the exact field names and types."
        )
        retry_raw = _call_model(
            active_client,
            active_model,
            retry_prompt,
            input_id=safe_id,
            log_path=log_path,
            sleep_fn=sleep_fn,
            jitter_fn=jitter_fn,
        )
        retry_cleaned = strip_code_fences(retry_raw)
        try:
            validated = NoticeExtraction.model_validate_json(retry_cleaned)
            result = normalize_output(validated.model_dump(), text)
            _log_event(log_path, "run_end", safe_id, status="ok", flags=",".join(result["flags"]) or "none")
            return result
        except (ValidationError, ValueError):
            _log_event(log_path, "run_end", safe_id, status="rejected", flag="invalid_json_response")
            return normalize_output(
                {},
                text,
                extra_flags=["shape_invalid", "invalid_json_response"],
            )


def compute_input_hash(source: str, content: str) -> str:
    """Short deterministic SHA-256 fingerprint of source identifier + content."""
    payload = f"{source}\n{content}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:16]


def process_batch(
    paths: list[Path],
    store_path: Path,
    *,
    client: Any | None = None,
    model: str | None = None,
) -> list[dict[str, Any]]:
    """Process a batch of notices idempotently, skipping already-hashed inputs."""
    if store_path.exists():
        records: list[dict[str, Any]] = json.loads(store_path.read_text(encoding="utf-8"))
    else:
        records = []

    seen_hashes = {r["input_hash"] for r in records if "input_hash" in r}
    for path in paths:
        content = validate_input_file(path)
        source_key = path.name
        input_hash = compute_input_hash(source_key, content)
        if input_hash in seen_hashes:
            continue
        extracted = extract_notice(content, client=client, model=model)
        records.append(
            {
                "input_hash": input_hash,
                "source": source_key,
                "data": extracted,
            }
        )
        seen_hashes.add(input_hash)

    store_path.parent.mkdir(parents=True, exist_ok=True)
    store_path.write_text(
        json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return records


def write_csv(rows: list[dict[str, Any]], csv_path: Path) -> None:
    """Export one or more extracted notice dicts to a clean UTF-8 CSV file."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(REQUIRED_KEYS))
        writer.writeheader()
        for row in rows:
            flat = dict(row)
            if isinstance(flat.get("flags"), list):
                flat["flags"] = "; ".join(flat["flags"])
            writer.writerow({k: flat.get(k, "") for k in REQUIRED_KEYS})


def main(argv: list[str] | None = None) -> None:
    args = argv if argv is not None else sys.argv[1:]
    csv_out: Path | None = None
    positional: list[str] = []
    i = 0
    while i < len(args):
        if args[i] == "--csv" and i + 1 < len(args):
            csv_out = Path(args[i + 1])
            i += 2
        else:
            positional.append(args[i])
            i += 1

    input_path = Path(positional[0]) if positional else ROOT / "01-inputs" / "input_01_secpod.txt"
    try:
        text = validate_input_file(input_path)
        result = extract_notice(text)
    except ExtractionError as exc:
        print(f"[{exc.flag}] {exc.user_message}", file=sys.stderr)
        sys.exit(1)

    if csv_out is not None:
        write_csv([result], csv_out)
        print(f"Saved CSV to: {csv_out}", file=sys.stderr)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
