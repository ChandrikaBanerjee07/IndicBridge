import io

import pytest
from docx import Document

from app.documents.exceptions import NoTextExtractedError
from app.documents.extractors import extract_docx_paragraphs, extract_pdf_pages, extract_txt, load_docx


def _make_docx_bytes(paragraphs: list[str]) -> bytes:
    document = Document()
    for text in paragraphs:
        document.add_paragraph(text)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def test_extract_txt_returns_decoded_text():
    assert extract_txt("Hello world".encode("utf-8")) == "Hello world"


def test_extract_txt_rejects_blank_content():
    with pytest.raises(NoTextExtractedError):
        extract_txt("   \n  ".encode("utf-8"))


def test_extract_docx_paragraphs_returns_all_paragraph_texts():
    data = _make_docx_bytes(["First paragraph.", "Second paragraph."])
    document = load_docx(data)
    paragraphs = extract_docx_paragraphs(document)
    assert paragraphs == ["First paragraph.", "Second paragraph."]


def test_extract_docx_paragraphs_rejects_empty_document():
    data = _make_docx_bytes(["", "   "])
    document = load_docx(data)
    with pytest.raises(NoTextExtractedError):
        extract_docx_paragraphs(document)


def test_extract_pdf_pages_rejects_pdf_with_no_extractable_text():
    # A minimal valid PDF with no text objects at all.
    from reportlab.pdfgen import canvas

    buffer = io.BytesIO()
    canvas.Canvas(buffer).save()
    with pytest.raises(NoTextExtractedError):
        extract_pdf_pages(buffer.getvalue())
