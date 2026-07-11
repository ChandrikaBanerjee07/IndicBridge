"""Whisper speech-to-text: thread-safe singleton loader + transcription helper."""

import logging
import threading
import time
from pathlib import Path

import whisper

from app.speech.config import WHISPER_CACHE_ROOT, get_speech_settings
from app.speech.exceptions import AudioTooLongError, STTModelLoadError, UnsupportedAudioFormatError

logger = logging.getLogger(__name__)


class WhisperLoader:
    """Thread-safe singleton that lazily loads the Whisper model once."""

    _instance: "WhisperLoader | None" = None
    _instance_lock = threading.Lock()

    def __new__(cls) -> "WhisperLoader":
        with cls._instance_lock:
            if cls._instance is None:
                instance = super().__new__(cls)
                instance._model = None
                instance._load_lock = threading.Lock()
                cls._instance = instance
            return cls._instance

    def get_model(self):
        if self._model is not None:
            return self._model

        with self._load_lock:
            if self._model is not None:
                return self._model

            settings = get_speech_settings()
            WHISPER_CACHE_ROOT.mkdir(parents=True, exist_ok=True)

            logger.info("Loading Whisper model", extra={"size": settings.whisper_model_size})
            started_at = time.perf_counter()
            try:
                self._model = whisper.load_model(settings.whisper_model_size, download_root=str(WHISPER_CACHE_ROOT))
            except Exception as exc:
                logger.exception("Failed to load Whisper model")
                raise STTModelLoadError(str(exc)) from exc

            load_time_ms = round((time.perf_counter() - started_at) * 1000)
            logger.info("Whisper model loaded", extra={"load_time_ms": load_time_ms})
            return self._model

    def is_loaded(self) -> bool:
        return self._model is not None


def get_whisper_loader() -> WhisperLoader:
    return WhisperLoader()


def transcribe_audio(audio_path: str) -> tuple[str, str | None, float]:
    """Transcribe an audio file. Returns (text, whisper_detected_language, duration_seconds)."""
    try:
        audio = whisper.load_audio(audio_path)
    except Exception as exc:
        raise UnsupportedAudioFormatError(Path(audio_path).name) from exc

    duration_seconds = len(audio) / whisper.audio.SAMPLE_RATE
    max_seconds = get_speech_settings().max_audio_seconds
    if duration_seconds > max_seconds:
        raise AudioTooLongError(duration_seconds, max_seconds)

    model = get_whisper_loader().get_model()
    result = model.transcribe(audio, fp16=False)
    text = result["text"].strip()
    detected_language = result.get("language")

    return text, detected_language, duration_seconds
