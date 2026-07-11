from app.benchmark.performance import run_performance_benchmark


def test_run_performance_benchmark_reports_all_samples(monkeypatch):
    monkeypatch.setattr("app.benchmark.performance.run_inference", lambda text, s, t, d: f"[{text}]")

    result = run_performance_benchmark(pairs=[("en", "hi"), ("bn", "ta")])

    assert len(result["samples"]) == 2
    assert result["average_latency_ms"] >= 0
    assert result["min_latency_ms"] <= result["max_latency_ms"]
    assert result["device"] in {"cpu", "cuda"}
    assert "memory_before_mb" in result and "memory_after_mb" in result
