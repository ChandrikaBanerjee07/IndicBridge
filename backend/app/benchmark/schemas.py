"""Pydantic response contracts for the benchmark module."""

from pydantic import BaseModel, Field


class LatencySample(BaseModel):
    source_language: str
    target_language: str
    text_length: int
    latency_ms: float


class PerformanceBenchmarkResponse(BaseModel):
    samples: list[LatencySample]
    average_latency_ms: float
    min_latency_ms: float
    max_latency_ms: float
    memory_before_mb: float
    memory_after_mb: float
    memory_delta_mb: float
    average_cpu_percent: float
    device: str
    total_time_ms: int


class ComparisonRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)
    source_language: str
    target_language: str


class ComparisonResult(BaseModel):
    engine: str
    translated_text: str | None
    latency_ms: float | None
    available: bool
    error: str | None = None


class TranslationComparisonResponse(BaseModel):
    source_language: str
    target_language: str
    original_text: str
    results: list[ComparisonResult]
