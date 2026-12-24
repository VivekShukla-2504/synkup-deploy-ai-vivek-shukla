"""Day 3 baseline extractor: calls Gemini API from code on 3 anonymized inputs.

Saves raw model outputs and logs input tokens, output tokens, and estimated cost in INR.
"""

from __future__ import annotations

import csv
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

try:
    from google import genai
except ImportError:
    print(
        "Missing dependency: google-genai. Run: .\\venv\\Scripts\\pip.exe install -r requirements.txt",
        file=sys.stderr,
    )
    sys.exit(1)

ROOT = Path(__file__).resolve().parent.parent
INPUT_FILES = [
    ROOT / "01-inputs" / "input_01_secpod.txt",
    ROOT / "01-inputs" / "input_02_epam.txt",
    ROOT / "01-inputs" / "input_03_recruit_crm.txt",
]
OUTPUT_DIR = ROOT / "outputs"
RAW_OUTPUT_PATH = OUTPUT_DIR / "extract_v0_raw.json"
TOKEN_LOG_PATH = OUTPUT_DIR / "extract_v0_usage.csv"

# Documented reference pricing for cost estimation (update if provider rates change).
# Gemini 2.5 Flash standard paid-tier rates (USD per 1M tokens) for text input/output.
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
USD_PER_1M_INPUT_TOKENS = 0.30
USD_PER_1M_OUTPUT_TOKENS = 2.50
USD_TO_INR = 84.0

PROMPT_TEMPLATE = """Extract the following fields from the campus placement notice below and return ONLY valid JSON with these exact keys:
- company_name
- job_role
- salary
- location
- eligibility
- application_deadline

If a field is not mentioned in the text, set its value to null.

Notice:
\"\"\"
{notice_text}
\"\"\"
"""


def estimate_cost_inr(tokens_in: int, tokens_out: int) -> float:
    usd = (
        (tokens_in / 1_000_000) * USD_PER_1M_INPUT_TOKENS
        + (tokens_out / 1_000_000) * USD_PER_1M_OUTPUT_TOKENS
    )
    return round(usd * USD_TO_INR, 6)


def main() -> None:
    load_dotenv(ROOT / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        print(
            "GEMINI_API_KEY is missing or still set to the placeholder in .env. "
            "Add your real key from Google AI Studio and rerun.",
            file=sys.stderr,
        )
        sys.exit(1)

    client = genai.Client(api_key=api_key)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    results = []
    usage_rows = []
    timestamp = datetime.now(timezone.utc).isoformat()

    for path in INPUT_FILES:
        if not path.exists():
            print(f"Input file not found: {path}", file=sys.stderr)
            sys.exit(1)

        notice_text = path.read_text(encoding="utf-8")
        prompt = PROMPT_TEMPLATE.format(notice_text=notice_text)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )

        raw_text = response.text or ""
        usage = getattr(response, "usage_metadata", None)
        tokens_in = int(getattr(usage, "prompt_token_count", 0) or 0)
        tokens_out = int(getattr(usage, "candidates_token_count", 0) or 0)
        cost_inr = estimate_cost_inr(tokens_in, tokens_out)

        results.append(
            {
                "timestamp_utc": timestamp,
                "input_file": str(path.relative_to(ROOT)).replace("\\", "/"),
                "model": MODEL_NAME,
                "raw_response": raw_text,
                "tokens_in": tokens_in,
                "tokens_out": tokens_out,
                "estimated_cost_inr": cost_inr,
            }
        )
        usage_rows.append(
            {
                "timestamp_utc": timestamp,
                "input_file": str(path.relative_to(ROOT)).replace("\\", "/"),
                "model": MODEL_NAME,
                "tokens_in": tokens_in,
                "tokens_out": tokens_out,
                "estimated_cost_inr": cost_inr,
                "usd_per_1m_in": USD_PER_1M_INPUT_TOKENS,
                "usd_per_1m_out": USD_PER_1M_OUTPUT_TOKENS,
                "usd_to_inr": USD_TO_INR,
            }
        )
        print(
            f"{path.name}: tokens_in={tokens_in}, tokens_out={tokens_out}, "
            f"est_cost_inr=₹{cost_inr:.6f}"
        )

    RAW_OUTPUT_PATH.write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    with TOKEN_LOG_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(usage_rows[0].keys()))
        writer.writeheader()
        writer.writerows(usage_rows)

    print(f"\nSaved raw outputs to: {RAW_OUTPUT_PATH.relative_to(ROOT)}")
    print(f"Saved token/cost log to: {TOKEN_LOG_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
