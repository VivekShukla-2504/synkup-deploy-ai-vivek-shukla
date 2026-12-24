"""Campus Placement Notice Extractor (v2 — Day 13).

Hybrid extractor:
- Prompt loaded from src/prompt.txt
- Structured JSON schema via Gemini response_schema
- Strict Pydantic model_validate_json validation
- Retry once with validation error; if still invalid, flag `shape_invalid`
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, ValidationError

ROOT = Path(__file__).resolve().parent.parent
PROMPT_PATH = ROOT / "src" / "prompt.txt"
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_INPUT_CHARS = 40_000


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


def fix_corrupted_rupee(val: str | None, source_text: str) -> str | None:
    """Restore `₹` when the model substitutes bullet `•` before digits and `₹` is in the source."""
    if isinstance(val, str) and "₹" in source_text and BULLET_RUPEE_RE.match(val.strip()):
        return "₹" + val.strip()[1:]
    return val


def parse_cgpa(text: str) -> float | None:
    """Extract numeric CGPA preserving up to 2 decimal places (e.g. 8.25 stays 8.25)."""
    match = CGPA_RE.search(text or "")
    if not match:
        return None
    raw = match.group(1) or match.group(2)
    return float(raw)


def load_prompt_template() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def strip_code_fences(raw_text: str) -> str:
    """Remove optional ```json ... ``` markdown fences around model output."""
    match = FENCE_RE.match(raw_text or "")
    return match.group(1).strip() if match else (raw_text or "").strip()


def normalize_output(
    parsed: dict[str, Any],
    source_text: str,
    *,
    extra_flags: list[str] | None = None,
) -> dict[str, Any]:
    """Guarantee every required key exists and compute deterministic flags."""
    output: dict[str, Any] = {key: parsed.get(key, None) for key in REQUIRED_KEYS if key != "flags"}

    for key, val in list(output.items()):
        if key != "is_conditional_fte" and isinstance(val, str) and not val.strip():
            output[key] = None

    for money_key in ("internship_stipend", "traineeship_stipend", "fte_ctc", "bond_amount"):
        output[money_key] = fix_corrupted_rupee(output[money_key], source_text)

    if not isinstance(output["is_conditional_fte"], bool):
        output["is_conditional_fte"] = None
    elif output["is_conditional_fte"] is True and not CONDITIONAL_FTE_RE.search(source_text):
        # Guard against invented conditional FTE flags when no supporting wording exists.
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

    flags: list[str] = list(extra_flags or [])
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


def _call_model(client: Any, model: str, prompt: str) -> str:
    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_schema": NoticeExtraction,
            },
        )
    except TypeError:
        # Fallback for minimal fake clients that don't accept `config`.
        response = client.models.generate_content(model=model, contents=prompt)
    return response.text or ""


def extract_notice(
    text: str,
    *,
    client: Any | None = None,
    model: str | None = None,
    prompt_template: str | None = None,
) -> dict[str, Any]:
    """Extract, validate with Pydantic, retry once on failure, or flag `shape_invalid`."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("invalid_input_file: notice text is empty")
    if len(text) > MAX_INPUT_CHARS:
        raise ValueError(
            f"input_too_long: {len(text)} chars exceeds limit of {MAX_INPUT_CHARS}"
        )

    active_model = model or DEFAULT_MODEL
    active_client = client if client is not None else _build_client()
    template = prompt_template if prompt_template is not None else load_prompt_template()
    prompt = template.replace("{notice_text}", text)

    raw_text = _call_model(active_client, active_model, prompt)
    cleaned = strip_code_fences(raw_text)

    try:
        validated = NoticeExtraction.model_validate_json(cleaned)
        return normalize_output(validated.model_dump(), text)
    except (ValidationError, ValueError) as first_error:
        retry_prompt = (
            f"{prompt}\n\n"
            f"Your previous reply failed JSON schema validation:\n{first_error}\n"
            "Return ONLY a valid JSON object matching the exact field names and types."
        )
        retry_raw = _call_model(active_client, active_model, retry_prompt)
        retry_cleaned = strip_code_fences(retry_raw)
        try:
            validated = NoticeExtraction.model_validate_json(retry_cleaned)
            return normalize_output(validated.model_dump(), text)
        except (ValidationError, ValueError):
            return normalize_output({}, text, extra_flags=["shape_invalid"])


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
        content = path.read_text(encoding="utf-8")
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


def main(argv: list[str] | None = None) -> None:
    args = argv if argv is not None else sys.argv[1:]
    input_path = Path(args[0]) if args else ROOT / "01-inputs" / "input_01_secpod.txt"
    if not input_path.exists():
        print(f"invalid_input_file: {input_path} does not exist", file=sys.stderr)
        sys.exit(1)

    text = input_path.read_text(encoding="utf-8")
    result = extract_notice(text)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
