"""Use case: retrieve all languages supported by the platform."""

from app.application.dto.language_dto import LanguageDTO
from app.domain.entities.language import list_languages


class ListSupportedLanguagesUseCase:
    def execute(self) -> list[LanguageDTO]:
        return [
            LanguageDTO(
                code=language.code.value,
                display_name=language.display_name,
                native_name=language.native_name,
            )
            for language in list_languages()
        ]
