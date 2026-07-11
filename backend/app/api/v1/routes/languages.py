"""Endpoint exposing the languages IndicBridge supports."""

from fastapi import APIRouter, Depends

from app.api.v1.dependencies import get_list_supported_languages_use_case
from app.api.v1.schemas.language_schema import LanguageResponse
from app.application.use_cases.list_supported_languages import ListSupportedLanguagesUseCase

router = APIRouter(tags=["Languages"])


@router.get("/languages", response_model=list[LanguageResponse], summary="List all supported languages")
async def get_supported_languages(
    use_case: ListSupportedLanguagesUseCase = Depends(get_list_supported_languages_use_case),
) -> list[LanguageResponse]:
    languages = use_case.execute()
    return [
        LanguageResponse(code=language.code, display_name=language.display_name, native_name=language.native_name)
        for language in languages
    ]
