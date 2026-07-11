"""End-to-end document translation pipeline: extract -> translate -> regenerate."""

import time
from pathlib import Path

from app.documents.config import MAX_DOCUMENT_CHARS, SUPPORTED_EXTENSIONS
from app.documents.exceptions import DocumentTooLargeError, NoTextExtractedError, UnsupportedDocumentTypeError
from app.documents.extractors import extract_docx_paragraphs, extract_pdf_pages, extract_txt, load_docx
from app.documents.generators import apply_docx_translations, generate_pdf, generate_txt
from app.translation.translator import get_translation_service


class DocumentTranslationResult:
    __slots__ = (
        "document_bytes",
        "output_format",
        "source_language",
        "target_language",
        "paragraph_count",
        "character_count",
        "processing_time_ms",
    )

    def __init__(
        self,
        document_bytes: bytes,
        output_format: str,
        source_language: str,
        target_language: str,
        paragraph_count: int,
        character_count: int,
        processing_time_ms: int,
    ):
        self.document_bytes = document_bytes
        self.output_format = output_format
        self.source_language = source_language
        self.target_language = target_language
        self.paragraph_count = paragraph_count
        self.character_count = character_count
        self.processing_time_ms = processing_time_ms


def _translate_units(units: list[str], source_language: str, target_language: str):
    """Batch-translates only the non-empty units, preserving blank-line positions."""
    non_empty_indices = [i for i, unit in enumerate(units) if unit.strip()]
    non_empty_units = [units[i] for i in non_empty_indices]
    if not non_empty_units:
        raise NoTextExtractedError()

    translation_service = get_translation_service()
    result = translation_service.translate_batch(non_empty_units, source_language, target_language)

    translated_units = list(units)
    for index, translated in zip(non_empty_indices, result.translated_texts):
        translated_units[index] = translated

    return translated_units, len(non_empty_units), result.source_language


def translate_document(
    file_bytes: bytes, filename: str, source_language: str, target_language: str
) -> DocumentTranslationResult:
    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise UnsupportedDocumentTypeError(extension)

    started_at = time.perf_counter()

    if extension == ".txt":
        text = extract_txt(file_bytes)
        char_count = len(text)
        if char_count > MAX_DOCUMENT_CHARS:
            raise DocumentTooLargeError(char_count, MAX_DOCUMENT_CHARS)

        lines = text.split("\n")
        translated_lines, unit_count, resolved_source = _translate_units(lines, source_language, target_language)
        document_bytes = generate_txt("\n".join(translated_lines))

    elif extension == ".docx":
        document = load_docx(file_bytes)
        paragraphs = extract_docx_paragraphs(document)
        char_count = sum(len(p) for p in paragraphs)
        if char_count > MAX_DOCUMENT_CHARS:
            raise DocumentTooLargeError(char_count, MAX_DOCUMENT_CHARS)

        translated_paragraphs, unit_count, resolved_source = _translate_units(
            paragraphs, source_language, target_language
        )
        document_bytes = apply_docx_translations(document, translated_paragraphs)

    else:  # .pdf
        pages = extract_pdf_pages(file_bytes)
        char_count = sum(len(p) for p in pages)
        if char_count > MAX_DOCUMENT_CHARS:
            raise DocumentTooLargeError(char_count, MAX_DOCUMENT_CHARS)

        translated_pages, unit_count, resolved_source = _translate_units(pages, source_language, target_language)
        document_bytes = generate_pdf(translated_pages)

    processing_time_ms = round((time.perf_counter() - started_at) * 1000)

    return DocumentTranslationResult(
        document_bytes=document_bytes,
        output_format=extension.lstrip("."),
        source_language=resolved_source,
        target_language=target_language,
        paragraph_count=unit_count,
        character_count=char_count,
        processing_time_ms=processing_time_ms,
    )
