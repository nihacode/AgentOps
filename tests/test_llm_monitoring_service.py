
from unittest.mock import MagicMock, patch
from uuid import uuid4
from datetime import datetime, timezone

import pytest

from backend.models.llm_event import LLMEvent
from backend.services.llm_monitoring_service import (
    record_llm_event,
    get_all_llm_events,
    get_llm_event_by_id,
)


def create_test_event():
    return LLMEvent(
        id=uuid4(),
        execution_id=uuid4(),
        agent_id=uuid4(),
        provider="gemini",
        model="gemini-3.5-flash-lite",
        input_tokens=10,
        output_tokens=20,
        latency_ms=500.0,
        status="success",
        error_type=None,
        error_message=None,
        timestamp=datetime.now(timezone.utc),
    )


@patch("backend.services.llm_monitoring_service.SessionLocal")
def test_record_llm_event(mock_session):
    db = MagicMock()
    mock_session.return_value = db

    event = create_test_event()

    result = record_llm_event(event)

    assert result.id == event.id
    assert result.provider == "gemini"
    assert result.model == "gemini-3.5-flash-lite"
    assert result.status == "success"

    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()
    db.close.assert_called_once()


@patch("backend.services.llm_monitoring_service.SessionLocal")
def test_record_llm_event_database_failure(mock_session):
    db = MagicMock()
    mock_session.return_value = db
    db.commit.side_effect = Exception("Database failure")

    event = create_test_event()

    with pytest.raises(Exception, match="Database failure"):
        record_llm_event(event)

    db.rollback.assert_called_once()
    db.close.assert_called_once()


@patch("backend.services.llm_monitoring_service.SessionLocal")
def test_get_all_llm_events(mock_session):
    db = MagicMock()
    mock_session.return_value = db

    event = create_test_event()

    db.query.return_value.all.return_value = [event]

    result = get_all_llm_events()

    assert len(result) == 1
    assert result[0].id == event.id
    assert result[0].provider == "gemini"

    db.close.assert_called_once()


@patch("backend.services.llm_monitoring_service.SessionLocal")
def test_get_all_llm_events_empty(mock_session):
    db = MagicMock()
    mock_session.return_value = db
    db.query.return_value.all.return_value = []

    result = get_all_llm_events()

    assert result == []
    db.close.assert_called_once()


@patch("backend.services.llm_monitoring_service.SessionLocal")
def test_get_llm_event_by_id(mock_session):
    db = MagicMock()
    mock_session.return_value = db

    event = create_test_event()

    db.query.return_value.filter.return_value.first.return_value = event

    result = get_llm_event_by_id(event.id)

    assert result.id == event.id
    assert result.provider == "gemini"

    db.close.assert_called_once()


@patch("backend.services.llm_monitoring_service.SessionLocal")
def test_get_unknown_llm_event(mock_session):
    db = MagicMock()
    mock_session.return_value = db

    db.query.return_value.filter.return_value.first.return_value = None

    result = get_llm_event_by_id(uuid4())

    assert result is None
    db.close.assert_called_once()
