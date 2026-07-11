"""Automatic language detection, restricted to the languages IndicBridge supports.

Uses py3langid (a pure-Python, pre-trained language identifier) constrained
to our 11 supported languages, both to avoid guessing a language we can't
translate and to make the probability distribution meaningful.
"""

from py3langid.langid import MODEL_FILE, LanguageIdentifier

from app.domain.entities.language import LanguageCode
from app.translation.utils import clean_sentence, validate_non_empty

_SUPPORTED_CODES = [code.value for code in LanguageCode]

# norm_probs=True renormalizes the score distribution over just the
# restricted language set, so the returned confidence is a real probability.
_identifier = LanguageIdentifier.from_pickled_model(MODEL_FILE, norm_probs=True)
_identifier.set_languages(_SUPPORTED_CODES)


def detect_language(text: str) -> tuple[str, float]:
    """Return (language_code, confidence) for the given text."""
    cleaned = clean_sentence(text)
    validate_non_empty(cleaned)

    language_code, probability = _identifier.classify(cleaned)
    return language_code, float(probability)
