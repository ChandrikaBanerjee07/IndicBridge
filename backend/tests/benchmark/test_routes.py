from fastapi.testclient import TestClient

from app.main import create_app


class FakeTranslationResult:
    def __init__(self):
        self.translated_text = "आप कैसे हैं?"


class FakeTranslationService:
    def translate(self, text, source_lang, target_lang):
        return FakeTranslationResult()


def test_compare_endpoint_returns_indictrans2_and_unavailable_google(monkeypatch):
    monkeypatch.setattr("app.benchmark.compare.get_translation_service", lambda: FakeTranslationService())

    with TestClient(create_app()) as client:
        response = client.post(
            "/api/v1/benchmark/compare",
            json={"text": "How are you?", "source_language": "en", "target_language": "hi"},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["results"][0]["engine"] == "IndicTrans2"
    assert body["results"][0]["available"] is True
    assert body["results"][1]["available"] is False


def test_performance_endpoint_returns_benchmark_shape(monkeypatch):
    monkeypatch.setattr("app.benchmark.performance.run_inference", lambda text, s, t, d: f"[{text}]")

    with TestClient(create_app()) as client:
        response = client.post("/api/v1/benchmark/performance")

    assert response.status_code == 200
    body = response.json()
    assert "samples" in body
    assert body["device"] in {"cpu", "cuda"}
