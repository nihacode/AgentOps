from unittest.mock import patch, MagicMock
from uuid import uuid4

from backend.models.agent import AgentResponse
from backend.models.execution import ExecutionCreate
from backend.services.execution_service import (
    start_execution,
    get_all_executions,
    get_execution_by_id
)


# Create a sample registered agent.
def create_test_agent():
    return AgentResponse(
        id=uuid4(),
        name="Execution Test Agent",
        description="Testing execution service",
        agent_type="test",
        status="active",
        created_at="2026-12-25T10:00:00+00:00"
    )


# Test successful execution with Gemini mocked.
@patch("backend.services.execution_service.SessionLocal")
@patch("backend.services.execution_service.generate_response")
@patch("backend.services.execution_service.get_agent_by_id")
def test_successful_execution(
    mock_get_agent,
    mock_generate,
    mock_session
):
    agent = create_test_agent()
    mock_get_agent.return_value = agent

    mock_generate.return_value = {
        "text": "Task completed successfully",
        "event_id": uuid4(),
        "input_tokens": 10,
        "output_tokens": 20,
        "latency_ms": 500
    }

    db = MagicMock()
    mock_session.return_value = db

    # Simulate PostgreSQL assigning an ID to the new execution.
    def assign_execution_id(execution):
        if execution.id is None:
            execution.id = uuid4()

    db.add.side_effect = assign_execution_id

    # Simulate refreshing the execution from PostgreSQL.
    def refresh_execution(execution):
        return None

    db.refresh.side_effect = refresh_execution

    result = start_execution(
        agent.id,
        ExecutionCreate(task="Test execution")
    )

    assert result.status == "completed"
    assert result.result == "Task completed successfully"
    mock_generate.assert_called_once()
    db.commit.assert_called()


# Test execution with an unknown agent.
@patch("backend.services.execution_service.get_agent_by_id")
def test_execution_unknown_agent(mock_get_agent):
    mock_get_agent.return_value = None

    result = start_execution(
        uuid4(),
        ExecutionCreate(task="Test task")
    )

    assert result is None


# Test retrieving all executions.
@patch("backend.services.execution_service.SessionLocal")
def test_get_all_executions(mock_session):
    db = MagicMock()
    mock_session.return_value = db

    db.query.return_value.all.return_value = []

    result = get_all_executions()

    assert result == []
    db.close.assert_called_once()


# Test retrieving an unknown execution.
@patch("backend.services.execution_service.SessionLocal")
def test_get_unknown_execution(mock_session):
    db = MagicMock()
    mock_session.return_value = db

    db.query.return_value.filter.return_value.first.return_value = None

    result = get_execution_by_id(uuid4())

    assert result is None
    db.close.assert_called_once()
    
    
@patch("backend.services.execution_service.SessionLocal")
@patch("backend.services.execution_service.generate_response")
@patch("backend.services.execution_service.get_agent_by_id")
def test_failed_execution(mock_get_agent, mock_generate, mock_session):
    agent = create_test_agent()
    mock_get_agent.return_value = agent

    # Simulate a Gemini/API failure.
    mock_generate.side_effect = Exception("Simulated Gemini failure")

    db = MagicMock()
    mock_session.return_value = db

    created_execution = None

    def assign_execution_id(execution):
        nonlocal created_execution
        created_execution = execution
        if execution.id is None:
            execution.id = uuid4()

    db.add.side_effect = assign_execution_id

    # Return the same execution when the service looks it up after rollback.
    db.query.return_value.filter.return_value.first.side_effect = (
        lambda: created_execution
    )

    import pytest

    with pytest.raises(Exception, match="Simulated Gemini failure"):
        start_execution(
            agent.id,
            ExecutionCreate(task="Test failing execution")
        )

    assert created_execution.status == "failed"
    assert created_execution.result == "Simulated Gemini failure"
    assert created_execution.completed_at is not None
    db.rollback.assert_called_once()
    db.close.assert_called_once()