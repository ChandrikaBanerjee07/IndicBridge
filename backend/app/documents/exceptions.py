"""Custom exceptions for the document translation module."""


class DocumentEngineError(Exception):
    """Base class for all document-engine errors."""


class UnsupportedDocumentTypeError(DocumentEngineError):
    def __init__(self, extension: str):
        self.extension = extension
        super().__init__(f"Unsupported document type '{extension}'. Supported: PDF, DOCX, TXT.")


class NoTextExtractedError(DocumentEngineError):
    def __init__(self):
        super().__init__("No text could be extracted from this document.")


class DocumentTooLargeError(DocumentEngineError):
    def __init__(self, char_count: int, max_chars: int):
        self.char_count = char_count
        self.max_chars = max_chars
        super().__init__(f"Document has {char_count} characters, exceeding the maximum of {max_chars}.")
