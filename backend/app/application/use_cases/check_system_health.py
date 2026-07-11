"""Use case: report the operational health of the platform."""

from dataclasses import dataclass

from app.infrastructure.database.mongo_client import MongoClientManager
from app.translation.config import ModelDirection, get_translation_settings
from app.translation.loader import get_model_loader


@dataclass(frozen=True)
class HealthStatus:
    api: str
    mongodb: str
    translation_engine: str
    models_loaded: int
    cache_size: int
    device: str


class CheckSystemHealthUseCase:
    def __init__(self, mongo_client_manager: MongoClientManager):
        self._mongo_client_manager = mongo_client_manager

    async def execute(self) -> HealthStatus:
        database_connected = await self._mongo_client_manager.ping()

        loader = get_model_loader()
        loaded_count = sum(1 for direction in ModelDirection if loader.is_loaded(direction))
        total_directions = len(ModelDirection)

        if loaded_count == 0:
            translation_engine_status = "idle"
        elif loaded_count == total_directions:
            translation_engine_status = "loaded"
        else:
            translation_engine_status = "partial"

        settings = get_translation_settings()

        return HealthStatus(
            api="healthy",
            mongodb="healthy" if database_connected else "unhealthy",
            translation_engine=translation_engine_status,
            models_loaded=loaded_count,
            cache_size=settings.cache_size,
            device=settings.resolved_device,
        )
