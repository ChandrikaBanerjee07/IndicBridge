"""Vision endpoints: OCR-only and full image-translation pipeline (EasyOCR -> IndicTrans2)."""

import logging
import time
from pathlib import Path

from fastapi import APIRouter, Form, HTTPException, UploadFile, status
from starlette.concurrency import run_in_threadpool

from app.api.v1.routes.translation import raise_translation_http_error
from app.api.v1.upload_utils import save_upload_to_temp
from app.translation.exceptions import TranslationEngineError
from app.vision.config import OCR_SUPPORTED_LANGUAGES
from app.vision.exceptions import NoTextDetectedError, OCRModelLoadError, UnsupportedOCRLanguageError, VisionEngineError
from app.vision.ocr_service import extract_text
from app.vision.pipeline import run_image_translation
from app.vision.schemas import ImageTranslationResponse, OCRResponse, OCRTextBlock

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/vision", tags=["Vision"])

_MAX_UPLOAD_BYTES = 15 * 1024 * 1024


async def _save_upload_to_temp(upload: UploadFile) -> Path:
    return await save_upload_to_temp(upload, default_suffix=".png", max_bytes=_MAX_UPLOAD_BYTES, kind="Image")


def raise_vision_http_error(exc: VisionEngineError):
    if isinstance(exc, OCRModelLoadError):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    if isinstance(exc, UnsupportedOCRLanguageError):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    if isinstance(exc, NoTextDetectedError):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.get("/supported-languages", summary="Languages EasyOCR can read text in")
async def get_ocr_supported_languages() -> list[str]:
    return OCR_SUPPORTED_LANGUAGES


@router.post("/ocr", response_model=OCRResponse, summary="Extract text from an image (OCR only)")
async def post_ocr(file: UploadFile, language: str = Form(...)) -> OCRResponse:
    tmp_path = await _save_upload_to_temp(file)
    started_at = time.perf_counter()
    try:
        full_text, blocks = await run_in_threadpool(extract_text, str(tmp_path), language)
    except VisionEngineError as exc:
        raise_vision_http_error(exc)
    finally:
        tmp_path.unlink(missing_ok=True)

    processing_time_ms = round((time.perf_counter() - started_at) * 1000)
    return OCRResponse(
        full_text=full_text,
        blocks=[OCRTextBlock(text=text, confidence=confidence) for text, confidence in blocks],
        detected_language=language,
        processing_time_ms=processing_time_ms,
    )


@router.post(
    "/translate-image", response_model=ImageTranslationResponse, summary="OCR an image, then translate the text"
)
async def post_translate_image(
    file: UploadFile,
    source_language: str = Form(...),
    target_language: str = Form(...),
) -> ImageTranslationResponse:
    tmp_path = await _save_upload_to_temp(file)
    try:
        result = await run_in_threadpool(run_image_translation, str(tmp_path), source_language, target_language)
    except VisionEngineError as exc:
        raise_vision_http_error(exc)
    except TranslationEngineError as exc:
        raise_translation_http_error(exc)
    finally:
        tmp_path.unlink(missing_ok=True)

    return ImageTranslationResponse(
        success=True,
        extracted_text=result.extracted_text,
        source_language=result.source_language,
        target_language=result.target_language,
        translated_text=result.translated_text,
        ocr_confidence=result.ocr_confidence,
        processing_time_ms=result.processing_time_ms,
    )
