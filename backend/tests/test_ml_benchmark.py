from app.ml.benchmark import run_model_benchmark


def test_benchmark_compares_multiple_classifiers():
    report = run_model_benchmark(samples_per_class=80, random_state=7)
    assert report["test_samples"] == 80
    assert len(report["models"]) == 3
    assert report["models"][0]["accuracy"] >= 0.85
    assert len(report["models"][0]["confusion_matrix"]) == 4


def test_benchmark_endpoint(client, user_headers):
    resp = client.get("/api/ai/benchmark", headers=user_headers)
    assert resp.status_code == 200
    body = resp.json()
    assert "best_model" in body
    assert len(body["models"]) == 3
