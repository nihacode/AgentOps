from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


# Test that a new agent can be registered.
def test_register_agent():
    response = client.post(
        "/agents/",
        json={
            "name": "Automated Test Agent",
            "description": "Agent created during pytest testing",
            "agent_type": "test"
        }
    )

    assert response.status_code in (200, 201)

    data = response.json()

    assert data["name"] == "Automated Test Agent"
    assert data["status"] == "active"
    assert "id" in data


# Test that all registered agents can be retrieved.
def test_get_all_agents():
    response = client.get("/agents/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# Test that an existing agent can be retrieved by ID.
def test_get_agent_by_id():
    create_response = client.post(
        "/agents/",
        json={
            "name": "Retrieval Test Agent",
            "description": "Testing agent retrieval",
            "agent_type": "test"
        }
    )

    agent_id = create_response.json()["id"]

    response = client.get(f"/agents/{agent_id}")

    assert response.status_code == 200
    assert response.json()["id"] == agent_id


# Test that invalid agent input is rejected.
def test_invalid_agent_name():
    response = client.post(
        "/agents/",
        json={
            "name": "AB",
            "description": "Invalid test agent",
            "agent_type": "test"
        }
    )

    assert response.status_code == 422


# Test that an unknown agent ID returns not found.
def test_unknown_agent():
    response = client.get(
        "/agents/00000000-0000-0000-0000-000000000000"
    )

    assert response.status_code == 404
