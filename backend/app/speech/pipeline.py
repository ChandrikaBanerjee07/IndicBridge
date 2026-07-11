"""End-to-end speech translation pipeline: Whisper STT -> IndicTrans2 -> MMS-TTS."""

import time

from app.speech.stt_service import transcribe_audio
from app.speech.tts_service import synthesize_speech
from app.translation.translator import get_translation_service


class SpeechTranslationResult:
    __slots__ = (
        "transcribed_text",
        "source_language",
        "target_language",
        "translated_text",
        "whisper_detected_language",
        "audio_bytes",
        "sample_rate",
        "processing_time_ms",
    )

    def __init__(
        self,
        transcribed_text: str,
        source_language: str,
        target_language: str,
        translated_text: str,
        whisper_detected_language: str | None,
        audio_bytes: bytes,
        sample_rate: int,
        processing_time_ms: int,
    ):
        self.transcribed_text = transcribed_text
        self.source_language = source_language
        self.target_language = target_language
        self.translated_text = translated_text
        self.whisper_detected_language = whisper_detected_language
        self.audio_bytes = audio_bytes
        self.sample_rate = sample_rate
        self.processing_time_ms = processing_time_ms


def run_speech_translation(audio_path: str, source_language: str, target_language: str) -> SpeechTranslationResult:
    """Transcribe `audio_path`, translate the text, and synthesize the result as speech.

    `source_language` may be "auto" — the same text-based auto-detection used
    by the text translator runs on the Whisper transcript. Whisper's own
    (acoustic) language guess is still returned as a diagnostic field.
    """
    started_at = time.perf_counter()

    transcribed_text, whisper_detected_language, _duration_seconds = transcribe_audio(audio_path)

    translation_service = get_translation_service()
    translation_result = translation_service.translate(transcribed_text, source_language, target_language)

    audio_bytes, sample_rate = synthesize_speech(translation_result.translated_text, target_language)

    processing_time_ms = round((time.perf_counter() - started_at) * 1000)

    return SpeechTranslationResult(
        transcribed_text=transcribed_text,
        source_language=translation_result.source_language,
        target_language=target_language,
        translated_text=translation_result.translated_text,
        whisper_detected_language=whisper_detected_language,
        audio_bytes=audio_bytes,
        sample_rate=sample_rate,
        processing_time_ms=processing_time_ms,
    )
