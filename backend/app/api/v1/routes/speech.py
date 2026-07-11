"""Speech endpoints: transcribe (STT only), translate (full STT->NMT->TTS pipeline),
and synthesize (TTS only).

Uploaded audio is written to a temp file (Whisper/ffmpeg need a real file path
for arbitrary formats) and removed again once transcription finishes.
"""

import base64
import logging
import time
from pathlib import Path

from fastapi import APIRouter, Form, HTTPException, UploadFile, status
from starlette.concurrency import run_in_threadpool

from app.api.v1.routes.translation import raise_translation_http_error
from app.api.v1.upload_utils import save_upload_to_temp
from app.speech.exceptions import SpeechEngineError, STTModelLoadError, TTSModelLoadError, UnsupportedTTSLanguageError
from app.speech.pipeline import run_speech_translation
from app.speech.schemas import SpeechTranslationResponse, SynthesisResponse, TranscriptionResponse
from app.speech.stt_service import transcribe_audio
from app.speech.tts_service import synthesize_speech
from app.translation.exceptions import TranslationEngineError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/speech", tags=["Speech"])

_MAX_UPLOAD_BYTES = 25 * 1024 * 1024


async def _save_upload_to_temp(upload: UploadFile) -> Path:
    return await save_upload_to_temp(upload, default_suffix=".wav", max_bytes=_MAX_UPLOAD_BYTES, kind="Audio")


def raise_speech_http_error(exc: SpeechEngineError):
    if isinstance(exc, (STTModelLoadError, TTSModelLoadError)):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    if isinstance(exc, UnsupportedTTSLanguageError):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.post("/transcribe", response_model=TranscriptionResponse, summary="Transcribe speech to text (Whisper)")
async def post_transcribe(file: UploadFile) -> TranscriptionResponse:
    tmp_path = await _save_upload_to_temp(file)
    started_at = time.perf_counter()
    try:
        text, detected_language, duration_seconds = await run_in_threadpool(transcribe_audio, str(tmp_path))
    except SpeechEngineError as exc:
        raise_speech_http_error(exc)
    finally:
        tmp_path.unlink(missing_ok=True)

    processing_time_ms = round((time.perf_counter() - started_at) * 1000)
    return TranscriptionResponse(
        text=text,
        whisper_detected_language=detected_language,
        duration_seconds=duration_seconds,
        processing_time_ms=processing_time_ms,
    )


@router.post("/translate", response_model=SpeechTranslationResponse, summary="Full speech translation pipeline")
async def post_speech_translate(
    file: UploadFile,
    source_language: str = Form(...),
    target_language: str = Form(...),
) -> SpeechTranslationResponse:
    tmp_path = await _save_upload_to_temp(file)
    try:
        result = await run_in_threadpool(run_speech_translation, str(tmp_path), source_language, target_language)
    except SpeechEngineError as exc:
        raise_speech_http_error(exc)
    except TranslationEngineError as exc:
        raise_translation_http_error(exc)
    finally:
        tmp_path.unlink(missing_ok=True)

    return SpeechTranslationResponse(
        success=True,
        transcribed_text=result.transcribed_text,
        source_language=result.source_language,
        target_language=result.target_language,
        translated_text=result.translated_text,
        whisper_detected_language=result.whisper_detected_language,
        audio_base64=base64.b64encode(result.audio_bytes).decode("ascii"),
        processing_time_ms=result.processing_time_ms,
    )


@router.post("/synthesize", response_model=SynthesisResponse, summary="Text-to-speech only")
async def post_synthesize(text: str = Form(...), language: str = Form(...)) -> SynthesisResponse:
    started_at = time.perf_counter()
    try:
        audio_bytes, _sample_rate = await run_in_threadpool(synthesize_speech, text, language)
    except SpeechEngineError as exc:
        raise_speech_http_error(exc)

    processing_time_ms = round((time.perf_counter() - started_at) * 1000)
    return SynthesisResponse(
        success=True,
        audio_base64=base64.b64encode(audio_bytes).decode("ascii"),
        processing_time_ms=processing_time_ms,
    )
