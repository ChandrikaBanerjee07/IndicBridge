"""Shared text utilities: normalization, cleaning, and validation.

These run before any language-specific (IndicProcessor) preprocessing and
apply uniformly regardless of script or language.
"""

import re
import unicodedata

from app.translation.exceptions import EmptyTextError, TextTooLongError

_WHITESPACE_RE = re.compile(r"\s+")


def normalize_unicode(text: str) -> str:
    """Normalize to NFC so visually-identical strings compare/tokenize consistently."""
    return unicodedata.normalize("NFC", text)


def clean_sentence(text: str) -> str:
    """Collapse repeated whitespace/newlines and trim the ends."""
    return _WHITESPACE_RE.sub(" ", normalize_unicode(text)).strip()


def validate_non_empty(text: str) -> None:
    if not text or not text.strip():
        raise EmptyTextError()


def validate_length(text: str, max_length: int) -> None:
    if len(text) > max_length:
        raise TextTooLongError(length=len(text), max_length=max_length)


# Sentence terminators across the scripts IndicBridge supports: Western
# ./!/?, Devanagari/Bengali/etc. danda (।) and double danda (॥).
_SENTENCE_BOUNDARY_RE = re.compile(r"(?<=[.!?।॥])\s+")


def chunk_text(text: str, max_chars: int) -> list[str]:
    """Split long text into sentence-boundary-aligned chunks no longer than max_chars.

    Keeps chunks under the model's effective context window instead of
    silently truncating (or degrading quality on) very long inputs. Sentences
    are packed greedily so short inputs stay a single chunk; a single
    sentence longer than max_chars is hard-split as a last resort.
    """
    if len(text) <= max_chars:
        return [text]

    sentences = [s for s in _SENTENCE_BOUNDARY_RE.split(text) if s]

    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        candidate = f"{current} {sentence}".strip() if current else sentence
        if len(candidate) <= max_chars:
            current = candidate
            continue

        if current:
            chunks.append(current)
            current = ""

        if len(sentence) <= max_chars:
            current = sentence
        else:
            # A single sentence with no usable punctuation to split on.
            for i in range(0, len(sentence), max_chars):
                chunks.append(sentence[i : i + max_chars])

    if current:
        chunks.append(current)

    return chunks
