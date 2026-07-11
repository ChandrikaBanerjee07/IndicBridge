"""End-to-end image translation pipeline: EasyOCR -> IndicTrans2."""

import time

from app.translation.translator import get_translation_service
from app.vision.ocr_service import extract_text


class ImageTranslationResult:
    __slots__ = (
        "extracted_text",
        "source_language",
        "target_language",
        "translated_text",
        "ocr_confidence",
        "processing_time_ms",
    )

    def __init__(
        self,
        extracted_text: str,
        source_language: str,
        target_language: str,
        translated_text: str,
        ocr_confidence: float,
        processing_time_ms: int,
    ):
        self.extracted_text = extracted_text
        self.source_language = source_language
        self.target_language = target_language
        self.translated_text = translated_text
        self.ocr_confidence = ocr_confidence
        self.processing_time_ms = processing_time_ms


def run_image_translation(image_path: str, source_language: str, target_language: str) -> ImageTranslationResult:
    started_at = time.perf_counter()

    full_text, blocks = extract_text(image_path, source_language)
    ocr_confidence = sum(conf for _text, conf in blocks) / len(blocks) if blocks else 0.0

    translation_service = get_translation_service()
    translation_result = translation_service.translate(full_text, source_language, target_language)

    processing_time_ms = round((time.perf_counter() - started_at) * 1000)

    return ImageTranslationResult(
        extracted_text=full_text,
        source_language=translation_result.source_language,
        target_language=target_language,
        translated_text=translation_result.translated_text,
        ocr_confidence=round(ocr_confidence, 4),
        processing_time_ms=processing_time_ms,
    )
