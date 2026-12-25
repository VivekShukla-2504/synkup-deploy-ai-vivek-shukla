"""Tests for .docx text & table extraction in server.py."""

import io
import zipfile

import pytest

from server import _extract_docx_text


def _build_docx(body_xml: str) -> bytes:
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{body_xml}</w:body></w:document>"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("word/document.xml", document_xml)
    return buf.getvalue()


def test_extract_docx_paragraphs_and_tables() -> None:
    raw = _build_docx(
        "<w:p><w:r><w:t>SecPod Campus Drive</w:t></w:r></w:p>"
        "<w:tbl><w:tr>"
        "<w:tc><w:p><w:r><w:t>Stipend</w:t></w:r></w:p></w:tc>"
        "<w:tc><w:p><w:r><w:t>Rs. 25,000/month</w:t></w:r></w:p></w:tc>"
        "</w:tr></w:tbl>"
        "<w:p><w:r><w:t>Apply before</w:t><w:br/><w:t>10 Jan 2027</w:t></w:r></w:p>"
    )
    text = _extract_docx_text(raw)
    assert "SecPod Campus Drive" in text
    assert "Stipend | Rs. 25,000/month" in text
    assert "Apply before\n10 Jan 2027" in text


def test_extract_docx_empty_body() -> None:
    raw = _build_docx("<w:p><w:r><w:t>   </w:t></w:r></w:p>")
    assert _extract_docx_text(raw) == ""


def test_extract_docx_invalid_zip_raises() -> None:
    with pytest.raises(zipfile.BadZipFile):
        _extract_docx_text(b"not a real docx file")
