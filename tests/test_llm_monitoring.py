from datetime import datetime, timezone
from uuid import uuid4

from backend.models.llm_event import LLMEvent
from backend.services.analytics_service import (
    calculate_llm_cost,
    build_breakdown
)


# Create sample LLM events for isolated analytics tests.
def create_test_event(
    provider="gemini",
    model="gemini-3.5-flash-lite",
    input_tokens=100,
    output_tokens=200,
    latency_ms=500,
    status="success"
):
    return LLMEvent(
        id=uuid4(),
        provider=provider,
        model=model,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        latency_ms=latency_ms,
        status=status,
        timestamp=datetime.now(timezone.utc)
    )


# Test estimated cost calculation.
def test_calculate_llm_cost():
    cost = calculate_llm_cost(
        "gemini-3.5-flash-lite",
        1_000_000,
        1_000_000
    )

    assert cost == 0.5


# Test that unknown model pricing returns None.
def test_unknown_model_cost():
    cost = calculate_llm_cost(
        "unknown-model",
        100,
        200
    )

    assert cost is None


# Test provider breakdown statistics.
def test_provider_breakdown():
    events = [
        create_test_event(),
        create_test_event(status="failure")
    ]

    result = build_breakdown(events, "provider")

    assert result["gemini"]["requests"] == 2
    assert result["gemini"]["successful_requests"] == 1
    assert result["gemini"]["failed_requests"] == 1
    assert result["gemini"]["total_tokens"] == 600


# Test model breakdown statistics.
def test_model_breakdown():
    events = [
        create_test_event(),
        create_test_event()
    ]

    result = build_breakdown(events, "model")

    assert result["gemini-3.5-flash-lite"]["requests"] == 2
    assert result["gemini-3.5-flash-lite"]["average_latency_ms"] == 500
