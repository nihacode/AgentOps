from datetime import datetime, timezone
from uuid import uuid4
from unittest.mock import MagicMock, patch

from backend.services.evaluation_comparison_service import (
    compare_evaluations,
)


def create_evaluation(method, relevance, completeness, clarity, overall):
    evaluation = MagicMock()

    evaluation.id = uuid4()
    evaluation.execution_id = uuid4()
    evaluation.evaluation_method = method
    evaluation.relevance_score = relevance
    evaluation.completeness_score = completeness
    evaluation.clarity_score = clarity
    evaluation.overall_score = overall
    evaluation.evaluated_at = datetime.now(timezone.utc)

    return evaluation


@patch("backend.services.evaluation_comparison_service.SessionLocal")
def test_compare_both_evaluations(mock_session_local):
    execution_id = uuid4()

    rule = create_evaluation("rule_based", 6, 8, 7, 7)
    judge = create_evaluation("llm_judge", 9, 9, 10, 9)

    mock_db = MagicMock()
    mock_session_local.return_value = mock_db

    mock_db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [
        judge,
        rule,
    ]

    result = compare_evaluations(execution_id)

    assert result is not None
    assert result["score_differences"]["relevance_score"] == 3
    assert result["score_differences"]["completeness_score"] == 1
    assert result["score_differences"]["clarity_score"] == 3
    assert result["score_differences"]["overall_score"] == 2

    mock_db.close.assert_called_once()


@patch("backend.services.evaluation_comparison_service.SessionLocal")
def test_missing_rule_based_evaluation(mock_session_local):
    judge = create_evaluation("llm_judge", 9, 9, 9, 9)

    mock_db = MagicMock()
    mock_session_local.return_value = mock_db

    mock_db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [
        judge
    ]

    result = compare_evaluations(uuid4())

    assert result is None
    mock_db.close.assert_called_once()


@patch("backend.services.evaluation_comparison_service.SessionLocal")
def test_missing_llm_judge_evaluation(mock_session_local):
    rule = create_evaluation("rule_based", 6, 7, 8, 7)

    mock_db = MagicMock()
    mock_session_local.return_value = mock_db

    mock_db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [
        rule
    ]

    result = compare_evaluations(uuid4())

    assert result is None
    mock_db.close.assert_called_once()


@patch("backend.services.evaluation_comparison_service.SessionLocal")
def test_no_evaluations(mock_session_local):
    mock_db = MagicMock()
    mock_session_local.return_value = mock_db

    mock_db.query.return_value.filter.return_value.order_by.return_value.all.return_value = []

    result = compare_evaluations(uuid4())

    assert result is None
    mock_db.close.assert_called_once()


@patch("backend.services.evaluation_comparison_service.SessionLocal")
def test_latest_evaluations_are_selected(mock_session_local):
    execution_id = uuid4()

    old_rule = create_evaluation("rule_based", 5, 5, 5, 5)
    latest_rule = create_evaluation("rule_based", 7, 7, 7, 7)

    old_judge = create_evaluation("llm_judge", 6, 6, 6, 6)
    latest_judge = create_evaluation("llm_judge", 9, 9, 9, 9)

    mock_db = MagicMock()
    mock_session_local.return_value = mock_db

    mock_db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [
        latest_judge,
        latest_rule,
        old_judge,
        old_rule,
    ]

    result = compare_evaluations(execution_id)

    assert result["rule_based_evaluation_id"] == latest_rule.id
    assert result["llm_judge_evaluation_id"] == latest_judge.id
    assert result["score_differences"]["overall_score"] == 2

    mock_db.close.assert_called_once()
