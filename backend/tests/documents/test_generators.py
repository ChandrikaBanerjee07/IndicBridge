import io

from docx import Document
from pypdf import PdfReader

from app.documents.generators import apply_docx_translations, generate_pdf, generate_txt


def test_generate_txt_encodes_utf8():
    result = generate_txt("नमस्ते")
    assert result.decode("utf-8") == "नमस्ते"


def test_apply_docx_translations_preserves_paragraph_style():
    document = Document()
    document.add_heading("Original Title", level=1)
    document.add_paragraph("Original body text.")

    translated_bytes = apply_docx_translations(document, ["Translated Title", "Translated body text."])

    result_doc = Document(io.BytesIO(translated_bytes))
    assert result_doc.paragraphs[0].text == "Translated Title"
    assert result_doc.paragraphs[0].style.name == "Heading 1"
    assert result_doc.paragraphs[1].text == "Translated body text."
    assert result_doc.paragraphs[1].style.name == "Normal"


def test_generate_pdf_produces_readable_text():
    pdf_bytes = generate_pdf(["Hello there.", "Second page."])
    reader = PdfReader(io.BytesIO(pdf_bytes))
    assert len(reader.pages) >= 1
    extracted = reader.pages[0].extract_text()
    assert "Hello there." in extracted


def test_generate_pdf_renders_indic_scripts():
    pdf_bytes = generate_pdf(["नमस्ते, आप कैसे हैं?"])
    reader = PdfReader(io.BytesIO(pdf_bytes))
    extracted = reader.pages[0].extract_text()
    assert "नमस्ते" in extracted
