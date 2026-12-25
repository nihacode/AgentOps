from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


# Test that all executions can be retrieved.
def test_get_all_executions():
    response = client.get("/executions")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# Test that an unknown execution ID returns not found.
def test_unknown_execution():
    response = client.get(
        "/executions/00000000-0000-0000-0000-000000000000"
    )

    assert response.status_code == 404


# Test that an execution cannot be created for an unknown agent.
def test_execution_for_unknown_agent():
    response = client.post(
        "/agents/00000000-0000-0000-0000-000000000000/executions",
        json={
            "task": "Test execution with an unknown agent"
        }
    )

    assert response.status_code == 404
