"""FastAPI dependency providers wiring API routes to application use cases.

Keeping this wiring in one place means routes never construct their own
infrastructure objects, and swapping an implementation (e.g. a different
database) only requires changes here.
"""

from fastapi import Request

from app.application.use_cases.check_system_health import CheckSystemHealthUseCase
from app.application.use_cases.list_supported_languages import ListSupportedLanguagesUseCase
from app.infrastructure.database.mongo_client import MongoClientManager
from app.translation.translator import TranslationService
from app.translation.translator import get_translation_service as _get_translation_service


def get_mongo_client_manager(request: Request) -> MongoClientManager:
    return request.app.state.mongo_client_manager


def get_check_system_health_use_case(request: Request) -> CheckSystemHealthUseCase:
    return CheckSystemHealthUseCase(mongo_client_manager=get_mongo_client_manager(request))


def get_list_supported_languages_use_case() -> ListSupportedLanguagesUseCase:
    return ListSupportedLanguagesUseCase()


def get_translation_service() -> TranslationService:
    return _get_translation_service()
