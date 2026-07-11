"""MongoDB connection lifecycle management.

Wraps the Motor async client behind a small manager so the rest of the
codebase depends on this abstraction rather than on Motor directly
(Dependency Inversion). A single instance is created at app startup and
stored on `app.state`, then reused across requests.
"""

import logging

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

logger = logging.getLogger(__name__)


class MongoClientManager:
    def __init__(self, uri: str, db_name: str):
        self._uri = uri
        self._db_name = db_name
        self._client: AsyncIOMotorClient | None = None

    def connect(self) -> None:
        self._client = AsyncIOMotorClient(self._uri, serverSelectionTimeoutMS=5000)
        logger.info("MongoDB client initialized for database '%s'", self._db_name)

    def disconnect(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None
            logger.info("MongoDB client connection closed")

    @property
    def database(self) -> AsyncIOMotorDatabase:
        if self._client is None:
            raise RuntimeError("MongoDB client is not connected. Call connect() first.")
        return self._client[self._db_name]

    async def ping(self) -> bool:
        if self._client is None:
            return False
        try:
            await self._client.admin.command("ping")
            return True
        except Exception:
            logger.exception("MongoDB ping failed")
            return False
