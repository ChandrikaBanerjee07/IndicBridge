def test_health_check_returns_200(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200

    body = response.json()
    assert body["api"] == "healthy"
    assert body["mongodb"] in {"healthy", "unhealthy"}
    assert body["translation_engine"] in {"idle", "partial", "loaded"}
    assert isinstance(body["models_loaded"], int)
    assert body["cache_size"] == 512
    assert body["device"] in {"cpu", "cuda"}
