r"""NoticeIQ — Lightweight Starlette + Uvicorn web server (v1.1).

Serves the custom HTML/CSS/JS UI at http://127.0.0.1:8000 and exposes clean JSON APIs
backed by src/extract.py and pypdf.

Run locally:
    .\venv\Scripts\python.exe server.py
"""

from __future__ import annotations

import csv
import io
import time
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import uvicorn
from pypdf import PdfReader
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, Response
from starlette.routing import Route

from src.extract import (
    DEFAULT_MODEL,
    REQUIRED_KEYS,
    ExtractionError,
    enrich_numeric_fields,
    extract_notice,
    find_source_evidence,
)

ROOT = Path(__file__).resolve().parent
WEB_INDEX = ROOT / "web" / "index.html"

NUMERIC_KEYS = ("stipend_monthly_inr", "fte_ctc_min_lpa", "fte_ctc_max_lpa", "cgpa_min")
CSV_KEYS = list(REQUIRED_KEYS) + list(NUMERIC_KEYS)

SAMPLES = {
    "secpod": ("SecPod · Clean WhatsApp", ROOT / "01-inputs" / "input_01_secpod.txt"),
    "epam": ("EPAM · Missing eligibility", ROOT / "01-inputs" / "input_02_epam.txt"),
    "recruit_crm": ("Recruit CRM · 3-tier + LINK", ROOT / "01-inputs" / "input_03_recruit_crm.txt"),
    "aihifusion": ("AIHIFusion · Bond + 70%", ROOT / "01-inputs" / "input_04_aihifusion.txt"),
    "unlox": ("Unlox · Target-linked", ROOT / "01-inputs" / "input_05_unlox.txt"),
    "dirty_hinglish": ("Dirty · Hinglish caveat", ROOT / "data" / "dirty" / "dirty_06_hinglish.txt"),
    "dirty_no_salary": ("Dirty · Missing salary", ROOT / "data" / "dirty" / "dirty_01_removed_salary.txt"),
}


async def homepage(_: Request) -> FileResponse:
    return FileResponse(WEB_INDEX)


async def list_samples(_: Request) -> JSONResponse:
    items = [
        {"id": key, "label": label}
        for key, (label, path) in SAMPLES.items()
        if path.exists()
    ]
    return JSONResponse({"model": DEFAULT_MODEL, "samples": items})


async def get_sample(request: Request) -> JSONResponse:
    sid = request.path_params["sample_id"]
    entry = SAMPLES.get(sid)
    if not entry or not entry[1].exists():
        return JSONResponse({"error": "Sample not found."}, status_code=404)
    label, path = entry
    return JSONResponse(
        {"id": sid, "label": label, "text": path.read_text(encoding="utf-8")}
    )


def _run_extraction(text: str, source_name: str = "Notice") -> dict:
    t0 = time.perf_counter()
    result = extract_notice(text)
    numeric = enrich_numeric_fields(result, text)
    evidence = find_source_evidence(result, text)
    elapsed_ms = round((time.perf_counter() - t0) * 1000)
    return {
        "source_name": source_name,
        "elapsed_ms": elapsed_ms,
        "model": DEFAULT_MODEL,
        "result": result,
        "numeric": numeric,
        "evidence": evidence,
        "source_text": text,
    }


async def api_extract(request: Request) -> JSONResponse:
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"flag": "invalid_input_file", "error": "Invalid JSON body."}, status_code=400)
    text = (body.get("text") or "").strip()
    source_name = body.get("source_name") or "Pasted notice"
    try:
        return JSONResponse(_run_extraction(text, source_name))
    except ExtractionError as exc:
        return JSONResponse({"flag": exc.flag, "error": exc.user_message}, status_code=400)
    except Exception as exc:
        return JSONResponse({"flag": "runtime_error", "error": f"{type(exc).__name__}: check GEMINI_API_KEY in .env."}, status_code=500)


DOCX_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _docx_paragraph_text(elem: ET.Element) -> str:
    parts: list[str] = []
    for node in elem.iter():
        if node.tag == f"{DOCX_NS}t" and node.text:
            parts.append(node.text)
        elif node.tag == f"{DOCX_NS}tab":
            parts.append("\t")
        elif node.tag == f"{DOCX_NS}br":
            parts.append("\n")
    return "".join(parts).strip()


def _extract_docx_text(raw: bytes) -> str:
    """Extract paragraph and table text from a .docx file using stdlib only."""
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        info = zf.getinfo("word/document.xml")
        if info.file_size > 20 * 1024 * 1024:
            raise ValueError("DOCX document.xml exceeds 20 MB uncompressed limit")
        xml_bytes = zf.read(info)
    root = ET.fromstring(xml_bytes)
    body = root.find(f"{DOCX_NS}body")
    if body is None:
        return ""
    lines: list[str] = []
    for child in body:
        if child.tag == f"{DOCX_NS}p":
            txt = _docx_paragraph_text(child)
            if txt:
                lines.append(txt)
        elif child.tag == f"{DOCX_NS}tbl":
            for row in child.findall(f"{DOCX_NS}tr"):
                cells = []
                for cell in row.findall(f"{DOCX_NS}tc"):
                    cell_parts = [
                        _docx_paragraph_text(p)
                        for p in cell.findall(f"{DOCX_NS}p")
                    ]
                    cell_txt = " ".join(p for p in cell_parts if p)
                    if cell_txt:
                        cells.append(cell_txt)
                if cells:
                    lines.append(" | ".join(cells))
    return "\n".join(lines)


async def api_extract_file(request: Request) -> JSONResponse:
    form = await request.form()
    upload = form.get("file")
    if upload is None:
        return JSONResponse({"flag": "invalid_input_file", "error": "No file uploaded."}, status_code=400)

    filename = getattr(upload, "filename", "uploaded.txt") or "uploaded.txt"
    raw = await upload.read()
    if len(raw) > 10 * 1024 * 1024:
        return JSONResponse(
            {"flag": "input_too_long", "error": "File is larger than 10 MB. Please upload a smaller notice."},
            status_code=400,
        )

    if filename.lower().endswith(".pdf"):
        try:
            reader = PdfReader(io.BytesIO(raw))
            pages = [(p.extract_text() or "").strip() for p in reader.pages]
            text = "\n\n".join(p for p in pages if p)
            if not text.strip():
                return JSONResponse(
                    {"flag": "invalid_input_file", "error": "No text found in PDF (it may be scanned/image-only)."},
                    status_code=400,
                )
        except Exception:
            return JSONResponse(
                {"flag": "invalid_input_file", "error": "Could not read this PDF file."},
                status_code=400,
            )
    elif filename.lower().endswith(".docx"):
        try:
            text = _extract_docx_text(raw)
            if not text.strip():
                return JSONResponse(
                    {"flag": "invalid_input_file", "error": "No text found in this Word (.docx) file."},
                    status_code=400,
                )
        except Exception:
            return JSONResponse(
                {"flag": "invalid_input_file", "error": "Could not read this Word (.docx) file."},
                status_code=400,
            )
    elif filename.lower().endswith(".doc"):
        return JSONResponse(
            {"flag": "invalid_input_file", "error": "Legacy .doc format is not supported. Please save as .docx, .pdf, or UTF-8 .txt."},
            status_code=400,
        )
    elif b"\x00" in raw:
        return JSONResponse(
            {"flag": "invalid_input_file", "error": "Binary file detected. Upload a UTF-8 .txt, text-based .pdf, or .docx."},
            status_code=400,
        )
    else:
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            return JSONResponse(
                {"flag": "invalid_input_file", "error": "File is not valid UTF-8 text."},
                status_code=400,
            )

    try:
        return JSONResponse(_run_extraction(text, filename))
    except ExtractionError as exc:
        return JSONResponse({"flag": exc.flag, "error": exc.user_message}, status_code=400)
    except Exception as exc:
        return JSONResponse({"flag": "runtime_error", "error": f"{type(exc).__name__}: check GEMINI_API_KEY in .env."}, status_code=500)


async def api_export_csv(request: Request) -> Response:
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON body."}, status_code=400)
    rows = body.get("rows") if isinstance(body, dict) else None
    if not isinstance(rows, list):
        return JSONResponse({"error": "Invalid rows payload."}, status_code=400)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_KEYS)
    writer.writeheader()
    for item in rows:
        if not isinstance(item, dict):
            continue
        base = item.get("result") if isinstance(item.get("result"), dict) else item
        flat = dict(base)
        if isinstance(item.get("numeric"), dict):
            flat.update(item["numeric"])
        raw_flags = flat.get("flags")
        if isinstance(raw_flags, list):
            flat["flags"] = "; ".join(str(f) for f in raw_flags)
        elif raw_flags is None:
            flat["flags"] = ""
        else:
            flat["flags"] = str(raw_flags)
        writer.writerow({k: "" if flat.get(k) is None else flat.get(k, "") for k in CSV_KEYS})
    return Response(
        content=buf.getvalue().encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="placement_notices.csv"'},
    )


async def health(_: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "model": DEFAULT_MODEL})


app = Starlette(
    routes=[
        Route("/", homepage, methods=["GET"]),
        Route("/health", health, methods=["GET"]),
        Route("/api/samples", list_samples, methods=["GET"]),
        Route("/api/sample/{sample_id}", get_sample, methods=["GET"]),
        Route("/api/extract", api_extract, methods=["POST"]),
        Route("/api/extract-file", api_extract_file, methods=["POST"]),
        Route("/api/export-csv", api_export_csv, methods=["POST"]),
    ]
)

if __name__ == "__main__":
    print("NoticeIQ running at http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)
