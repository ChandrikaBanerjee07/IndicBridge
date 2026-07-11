from app.speech.pipeline import run_speech_translation


class FakeTranslationResult:
    def __init__(self):
        self.source_language = "en"
        self.translated_text = "नमस्ते"


class FakeTranslationService:
    def translate(self, text, source_lang, target_lang):
        return FakeTranslationResult()


def test_run_speech_translation_orchestrates_stt_translate_tts(monkeypatch):
    monkeypatch.setattr(
        "app.speech.pipeline.transcribe_audio", lambda path: ("Hello", "en", 1.5)
    )
    monkeypatch.setattr(
        "app.speech.pipeline.get_translation_service", lambda: FakeTranslationService()
    )
    monkeypatch.setattr(
        "app.speech.pipeline.synthesize_speech", lambda text, lang: (b"FAKEWAV", 16000)
    )

    result = run_speech_translation("audio.wav", "en", "hi")

    assert result.transcribed_text == "Hello"
    assert result.source_language == "en"
    assert result.target_language == "hi"
    assert result.translated_text == "नमस्ते"
    assert result.whisper_detected_language == "en"
    assert result.audio_bytes == b"FAKEWAV"
    assert result.sample_rate == 16000
    assert result.processing_time_ms >= 0
