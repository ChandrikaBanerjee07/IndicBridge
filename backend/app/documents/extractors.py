"""Text extraction from PDF, DOCX, and TXT documents."""

import io

import pypdf
from docx import Document

from app.documents.exceptions import NoTextExtractedError


def extract_pdf_pages(file_bytes: bytes) -> list[str]:
    reader = pypdf.PdfReader(io.BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    if not any(page.strip() for page in pages):
        raise NoTextExtractedError()
    return pages


def load_docx(file_bytes: bytes) -> Document:
    return Document(io.BytesIO(file_bytes))


def extract_docx_paragraphs(document: Document) -> list[str]:
    texts = [paragraph.text for paragraph in document.paragraphs]
    if not any(text.strip() for text in texts):
        raise NoTextExtractedError()
    return texts


def extract_txt(file_bytes: bytes) -> str:
    text = file_bytes.decode("utf-8", errors="replace")
    if not text.strip():
        raise NoTextExtractedError()
    return text
