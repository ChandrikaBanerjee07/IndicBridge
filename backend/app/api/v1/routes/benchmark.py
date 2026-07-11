"""Benchmark endpoints: performance (latency/memory/CPU) and model comparison (Modules 7 & 8)."""

from fastapi import APIRouter
from starlette.concurrency import run_in_threadpool

from app.benchmark.compare import run_translation_comparison
from app.benchmark.performance import run_performance_benchmark
from app.benchmark.schemas import ComparisonRequest, PerformanceBenchmarkResponse, TranslationComparisonResponse

router = APIRouter(prefix="/benchmark", tags=["Benchmark"])


@router.post(
    "/performance", response_model=PerformanceBenchmarkResponse, summary="Run a latency/memory/CPU benchmark"
)
async def post_performance_benchmark() -> PerformanceBenchmarkResponse:
    result = await run_in_threadpool(run_performance_benchmark)
    return PerformanceBenchmarkResponse(**result)


@router.post(
    "/compare",
    response_model=TranslationComparisonResponse,
    summary="Compare IndicTrans2 vs Google Translate (optional, requires GOOGLE_TRANSLATE_API_KEY)",
)
async def post_compare(payload: ComparisonRequest) -> TranslationComparisonResponse:
    result = await run_in_threadpool(
        run_translation_comparison, payload.text, payload.source_language, payload.target_language
    )
    return TranslationComparisonResponse(**result)
