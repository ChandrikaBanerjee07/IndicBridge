"""Aggregates all v1 route modules into a single router mounted by main.py."""

from fastapi import APIRouter

from app.api.v1.routes import analytics, benchmark, documents, health, languages, speech, translation, vision

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(languages.router)
api_router.include_router(translation.router)
api_router.include_router(speech.router)
api_router.include_router(vision.router)
api_router.include_router(documents.router)
api_router.include_router(analytics.router)
api_router.include_router(benchmark.router)
