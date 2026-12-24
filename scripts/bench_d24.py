"""Day 24 live cost benchmark: 10 inputs before vs. after compact prompt (paced for 15 RPM free tier)."""

import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from src.extract import DEFAULT_MODEL, NoticeExtraction

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    load_dotenv(ROOT / ".env")
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    paths = sorted((ROOT / "01-inputs").glob("*.txt")) + sorted(
        (ROOT / "data" / "dirty").glob("*.txt")
    )[:5]
    full_tpl = (ROOT / "src" / "prompt.txt").read_text(encoding="utf-8")
    short_tpl = (ROOT / "src" / "prompt_compact.txt").read_text(encoding="utf-8")

    out: dict[str, list[dict]] = {"before": [], "after": []}
    for label, tpl in (("before", full_tpl), ("after", short_tpl)):
        for p in paths:
            prompt = tpl.replace("{notice_text}", p.read_text(encoding="utf-8"))
            resp = client.models.generate_content(
                model=DEFAULT_MODEL,
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": NoticeExtraction,
                },
            )
            u = getattr(resp, "usage_metadata", None)
            out[label].append(
                {
                    "file": str(p.relative_to(ROOT)).replace("\\", "/"),
                    "tokens_in": int(getattr(u, "prompt_token_count", 0) or 0),
                    "tokens_out": int(getattr(u, "candidates_token_count", 0) or 0),
                    "cached_tokens": int(getattr(u, "cached_content_token_count", 0) or 0),
                }
            )
            time.sleep(4.5)  # Stay under 15 RPM free-tier limit

    target = ROOT / "outputs" / "d24_cost_benchmark.json"
    target.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("done:", len(out["before"]), len(out["after"]))


if __name__ == "__main__":
    main()
