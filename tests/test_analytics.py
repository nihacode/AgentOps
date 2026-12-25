from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


# Test that the health endpoint reports the application is running.
def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200


# Test that the analytics endpoint responds successfully.
def test_analytics_endpoint():
    response = client.get("/llm-events/analytics")

    assert response.status_code == 200

    data = response.json()

    # Verify that the main analytics metrics are present.
    expected_fields = [
        "total_requests",
        "successful_requests",
        "failed_requests",
        "success_rate",
        "failure_rate",
        "average_latency_ms",
        "total_input_tokens",
        "total_output_tokens",
        "total_tokens",
        "provider_breakdown",
        "model_breakdown"
    ]

    for field in expected_fields:
        assert field in data


# Test that the LLM events endpoint returns a list.
def test_get_llm_events():
    response = client.get("/llm-events/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)
