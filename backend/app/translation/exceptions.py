"""Custom exceptions for the translation engine.

Kept distinct from FastAPI/HTTPException so the translation module has no
dependency on the web framework — the API layer is responsible for mapping
these to HTTP status codes.
"""


class TranslationEngineError(Exception):
    """Base class for all translation-engine errors."""


class UnsupportedLanguageError(TranslationEngineError):
    def __init__(self, language_code: str):
        self.language_code = language_code
        super().__init__(f"Language '{language_code}' is not supported by IndicBridge.")


class ModelLoadError(TranslationEngineError):
    def __init__(self, direction: str, reason: str):
        self.direction = direction
        self.reason = reason
        super().__init__(f"Failed to load translation model for direction '{direction}': {reason}")


class TranslationError(TranslationEngineError):
    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(f"Translation failed: {reason}")


class EmptyTextError(TranslationEngineError):
    def __init__(self):
        super().__init__("Input text must not be empty.")


class TextTooLongError(TranslationEngineError):
    def __init__(self, length: int, max_length: int):
        self.length = length
        self.max_length = max_length
        super().__init__(f"Input text has {length} characters, exceeding the maximum of {max_length}.")
