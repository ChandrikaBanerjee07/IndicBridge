from app.translation.analysis import analyze_translation


def test_analyze_translation_identity_when_languages_match():
    analysis = analyze_translation("Hello there", "en", "en")
    assert analysis.translated_text == "Hello there"
    assert analysis.confidence == 1.0
    assert analysis.similarity_score == 1.0
    assert analysis.alternatives == []


def test_analyze_translation_reports_confidence_alternatives_and_similarity(monkeypatch):
    monkeypatch.setattr(
        "app.translation.analysis.run_inference_with_alternatives",
        lambda text, s, t, d, n: (["Primary", "Alt one", "Alt two"], 0.87),
    )
    monkeypatch.setattr(
        "app.translation.analysis.run_inference",
        lambda text, s, t, d: "Back to original",
    )

    analysis = analyze_translation("Original text", "en", "hi", num_alternatives=3)

    assert analysis.translated_text == "Primary"
    assert analysis.alternatives == ["Alt one", "Alt two"]
    assert analysis.confidence == 0.87
    assert analysis.back_translation == "Back to original"
    assert 0.0 <= analysis.similarity_score <= 1.0
    assert analysis.source_language == "en"
    assert analysis.target_language == "hi"
