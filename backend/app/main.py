"""IndicBridge FastAPI application entrypoint.

Wires together configuration, logging, database lifecycle, and API routes.
Run locally with: uvicorn app.main:app --reload
"""

import sys

# On Windows, a process's stdout/stderr can default to the legacy console
# codepage (cp1252) rather than UTF-8, depending on how it was launched.
# Several ML dependencies (EasyOCR's download progress bar, in particular)
# print Unicode block characters and crash with UnicodeEncodeError under
# that codepage — which looked like a model-load failure until traced back
# to this. Force UTF-8 (with a safety-net replace policy) before anything
# else runs.
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.infrastructure.config.settings import get_settings
from app.infrastructure.database.mongo_client import MongoClientManager
from app.infrastructure.logging.setup import configure_logging
from app.infrastructure.rate_limiter import RateLimiter
from app.translation.process_isolation import shutdown_process_pool

request_logger = logging.getLogger("app.request")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_format)

    mongo_client_manager = MongoClientManager(uri=settings.mongodb_uri, db_name=settings.mongodb_db_name)
    mongo_client_manager.connect()
    app.state.mongo_client_manager = mongo_client_manager

    yield

    mongo_client_manager.disconnect()
    # Prevents the isolated preprocess/postprocess worker process (see
    # app/translation/process_isolation.py) from outliving the server.
    shutdown_process_pool()


def create_app() -> FastAPI:
    settings = get_settings()
    rate_limiter = RateLimiter(requests_per_minute=settings.rate_limit_per_minute)

    app = FastAPI(
        title=settings.app_name,
        description="AI-powered multilingual translation platform for Indian regional languages.",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Starlette makes the *last*-registered middleware the outermost one.
    # CORSMiddleware is added after the custom middlewares below so it wraps
    # everything, including the rate limiter's short-circuited 429 responses —
    # otherwise a browser client sees an opaque CORS failure instead of the
    # actual 429/"slow down" message.
    @app.middleware("http")
    async def rate_limit(request: Request, call_next):
        client_key = request.client.host if request.client else "unknown"
        allowed, remaining, reset_in = rate_limiter.check(client_key)
        if not allowed:
            request_logger.warning(
                "Rate limit exceeded", extra={"client": client_key, "path": request.url.path}
            )
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Please slow down."},
                headers={"Retry-After": str(round(reset_in))},
            )

        response: Response = await call_next(request)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        started_at = time.perf_counter()
        response: Response = await call_next(request)
        elapsed_ms = round((time.perf_counter() - started_at) * 1000, 1)
        request_logger.info(
            "API request",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "response_time_ms": elapsed_ms,
            },
        )
        return response

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix=settings.api_v1_prefix)

    return app


app = create_app()
