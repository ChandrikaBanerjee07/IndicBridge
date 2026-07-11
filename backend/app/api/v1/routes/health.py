"""Health-check endpoint used by uptime monitors and deployment platforms."""

from fastapi import APIRouter, Depends

from app.api.v1.dependencies import get_check_system_health_use_case
from app.api.v1.schemas.health_schema import HealthResponse
from app.application.use_cases.check_system_health import CheckSystemHealthUseCase

router = APIRouter(tags=["Health"])


@router.get(
    "/health", response_model=HealthResponse, summary="Check API, database, and translation-engine health"
)
async def get_health(
    use_case: CheckSystemHealthUseCase = Depends(get_check_system_health_use_case),
) -> HealthResponse:
    result = await use_case.execute()
    return HealthResponse(
        api=result.api,
        mongodb=result.mongodb,
        translation_engine=result.translation_engine,
        models_loaded=result.models_loaded,
        cache_size=result.cache_size,
        device=result.device,
    )
