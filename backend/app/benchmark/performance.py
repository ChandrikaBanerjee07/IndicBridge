"""Performance benchmarking: latency, memory, and CPU usage across sample translations (Module 8).

Uses `run_inference` directly (bypassing TranslationService's cache) so every
benchmark run measures genuine model inference cost rather than a cache hit.
"""

import time

import psutil

from app.translation.config import get_translation_settings, resolve_model_direction
from app.translation.inference import run_inference

_SAMPLE_SENTENCES: dict[str, str] = {
    "en": "The weather is beautiful today and I am going for a walk.",
    "hi": "आज मौसम बहुत सुंदर है और मैं टहलने जा रहा हूँ।",
    "ta": "இன்று வானிலை மிக அழகாக உள்ளது, நான் நடைபயிற்சிக்கு செல்கிறேன்.",
    "bn": "আজ আবহাওয়া খুব সুন্দর এবং আমি হাঁটতে যাচ্ছি।",
}

_DEFAULT_PAIRS: list[tuple[str, str]] = [("en", "hi"), ("bn", "ta"), ("hi", "en")]


def run_performance_benchmark(pairs: list[tuple[str, str]] | None = None) -> dict:
    pairs = pairs or _DEFAULT_PAIRS
    process = psutil.Process()
    settings = get_translation_settings()

    memory_before_mb = process.memory_info().rss / (1024 * 1024)
    process.cpu_percent(interval=None)  # prime the counter; first real read follows a sample

    latency_samples = []
    cpu_samples: list[float] = []
    started_at = time.perf_counter()

    for source_lang, target_lang in pairs:
        text = _SAMPLE_SENTENCES.get(source_lang, _SAMPLE_SENTENCES["en"])
        direction = resolve_model_direction(source_lang, target_lang)

        t0 = time.perf_counter()
        run_inference(text, source_lang, target_lang, direction)
        latency_ms = (time.perf_counter() - t0) * 1000

        latency_samples.append(
            {
                "source_language": source_lang,
                "target_language": target_lang,
                "text_length": len(text),
                "latency_ms": round(latency_ms, 2),
            }
        )
        cpu_samples.append(process.cpu_percent(interval=None))

    total_time_ms = round((time.perf_counter() - started_at) * 1000)
    memory_after_mb = process.memory_info().rss / (1024 * 1024)
    latencies = [sample["latency_ms"] for sample in latency_samples]

    return {
        "samples": latency_samples,
        "average_latency_ms": round(sum(latencies) / len(latencies), 2) if latencies else 0.0,
        "min_latency_ms": round(min(latencies), 2) if latencies else 0.0,
        "max_latency_ms": round(max(latencies), 2) if latencies else 0.0,
        "memory_before_mb": round(memory_before_mb, 1),
        "memory_after_mb": round(memory_after_mb, 1),
        "memory_delta_mb": round(memory_after_mb - memory_before_mb, 1),
        "average_cpu_percent": round(sum(cpu_samples) / len(cpu_samples), 1) if cpu_samples else 0.0,
        "device": settings.resolved_device,
        "total_time_ms": total_time_ms,
    }
