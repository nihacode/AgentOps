
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest

from backend.services.llm_service import generate_response, MODEL_NAME


@patch("backend.services.llm_service.record_llm_event")
@patch("backend.services.llm_service.client")
def test_generate_response_success(mock_client, mock_record_event):
    # Simulate Gemini's response and token usage.
    mock_response = MagicMock()
    mock_response.text = "This is a test response."

    mock_response.usage_metadata.prompt_token_count = 15
    mock_response.usage_metadata.candidates_token_count = 25

    mock_client.models.generate_content.return_value = mock_response

    agent_id = uuid4()
    execution_id = uuid4()

    result = generate_response(
        prompt="Explain AI agents",
        agent_id=agent_id,
        execution_id=execution_id
    )

    assert result["text"] == "This is a test response."
    assert result["input_tokens"] == 15
    assert result["output_tokens"] == 25
    assert result["event_id"] is not None
    assert result["latency_ms"] >= 0

    mock_client.models.generate_content.assert_called_once_with(
        model=MODEL_NAME,
        contents="Explain AI agents"
    )

    mock_record_event.assert_called_once()

    recorded_event = mock_record_event.call_args[0][0]
    assert recorded_event.status == "success"
    assert recorded_event.provider == "gemini"
    assert recorded_event.agent_id == agent_id
    assert recorded_event.execution_id == execution_id


@patch("backend.services.llm_service.record_llm_event")
@patch("backend.services.llm_service.client")
def test_generate_response_api_failure(mock_client, mock_record_event):
    # Simulate a Gemini API failure.
    mock_client.models.generate_content.side_effect = Exception(
        "Simulated Gemini API failure"
    )

    with pytest.raises(Exception, match="Simulated Gemini API failure"):
        generate_response(prompt="Test failing request")

    mock_record_event.assert_called_once()

    recorded_event = mock_record_event.call_args[0][0]

    assert recorded_event.status == "failure"
    assert recorded_event.provider == "gemini"
    assert recorded_event.input_tokens == 0
    assert recorded_event.output_tokens == 0
    assert recorded_event.error_type == "Exception"
    assert recorded_event.error_message == "Simulated Gemini API failure"


@patch("backend.services.llm_service.record_llm_event")
@patch("backend.services.llm_service.client")
def test_generate_response_missing_usage_metadata(
    mock_client,
    mock_record_event
):
    # Simulate a response without token usage metadata.
    mock_response = MagicMock()
    mock_response.text = "Response without usage information."
    mock_response.usage_metadata = None

    mock_client.models.generate_content.return_value = mock_response

    result = generate_response(prompt="Test missing usage")

    assert result["text"] == "Response without usage information."
    assert result["input_tokens"] == 0
    assert result["output_tokens"] == 0

    recorded_event = mock_record_event.call_args[0][0]
    assert recorded_event.input_tokens == 0
    assert recorded_event.output_tokens == 0


@patch("backend.services.llm_service.record_llm_event")
@patch("backend.services.llm_service.client")
def test_generate_response_event_recording_failure(
    mock_client,
    mock_record_event
):
    # Simulate Gemini succeeding but PostgreSQL event recording failing.
    mock_response = MagicMock()
    mock_response.text = "Gemini response."
    mock_response.usage_metadata.prompt_token_count = 10
    mock_response.usage_metadata.candidates_token_count = 20

    mock_client.models.generate_content.return_value = mock_response

    # The first event recording fails; the failure-event recording succeeds.
    mock_record_event.side_effect = [
        Exception("Database recording failure"),
        None
    ]

    with pytest.raises(Exception, match="Database recording failure"):
        generate_response(prompt="Test recording failure")

    assert mock_record_event.call_count == 2

    failed_event = mock_record_event.call_args_list[1][0][0]
    assert failed_event.status == "failure"
    assert failed_event.error_message == "Database recording failure"
