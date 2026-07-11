import io

import pytest
from docx import Document

from app.documents.exceptions import UnsupportedDocumentTypeError
from app.documents.pipeline import translate_document


class FakeBatchResult:
    def __init__(self, translated_texts, source_language="en"):
        self.translated_texts = translated_texts
        self.source_language = source_language


class FakeTranslationService:
    def __init__(self, prefix="TR: "):
        self._prefix = prefix

    def translate_batch(self, texts, source_lang, target_lang):
        return FakeBatchResult([f"{self._prefix}{text}" for text in texts])


def _make_docx_bytes(paragraphs: list[str]) -> bytes:
    document = Document()
    for text in paragraphs:
        document.add_paragraph(text)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def test_translate_document_rejects_unsupported_extension():
    with pytest.raises(UnsupportedDocumentTypeError):
        translate_document(b"data", "file.xyz", "en", "hi")


def test_translate_document_txt_roundtrip(monkeypatch):
    monkeypatch.setattr(
        "app.documents.pipeline.get_translation_service", lambda: FakeTranslationService()
    )

    result = translate_document("Hello\nWorld".encode("utf-8"), "notes.txt", "en", "hi")

    assert result.output_format == "txt"
    assert result.paragraph_count == 2
    assert result.document_bytes.decode("utf-8") == "TR: Hello\nTR: World"


def test_translate_document_docx_roundtrip(monkeypatch):
    monkeypatch.setattr(
        "app.documents.pipeline.get_translation_service", lambda: FakeTranslationService()
    )

    data = _make_docx_bytes(["First paragraph.", "Second paragraph."])
    result = translate_document(data, "doc.docx", "en", "hi")

    assert result.output_format == "docx"
    assert result.paragraph_count == 2

    translated_doc = Document(io.BytesIO(result.document_bytes))
    assert translated_doc.paragraphs[0].text == "TR: First paragraph."
    assert translated_doc.paragraphs[1].text == "TR: Second paragraph."
