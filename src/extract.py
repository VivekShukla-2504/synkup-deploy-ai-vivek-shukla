"""Campus Placement Notice Extractor (v1 — Day 11).

End-to-end hybrid extractor: Gemini API for unstructured field extraction +
deterministic Python rules for validation, fence stripping, schema keys, and flags.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_INPUT_CHARS = 40_000

REQUIRED_KEYS = (
    "company_name",
    "job_role",
    "employment_type",
    "internship_stipend",
    "internship_duration",
    "traineeship_stipend",
    "fte_ctc",
    "is_conditional_fte",
    "bond_amount",
    "location",
    "eligibility",
    "application_deadline",
    "onboarding_date",
    "application_link",
    "flags",
)

PROMPT_TEMPLATE = """Extract placement notice details from the text below and return ONLY valid JSON with these exact keys (no markdown fences, no commentary):
- company_name
- job_role
- employment_type
- internship_stipend
- internship_duration
- traineeship_stipend
- fte_ctc
- is_conditional_fte (true, false, or null)
- bond_amount
- location
- eligibility (formal degree/branch/batch/CGPA criteria only; NOT a general skills list)
- application_deadline (application closing date ONLY; do NOT put onboarding/joining dates here)
- onboarding_date
- application_link

Rules:
- Use null for any field that is absent, unclear, or undecided.
- Never guess or invent a salary, deadline, or eligibility requirement.
- Preserve conditional wording and multi-stage stipends separately (do not drop internship or traineeship stipends).

Notice:
\"\"\"
{notice_text}
\"\"\"
"""

URL_RE = re.compile(r"https?://\S+")
UNRESOLVED_LINK_RE = re.compile(r"where to apply\?\s*[-:]\s*link\b", re.IGNORECASE)
FENCE_RE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.DOTALL | re.IGNORECASE)


def strip_code_fences(raw_text: str) -> str:
    """Remove optional ```json ... ``` markdown fences around model output."""
    match = FENCE_RE.match(raw_text or "")
    return match.group(1).strip() if match else (raw_text or "").strip()


def normalize_output(parsed: dict[str, Any], source_text: str) -> dict[str, Any]:
    """Guarantee every required key exists and compute deterministic flags."""
    output: dict[str, Any] = {}
    for key in REQUIRED_KEYS:
        if key == "flags":
            output[key] = []
        else:
            output[key] = parsed.get(key, None)

    # Normalize empty strings to None so absent checks stay unambiguous.
    for key in REQUIRED_KEYS:
        if key not in ("flags", "is_conditional_fte"):
            val = output[key]
            if isinstance(val, str) and not val.strip():
                output[key] = None

    if not isinstance(output["is_conditional_fte"], bool):
        output["is_conditional_fte"] = None

    # URL regex fallback if model missed an explicit https:// link.
    if output["application_link"] is None:
        url_match = URL_RE.search(source_text)
        if url_match:
            output["application_link"] = url_match.group(0).rstrip(".,);")

    # Never let onboarding_date silently duplicate into application_deadline.
    if (
        output["application_deadline"] is not None
        and output["onboarding_date"] is not None
        and output["application_deadline"] == output["onboarding_date"]
    ):
        output["application_deadline"] = None

    # Deterministic flags.
    flags: list[str] = []
    if isinstance(parsed.get("flags"), list):
        flags.extend(str(f) for f in parsed["flags"] if f)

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


def extract_notice(
    text: str,
    *,
    client: Any | None = None,
    model: str | None = None,
) -> dict[str, Any]:
    """Extract structured placement fields from a plain-text notice."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("invalid_input_file: notice text is empty")
    if len(text) > MAX_INPUT_CHARS:
        raise ValueError(
            f"input_too_long: {len(text)} chars exceeds limit of {MAX_INPUT_CHARS}"
        )

    active_model = model or DEFAULT_MODEL
    active_client = client if client is not None else _build_client()

    prompt = PROMPT_TEMPLATE.format(notice_text=text)
    response = active_client.models.generate_content(
        model=active_model,
        contents=prompt,
    )
    cleaned = strip_code_fences(response.text or "")
    parsed = json.loads(cleaned)
    if not isinstance(parsed, dict):
        raise ValueError("invalid_json_response: expected a JSON object")

    return normalize_output(parsed, text)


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
