"""Regenerating translated documents in PDF, DOCX, and TXT formats.

See config.py's module docstring for what "preserve formatting" does and
does not mean for each format here.
"""

import io
from xml.sax.saxutils import escape

from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

from app.documents.config import get_indic_font_path

_INDIC_FONT_NAME = "IndicBridgeIndicFont"
_font_registered = False


def _resolve_pdf_font() -> str:
    """Registers the Indic-capable font once; falls back to Helvetica (Latin-only,
    Indic scripts would render as blank boxes) if the system font isn't found."""
    global _font_registered
    font_path = get_indic_font_path()
    if font_path is None:
        return "Helvetica"

    if not _font_registered:
        pdfmetrics.registerFont(TTFont(_INDIC_FONT_NAME, str(font_path), subfontIndex=0))
        _font_registered = True
    return _INDIC_FONT_NAME


def apply_docx_translations(document: Document, translated_paragraphs: list[str]) -> bytes:
    """Writes translated text back into the same Document, preserving each
    paragraph's style/alignment and its first run's character formatting."""
    for paragraph, translated_text in zip(document.paragraphs, translated_paragraphs):
        if not paragraph.text.strip():
            continue
        if paragraph.runs:
            paragraph.runs[0].text = translated_text
            for run in paragraph.runs[1:]:
                run.text = ""
        else:
            paragraph.add_run(translated_text)

    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def generate_pdf(translated_pages: list[str]) -> bytes:
    font_name = _resolve_pdf_font()
    styles = getSampleStyleSheet()
    style = styles["Normal"]
    style.fontName = font_name
    style.fontSize = 11
    style.leading = 16

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    story: list = []

    for index, page_text in enumerate(translated_pages):
        for line in page_text.split("\n"):
            if line.strip():
                story.append(Paragraph(escape(line), style))
                story.append(Spacer(1, 6))
        if index < len(translated_pages) - 1:
            story.append(PageBreak())

    doc.build(story)
    return buffer.getvalue()


def generate_txt(text: str) -> bytes:
    return text.encode("utf-8")
