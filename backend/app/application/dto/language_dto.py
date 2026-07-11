"""Data Transfer Objects for the application layer.

DTOs decouple the API layer from domain entities so that changes to the
domain model don't ripple directly into HTTP response shapes.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class LanguageDTO:
    code: str
    display_name: str
    native_name: str
