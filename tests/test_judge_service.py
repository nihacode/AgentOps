from unittest.mock import MagicMock, patch

import pytest

from backend.models.judge import JudgeResult
from backend.services.judge_service import (
    evaluate_with_llm_judge,
    parse_judge_response,
)


def test_parse_judge_response():
    response = """
    {
        "relevance_score": 9,
        "completeness_score": 8,
        "clarity_score": 9,
        "accuracy_score": 8,
        "overall_score": 8.5,
        "relevance_reason": "Directly addresses the task.",
        "completeness_reason": "Covers most requirements.",
        "clarity_reason": "Easy to understand.",
        "accuracy_reason": "No obvious factual errors.",
        "feedback": "A strong response."
    }
    """

    result = parse_judge_response(response)

    assert isinstance(result, JudgeResult)
    assert result.overall_score == 8.5


def test_parse_invalid_json():
    with pytest.raises(ValueError):
        parse_judge_response("not valid json")


def test_parse_score_out_of_range():
    response = """
    {
        "relevance_score": 15,
        "completeness_score": 8,
        "clarity_score": 9,
        "accuracy_score": 8,
        "overall_score": 8,
        "relevance_reason": "Reason",
        "completeness_reason": "Reason",
        "clarity_reason": "Reason",
        "accuracy_reason": "Reason",
        "feedback": "Feedback"
    }
    """

    with pytest.raises(ValueError):
        parse_judge_response(response)


def test_empty_task():
    with pytest.raises(ValueError):
        evaluate_with_llm_judge("", "Some response")


def test_empty_result():
    with pytest.raises(ValueError):
        evaluate_with_llm_judge("Some task", "")


@patch("backend.services.judge_service.get_judge_client")
def test_successful_judge_evaluation(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_client.models.generate_content.return_value.text = """
    {
        "relevance_score": 9,
        "completeness_score": 8,
        "clarity_score": 9,
        "accuracy_score": 8,
        "overall_score": 8.5,
        "relevance_reason": "Relevant.",
        "completeness_reason": "Complete.",
        "clarity_reason": "Clear.",
        "accuracy_reason": "Accurate.",
        "feedback": "Good response."
    }
    """

    result = evaluate_with_llm_judge(
        "Explain what an API is.",
        "An API allows software systems to communicate."
    )

    assert result.overall_score == 8.5
    mock_client.models.generate_content.assert_called_once()
