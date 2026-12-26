# Tests for the AgentOps evaluation service.

from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4
from unittest.mock import MagicMock

import pytest

from backend.models.db_models import EvaluationDB
from backend.services import evaluation_service


# Test keyword extraction.
def test_extract_keywords():
    result = evaluation_service.extract_keywords(
        "Explain the benefits of Python for data analysis"
    )

    assert "python" in result
    assert "benefits" in result
    assert "analysis" in result
    assert "the" not in result


# Test relevance using keyword overlap.
def test_calculate_relevance():
    score = evaluation_service.calculate_relevance(
        "Explain Python programming",
        "Python is a popular programming language."
    )

    assert score == 6.67


# Test relevance when the response is empty.
def test_calculate_relevance_empty_response():
    score = evaluation_service.calculate_relevance(
        "Explain Python programming",
        ""
    )

    assert score == 0.0


# Test relevance when the task has no meaningful keywords.
def test_calculate_relevance_no_task_keywords():
    score = evaluation_service.calculate_relevance(
        "the and is",
        "This is a response."
    )

    assert score == 5.0


# Test completeness for an empty response.
def test_calculate_completeness_empty():
    assert evaluation_service.calculate_completeness("") == 0.0


# Test completeness for a very short response.
def test_calculate_completeness_short():
    assert evaluation_service.calculate_completeness(
        "Python is useful."
    ) == 2.0


# Test completeness for a longer response.
def test_calculate_completeness_long():
    result = " ".join(["Python"] * 45)

    assert evaluation_service.calculate_completeness(result) == 8.0


# Test clarity for an empty response.
def test_calculate_clarity_empty():
    assert evaluation_service.calculate_clarity("") == 0.0


# Test clarity for a response with short sentences.
def test_calculate_clarity_short_sentences():
    score = evaluation_service.calculate_clarity(
        "Python is useful. It is easy to learn."
    )

    assert score == 10.0


# Test clarity when there is no sentence-ending punctuation.
def test_calculate_clarity_without_sentence_punctuation():
    assert evaluation_service.calculate_clarity(
        "Python is useful"
    ) == 3.0


# Create a mock execution for service tests.
def make_execution(status="completed"):
    return SimpleNamespace(
        id=uuid4(),
        task="Explain Python programming",
        result="Python is a popular programming language.",
        status=status
    )


# Test successful evaluation and database persistence.
def test_evaluate_execution_success(monkeypatch):
    execution = make_execution()
    db = MagicMock()

    db.query.return_value.filter.return_value.first.return_value = execution

    monkeypatch.setattr(
        evaluation_service,
        "SessionLocal",
        lambda: db
    )

    response = evaluation_service.evaluate_execution(execution.id)

    assert response.execution_id == execution.id
    assert 0 <= response.relevance_score <= 10
    assert 0 <= response.completeness_score <= 10
    assert 0 <= response.clarity_score <= 10
    assert 0 <= response.overall_score <= 10

    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()

    saved_evaluation = db.add.call_args[0][0]

    assert isinstance(saved_evaluation, EvaluationDB)
    assert saved_evaluation.execution_id == execution.id
    assert saved_evaluation.id is not None


# Test evaluation when the execution does not exist.
def test_evaluate_execution_not_found(monkeypatch):
    db = MagicMock()

    db.query.return_value.filter.return_value.first.return_value = None

    monkeypatch.setattr(
        evaluation_service,
        "SessionLocal",
        lambda: db
    )

    with pytest.raises(ValueError, match="Execution not found"):
        evaluation_service.evaluate_execution(uuid4())

    db.rollback.assert_called_once()
    db.add.assert_not_called()


# Test that an incomplete execution cannot be evaluated.
def test_evaluate_execution_not_completed(monkeypatch):
    execution = make_execution(status="running")
    db = MagicMock()

    db.query.return_value.filter.return_value.first.return_value = execution

    monkeypatch.setattr(
        evaluation_service,
        "SessionLocal",
        lambda: db
    )

    with pytest.raises(
        ValueError,
        match="Only completed executions can be evaluated"
    ):
        evaluation_service.evaluate_execution(execution.id)

    db.rollback.assert_called_once()
    db.add.assert_not_called()


# Test retrieving all evaluations.
def test_get_all_evaluations(monkeypatch):
    execution_id = uuid4()

    evaluation = SimpleNamespace(
        id=uuid4(),
        execution_id=execution_id,
        relevance_score=8.0,
        completeness_score=6.0,
        clarity_score=9.0,
        overall_score=7.67,
        feedback="Test feedback",
        evaluated_at=datetime.now(timezone.utc)
    )

    db = MagicMock()

    (
        db.query.return_value
        .order_by.return_value
        .all.return_value
    ) = [evaluation]

    monkeypatch.setattr(
        evaluation_service,
        "SessionLocal",
        lambda: db
    )

    results = evaluation_service.get_all_evaluations()

    assert len(results) == 1
    assert results[0].execution_id == execution_id
    assert results[0].overall_score == 7.67


# Test retrieving one evaluation by ID.
def test_get_evaluation_by_id(monkeypatch):
    evaluation_id = uuid4()

    evaluation = SimpleNamespace(
        id=evaluation_id,
        execution_id=uuid4(),
        relevance_score=8.0,
        completeness_score=7.0,
        clarity_score=9.0,
        overall_score=8.0,
        feedback="Test feedback",
        evaluated_at=datetime.now(timezone.utc)
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = evaluation

    monkeypatch.setattr(
        evaluation_service,
        "SessionLocal",
        lambda: db
    )

    result = evaluation_service.get_evaluation_by_id(evaluation_id)

    assert result is not None
    assert result.id == evaluation_id


# Test retrieving an evaluation that does not exist.
def test_get_evaluation_by_id_not_found(monkeypatch):
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    monkeypatch.setattr(
        evaluation_service,
        "SessionLocal",
        lambda: db
    )

    result = evaluation_service.get_evaluation_by_id(uuid4())

    assert result is None
