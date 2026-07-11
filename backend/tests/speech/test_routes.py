import base64
import io

from fastapi.testclient import TestClient

from app.main import create_app
from app.speech.exceptions import UnsupportedTTSLanguageError


class FakeSpeechTranslationResult:
    def __init__(self):
        self.transcribed_text = "Hello there"
        self.source_language = "en"
        self.target_language = "hi"
        self.translated_text = "नमस्ते"
        self.whisper_detected_language = "en"
        self.audio_bytes = b"RIFF...fake-wav-bytes"
        self.sample_rate = 16000
        self.processing_time_ms = 123


def test_transcribe_endpoint_returns_text(monkeypatch):
    monkeypatch.setattr(
        "app.api.v1.routes.speech.transcribe_audio", lambda path: ("Hello there", "en", 2.5)
    )

    with TestClient(create_app()) as client:
        response = client.post(
            "/api/v1/speech/transcribe",
            files={"file": ("clip.wav", io.BytesIO(b"fake-audio-bytes"), "audio/wav")},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["text"] == "Hello there"
    assert body["whisper_detected_language"] == "en"


def test_speech_translate_endpoint_returns_audio_base64(monkeypatch):
    monkeypatch.setattr(
        "app.api.v1.routes.speech.run_speech_translation", lambda path, s, t: FakeSpeechTranslationResult()
    )

    with TestClient(create_app()) as client:
        response = client.post(
            "/api/v1/speech/translate",
            files={"file": ("clip.wav", io.BytesIO(b"fake-audio-bytes"), "audio/wav")},
            data={"source_language": "en", "target_language": "hi"},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["translated_text"] == "नमस्ते"
    assert base64.b64decode(body["audio_base64"]) == b"RIFF...fake-wav-bytes"


def test_synthesize_endpoint_returns_audio_base64(monkeypatch):
    monkeypatch.setattr(
        "app.api.v1.routes.speech.synthesize_speech", lambda text, lang: (b"synth-wav-bytes", 16000)
    )

    with TestClient(create_app()) as client:
        response = client.post(
            "/api/v1/speech/synthesize", data={"text": "Hello", "language": "hi"}
        )

    assert response.status_code == 200
    body = response.json()
    assert base64.b64decode(body["audio_base64"]) == b"synth-wav-bytes"


def test_synthesize_endpoint_maps_unsupported_language_to_400(monkeypatch):
    def _raise(text, lang):
        raise UnsupportedTTSLanguageError(lang)

    monkeypatch.setattr("app.api.v1.routes.speech.synthesize_speech", _raise)

    with TestClient(create_app()) as client:
        response = client.post(
            "/api/v1/speech/synthesize", data={"text": "Hello", "language": "xx"}
        )

    assert response.status_code == 400
