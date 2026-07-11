"""Translation analysis: confidence scoring, alternative candidates, and a
back-translation-based similarity proxy (Module 5).

Honesty notes (read before trusting these numbers for anything important):
- "Confidence" is the model's own length-normalized beam-search
  log-probability for its top output, exponentiated into (0, 1]. It reflects
  how confident IndicTrans2's decoder was in its own choice, not whether the
  translation is actually correct.
- "Alternatives" are the next-best beam-search candidates. IndicTrans2 is not
  instruction-tuned and has no reliable way to control register on request,
  so labeling extra beams as "Formal"/"Informal" would be a fabrication —
  they're presented as "Alternative 1", "Alternative 2", etc. instead.
- "Semantic similarity" translates the output back to the source language and
  compares it to the original with the standard-library difflib
  SequenceMatcher — a real, deterministic string-similarity signal, not a
  learned semantic-embedding distance (which would need a new, sizeable
  dependency this project doesn't otherwise need).
"""

import difflib

from app.translation.config import get_translation_settings, resolve_model_direction
from app.translation.inference import run_inference, run_inference_with_alternatives
from app.translation.translator import TranslationService
from app.translation.utils import clean_sentence, validate_length, validate_non_empty


class TranslationAnalysis:
    __slots__ = (
        "translated_text",
        "alternatives",
        "confidence",
        "back_translation",
        "similarity_score",
        "source_language",
        "target_language",
    )

    def __init__(
        self,
        translated_text: str,
        alternatives: list[str],
        confidence: float,
        back_translation: str,
        similarity_score: float,
        source_language: str,
        target_language: str,
    ):
        self.translated_text = translated_text
        self.alternatives = alternatives
        self.confidence = confidence
        self.back_translation = back_translation
        self.similarity_score = similarity_score
        self.source_language = source_language
        self.target_language = target_language


def analyze_translation(
    text: str, source_lang: str, target_lang: str, num_alternatives: int = 3
) -> TranslationAnalysis:
    settings = get_translation_settings()
    service = TranslationService()
    service.validate_languages(source_lang, target_lang)

    validate_non_empty(text)
    cleaned_text = clean_sentence(text)
    validate_length(cleaned_text, settings.max_input_chars)

    resolved_source, _detected = service.resolve_source_language(source_lang, cleaned_text)

    if resolved_source == target_lang:
        return TranslationAnalysis(
            translated_text=cleaned_text,
            alternatives=[],
            confidence=1.0,
            back_translation=cleaned_text,
            similarity_score=1.0,
            source_language=resolved_source,
            target_language=target_lang,
        )

    direction = resolve_model_direction(resolved_source, target_lang)
    translations, confidence = run_inference_with_alternatives(
        cleaned_text, resolved_source, target_lang, direction, num_alternatives
    )

    primary = translations[0]
    alternatives = translations[1:]

    back_direction = resolve_model_direction(target_lang, resolved_source)
    back_translation = run_inference(primary, target_lang, resolved_source, back_direction)

    similarity_score = difflib.SequenceMatcher(None, cleaned_text.lower(), back_translation.lower()).ratio()

    return TranslationAnalysis(
        translated_text=primary,
        alternatives=alternatives,
        confidence=round(confidence, 4),
        back_translation=back_translation,
        similarity_score=round(similarity_score, 4),
        source_language=resolved_source,
        target_language=target_lang,
    )
