"""Core translation service.

Validates languages, applies the translation cache, and delegates actual
model inference to the pipeline in inference.py. This is the single entry
point the API layer talks to.
"""

import logging
import time
from datetime import datetime, timezone
from threading import Lock

from app.analytics.tracker import get_analytics_tracker
from app.domain.entities.language import LanguageCode
from app.translation.cache import TranslationCache, get_translation_cache
from app.translation.config import (
    describe_translation_direction,
    get_translation_settings,
    resolve_model_direction,
)
from app.translation.detector import detect_language
from app.translation.exceptions import EmptyTextError, UnsupportedLanguageError
from app.translation.inference import run_batch_inference, run_inference
from app.translation.utils import chunk_text, clean_sentence, validate_length, validate_non_empty

logger = logging.getLogger(__name__)

_SUPPORTED_CODES = {code.value for code in LanguageCode}

_IDENTITY_MODEL_NAME = "identity"
_INDICTRANS2_MODEL_NAME = "IndicTrans2"

AUTO_LANGUAGE = "auto"


def _utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


class TranslationResult:
    __slots__ = (
        "translated_text",
        "processing_time",
        "model_name",
        "cached",
        "source_language",
        "detected_language",
        "direction_label",
        "timestamp",
    )

    def __init__(
        self,
        translated_text: str,
        processing_time: float,
        model_name: str,
        cached: bool,
        source_language: str,
        direction_label: str,
        detected_language: str | None = None,
    ):
        self.translated_text = translated_text
        self.processing_time = processing_time
        self.model_name = model_name
        self.cached = cached
        self.source_language = source_language
        self.detected_language = detected_language
        self.direction_label = direction_label
        self.timestamp = _utc_timestamp()


class BatchTranslationResult:
    __slots__ = ("translated_texts", "processing_time", "model_name", "source_language", "direction_label", "timestamp")

    def __init__(
        self,
        translated_texts: list[str],
        processing_time: float,
        model_name: str,
        source_language: str,
        direction_label: str,
    ):
        self.translated_texts = translated_texts
        self.processing_time = processing_time
        self.model_name = model_name
        self.source_language = source_language
        self.direction_label = direction_label
        self.timestamp = _utc_timestamp()


class TranslationService:
    def __init__(self, cache: TranslationCache | None = None):
        settings = get_translation_settings()
        self._max_text_length = settings.max_input_chars
        self._chunk_max_chars = settings.chunk_max_chars
        # NOTE: must be `is None`, not `cache or ...` — TranslationCache
        # defines __len__, so an explicitly-passed *empty* cache is falsy
        # and `or` would silently fall through to the global singleton,
        # defeating dependency injection (this bit real tests: two "fresh"
        # per-test caches turned out to be the same shared singleton).
        self._cache = cache if cache is not None else get_translation_cache()

    def validate_languages(self, source_lang: str, target_lang: str) -> None:
        if source_lang != AUTO_LANGUAGE and source_lang not in _SUPPORTED_CODES:
            raise UnsupportedLanguageError(source_lang)
        if target_lang not in _SUPPORTED_CODES:
            raise UnsupportedLanguageError(target_lang)

    def resolve_source_language(self, source_lang: str, text: str) -> tuple[str, str | None]:
        """Resolve 'auto' to a concrete language code via detection.

        Returns (resolved_source_lang, detected_language_or_None). The second
        element is only non-None when detection actually ran, so callers can
        tell apart "the caller specified bn" from "we detected bn".
        """
        if source_lang != AUTO_LANGUAGE:
            return source_lang, None

        detected_lang, confidence = detect_language(text)
        logger.info(
            "Auto-detected source language",
            extra={"detected_language": detected_lang, "confidence": round(confidence, 4)},
        )
        return detected_lang, detected_lang

    def translate(self, text: str, source_lang: str, target_lang: str) -> TranslationResult:
        self.validate_languages(source_lang, target_lang)
        validate_non_empty(text)
        cleaned_text = clean_sentence(text)
        validate_length(cleaned_text, self._max_text_length)

        resolved_source, detected_language = self.resolve_source_language(source_lang, cleaned_text)
        direction_label = describe_translation_direction(resolved_source, target_lang)

        if resolved_source == target_lang:
            return TranslationResult(
                cleaned_text, 0.0, _IDENTITY_MODEL_NAME, cached=False,
                source_language=resolved_source, direction_label=direction_label, detected_language=detected_language,
            )

        cached_translation = self._cache.get(resolved_source, target_lang, cleaned_text)
        if cached_translation is not None:
            logger.info("Cache hit", extra={"source_language": resolved_source, "target_language": target_lang})
            get_analytics_tracker().record_translation(resolved_source, target_lang, 0.0, cache_hit=True)
            return TranslationResult(
                cached_translation, 0.0, _INDICTRANS2_MODEL_NAME, cached=True,
                source_language=resolved_source, direction_label=direction_label, detected_language=detected_language,
            )

        direction = resolve_model_direction(resolved_source, target_lang)
        started_at = time.perf_counter()

        if len(cleaned_text) > self._chunk_max_chars:
            chunks = chunk_text(cleaned_text, self._chunk_max_chars)
            translated_chunks = run_batch_inference(chunks, resolved_source, target_lang, direction)
            translated_text = " ".join(translated_chunks)
        else:
            translated_text = run_inference(cleaned_text, resolved_source, target_lang, direction)

        elapsed = time.perf_counter() - started_at

        self._cache.set(resolved_source, target_lang, cleaned_text, translated_text)
        logger.info(
            "Translation completed",
            extra={
                "source_language": resolved_source,
                "target_language": target_lang,
                "chars": len(cleaned_text),
                "latency_ms": round(elapsed * 1000, 1),
                "cache_hit": False,
            },
        )
        get_analytics_tracker().record_translation(resolved_source, target_lang, elapsed * 1000, cache_hit=False)

        return TranslationResult(
            translated_text, elapsed, _INDICTRANS2_MODEL_NAME, cached=False,
            source_language=resolved_source, direction_label=direction_label, detected_language=detected_language,
        )

    def translate_batch(self, texts: list[str], source_lang: str, target_lang: str) -> BatchTranslationResult:
        self.validate_languages(source_lang, target_lang)
        if not texts:
            raise EmptyTextError()

        cleaned_texts: list[str] = []
        for text in texts:
            validate_non_empty(text)
            cleaned = clean_sentence(text)
            validate_length(cleaned, self._max_text_length)
            cleaned_texts.append(cleaned)

        # Batch requests resolve 'auto' once, from the first text, rather than
        # per-item — mixed-language batches are not a supported use case.
        resolved_source, _ = self.resolve_source_language(source_lang, cleaned_texts[0])
        direction_label = describe_translation_direction(resolved_source, target_lang)

        if resolved_source == target_lang:
            return BatchTranslationResult(
                cleaned_texts, 0.0, _IDENTITY_MODEL_NAME, source_language=resolved_source, direction_label=direction_label
            )

        direction = resolve_model_direction(resolved_source, target_lang)

        # Chunk any text over the safe length so long paragraphs (a document
        # page, a long DOCX paragraph) aren't silently truncated by the
        # model's max sequence length — same reasoning as translate().
        chunk_lists = [
            chunk_text(text, self._chunk_max_chars) if len(text) > self._chunk_max_chars else [text]
            for text in cleaned_texts
        ]
        flattened_chunks = [chunk for chunks in chunk_lists for chunk in chunks]

        started_at = time.perf_counter()
        translated_chunks = run_batch_inference(flattened_chunks, resolved_source, target_lang, direction)
        elapsed = time.perf_counter() - started_at

        translated_texts: list[str] = []
        cursor = 0
        for chunks in chunk_lists:
            count = len(chunks)
            translated_texts.append(" ".join(translated_chunks[cursor : cursor + count]))
            cursor += count

        for original, translated in zip(cleaned_texts, translated_texts):
            self._cache.set(resolved_source, target_lang, original, translated)

        logger.info(
            "Batch translation completed",
            extra={
                "source_language": resolved_source,
                "target_language": target_lang,
                "batch_size": len(cleaned_texts),
                "latency_ms": round(elapsed * 1000, 1),
            },
        )
        average_item_latency_ms = (elapsed * 1000) / len(cleaned_texts)
        tracker = get_analytics_tracker()
        for _ in cleaned_texts:
            tracker.record_translation(resolved_source, target_lang, average_item_latency_ms, cache_hit=False)

        return BatchTranslationResult(
            translated_texts, elapsed, _INDICTRANS2_MODEL_NAME, source_language=resolved_source, direction_label=direction_label
        )


_service_instance: TranslationService | None = None
_instance_lock = Lock()


def get_translation_service() -> TranslationService:
    global _service_instance
    if _service_instance is None:
        with _instance_lock:
            if _service_instance is None:
                _service_instance = TranslationService()
    return _service_instance
