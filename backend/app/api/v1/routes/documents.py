"""Document translation endpoints: upload a PDF/DOCX/TXT, get a translated one back."""

import base64
import logging

from fastapi import APIRouter, Form, HTTPException, UploadFile, status
from starlette.concurrency import run_in_threadpool

from app.api.v1.routes.translation import raise_translation_http_error
from app.documents.exceptions import (
    DocumentEngineError,
    DocumentTooLargeError,
    NoTextExtractedError,
    UnsupportedDocumentTypeError,
)
from app.documents.pipeline import translate_document
from app.documents.schemas import DocumentTranslationResponse
from app.translation.exceptions import TranslationEngineError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["Documents"])

_MAX_UPLOAD_BYTES = 15 * 1024 * 1024


def raise_document_http_error(exc: DocumentEngineError):
    if isinstance(exc, UnsupportedDocumentTypeError):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    if isinstance(exc, (NoTextExtractedError, DocumentTooLargeError)):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.post(
    "/translate", response_model=DocumentTranslationResponse, summary="Translate a PDF, DOCX, or TXT document"
)
async def post_translate_document(
    file: UploadFile,
    source_language: str = Form(...),
    target_language: str = Form(...),
) -> DocumentTranslationResponse:
    data = await file.read()
    if len(data) > _MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="Document too large (max 15MB)."
        )

    filename = file.filename or "document.txt"
    try:
        result = await run_in_threadpool(translate_document, data, filename, source_language, target_language)
    except DocumentEngineError as exc:
        raise_document_http_error(exc)
    except TranslationEngineError as exc:
        raise_translation_http_error(exc)

    return DocumentTranslationResponse(
        success=True,
        source_language=result.source_language,
        target_language=result.target_language,
        original_filename=filename,
        output_format=result.output_format,
        paragraph_count=result.paragraph_count,
        character_count=result.character_count,
        processing_time_ms=result.processing_time_ms,
        document_base64=base64.b64encode(result.document_bytes).decode("ascii"),
    )
