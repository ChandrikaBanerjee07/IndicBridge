"""Translation endpoints: language detection, translation, and warmup.

Domain/business errors raised by the translation module (app.translation.exceptions)
are mapped to HTTP status codes here — the translation module itself has no
knowledge of FastAPI or HTTP.
"""

import logging
import time
from typing import NoReturn

from fastapi import APIRouter, Depends, HTTPException, status
from starlette.concurrency import run_in_threadpool

from app.analytics.tracker import get_analytics_tracker
from app.api.v1.dependencies import get_translation_service
from app.translation.config import ModelDirection
from app.translation.detector import detect_language
from app.translation.exceptions import (
    EmptyTextError,
    ModelLoadError,
    TextTooLongError,
    TranslationEngineError,
    TranslationError,
    UnsupportedLanguageError,
)
from app.translation.analysis import analyze_translation
from app.translation.loader import get_model_loader
from app.translation.schemas import (
    BatchTranslationRequest,
    BatchTranslationResponse,
    LanguageDetectionRequest,
    LanguageDetectionResponse,
    TranslationAnalysisRequest,
    TranslationAnalysisResponse,
    TranslationRequest,
    TranslationResponse,
    WarmupResponse,
)
from app.translation.translator import TranslationService

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Translation"])


def raise_translation_http_error(exc: TranslationEngineError) -> NoReturn:
    """Map a translation-engine error to the appropriate HTTP status code."""
    get_analytics_tracker().record_error()
    if isinstance(exc, UnsupportedLanguageError):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    if isinstance(exc, (EmptyTextError, TextTooLongError)):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    if isinstance(exc, ModelLoadError):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    if isinstance(exc, TranslationError):
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)) from exc
    raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.post(
    "/detect-language",
    response_model=LanguageDetectionResponse,
    summary="Detect the language of a piece of text",
)
async def post_detect_language(payload: LanguageDetectionRequest) -> LanguageDetectionResponse:
    try:
        language_code, confidence = await run_in_threadpool(detect_language, payload.text)
    except TranslationEngineError as exc:
        raise_translation_http_error(exc)

    logger.info(
        "Language detected", extra={"detected_language": language_code, "confidence": round(confidence, 4)}
    )
    return LanguageDetectionResponse(detected_language=language_code, confidence=confidence)


@router.post(
    "/translate",
    response_model=TranslationResponse,
    summary="Translate text between two supported languages",
)
async def post_translate(
    payload: TranslationRequest,
    service: TranslationService = Depends(get_translation_service),
) -> TranslationResponse:
    try:
        result = await run_in_threadpool(
            service.translate, payload.text, payload.source_language, payload.target_language
        )
    except TranslationEngineError as exc:
        raise_translation_http_error(exc)

    return TranslationResponse(
        success=True,
        source_language=result.source_language,
        target_language=payload.target_language,
        original_text=payload.text,
        translated_text=result.translated_text,
        model=result.model_name,
        translation_direction=result.direction_label,
        processing_time_ms=round(result.processing_time * 1000),
        cache_hit=result.cached,
        timestamp=result.timestamp,
        detected_language=result.detected_language,
    )


@router.post(
    "/translate/batch",
    response_model=BatchTranslationResponse,
    summary="Translate a batch of texts in one request",
)
async def post_translate_batch(
    payload: BatchTranslationRequest,
    service: TranslationService = Depends(get_translation_service),
) -> BatchTranslationResponse:
    try:
        result = await run_in_threadpool(
            service.translate_batch, payload.texts, payload.source_language, payload.target_language
        )
    except TranslationEngineError as exc:
        raise_translation_http_error(exc)

    return BatchTranslationResponse(
        success=True,
        source_language=result.source_language,
        target_language=payload.target_language,
        original_texts=payload.texts,
        translations=result.translated_texts,
        model=result.model_name,
        translation_direction=result.direction_label,
        processing_time_ms=round(result.processing_time * 1000),
        timestamp=result.timestamp,
    )


@router.post(
    "/translate/analyze",
    response_model=TranslationAnalysisResponse,
    summary="Translate with confidence score, alternative candidates, and back-translation similarity",
)
async def post_translate_analyze(payload: TranslationAnalysisRequest) -> TranslationAnalysisResponse:
    try:
        analysis = await run_in_threadpool(
            analyze_translation, payload.text, payload.source_language, payload.target_language, payload.num_alternatives
        )
    except TranslationEngineError as exc:
        raise_translation_http_error(exc)

    return TranslationAnalysisResponse(
        success=True,
        source_language=analysis.source_language,
        target_language=analysis.target_language,
        translated_text=analysis.translated_text,
        alternatives=analysis.alternatives,
        confidence=analysis.confidence,
        back_translation=analysis.back_translation,
        similarity_score=analysis.similarity_score,
    )


@router.post(
    "/warmup",
    response_model=WarmupResponse,
    summary="Preload all three IndicTrans2 models into memory",
)
async def post_warmup() -> WarmupResponse:
    loader = get_model_loader()
    already_loaded = [d.value for d in ModelDirection if loader.is_loaded(d)]

    started_at = time.perf_counter()
    newly_loaded: list[str] = []
    for direction in ModelDirection:
        if loader.is_loaded(direction):
            continue
        try:
            await run_in_threadpool(loader.get, direction)
        except ModelLoadError as exc:
            raise_translation_http_error(exc)
        newly_loaded.append(direction.value)
    elapsed_ms = round((time.perf_counter() - started_at) * 1000)

    logger.info(
        "Warmup completed",
        extra={"already_loaded": already_loaded, "newly_loaded": newly_loaded, "total_time_ms": elapsed_ms},
    )

    return WarmupResponse(
        success=True,
        directions_loaded=[d.value for d in ModelDirection],
        already_loaded=already_loaded,
        newly_loaded=newly_loaded,
        total_time_ms=elapsed_ms,
    )
