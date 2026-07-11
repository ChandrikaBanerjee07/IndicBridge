from app.benchmark.compare import run_translation_comparison


class FakeTranslationResult:
    def __init__(self):
        self.translated_text = "आप कैसे हैं?"


class FakeTranslationService:
    def translate(self, text, source_lang, target_lang):
        return FakeTranslationResult()


def test_comparison_reports_google_unavailable_without_api_key(monkeypatch):
    monkeypatch.setattr("app.benchmark.compare.get_translation_service", lambda: FakeTranslationService())

    result = run_translation_comparison("How are you?", "en", "hi")

    assert result["results"][0]["engine"] == "IndicTrans2"
    assert result["results"][0]["available"] is True
    assert result["results"][0]["translated_text"] == "आप कैसे हैं?"

    google_result = result["results"][1]
    assert google_result["engine"] == "Google Translate"
    assert google_result["available"] is False
    assert "not configured" in google_result["error"]
