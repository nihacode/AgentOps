# - llm_service.py → Calls Gemini.
# - llm_monitoring_service.py → Stores LLM events.
# - analytics_service.py → Calculates statistics from those events.
# This makes AgentOps easier to maintain and expand.

# Latency is the time it takes to get a response after sending a request


# Analytics service calculates statistics from recorded LLM events.

from backend.services.llm_monitoring_service import llm_events


# Store model-specific pricing in USD per million tokens.
MODEL_PRICING = {
    "gemini-3.5-flash-lite": {
        "input": 0.10,
        "output": 0.40
    }
}


# Calculate estimated cost using input and output token usage.
def calculate_llm_cost(model, input_tokens, output_tokens):

    # Retrieve the pricing information for the requested model.
    pricing = MODEL_PRICING.get(model)

    # Return None when pricing is unavailable rather than inventing a cost.
    if pricing is None:
        return None

    input_cost = (
        input_tokens * pricing["input"] / 1_000_000
    )

    output_cost = (
        output_tokens * pricing["output"] / 1_000_000
    )

    return round(input_cost + output_cost, 8)


# Build detailed performance statistics for a provider or model.
def build_breakdown(events, group_field):

    breakdown = {}

    for event in events:
        # Dynamically retrieve the provider or model name.
        key = getattr(event, group_field)

        # Initialize statistics for a new provider or model.
        if key not in breakdown:
            breakdown[key] = {
                "requests": 0,
                "successful_requests": 0,
                "failed_requests": 0,
                "total_latency_ms": 0,
                "total_tokens": 0
            }

        stats = breakdown[key]

        # Update request and performance statistics.
        stats["requests"] += 1
        stats["total_latency_ms"] += event.latency_ms
        stats["total_tokens"] += (
            event.input_tokens + event.output_tokens
        )

        if event.status == "success":
            stats["successful_requests"] += 1
        else:
            stats["failed_requests"] += 1

    # Calculate average latency for each provider or model.
    for stats in breakdown.values():
        stats["average_latency_ms"] = round(
            stats["total_latency_ms"] / stats["requests"], 2
        )

        # Remove the intermediate latency sum.
        del stats["total_latency_ms"]

    return breakdown


# Calculate aggregate statistics from all recorded LLM events.
def get_llm_analytics():
    # Calculate estimated cost for all recorded LLM events.
    total_estimated_cost = sum(
        calculate_llm_cost(
            event.model,
            event.input_tokens,
            event.output_tokens,
        ) or 0
        for event in llm_events
    )

    # Identify events whose model pricing is not configured.
    unpriced_requests = sum(
        1 for event in llm_events
        if calculate_llm_cost(
            event.model,
            event.input_tokens,
            event.output_tokens,
        ) is None
    )

    total_requests = len(llm_events)

    # Count successful and failed requests separately.
    successful_requests = sum(
        1 for event in llm_events if event.status == "success"
    )

    failed_requests = sum(
        1 for event in llm_events if event.status == "failure"
    )

    # Calculate success and failure percentages safely.
    success_rate = (
        successful_requests / total_requests * 100
        if total_requests > 0 else 0
    )

    failure_rate = (
        failed_requests / total_requests * 100
        if total_requests > 0 else 0
    )

    # Calculate average response time across all requests.
    average_latency = (
        sum(event.latency_ms for event in llm_events) / total_requests
        if total_requests > 0 else 0
    )

    # Calculate total input and output token consumption.
    total_input_tokens = sum(
        event.input_tokens for event in llm_events
    )

    total_output_tokens = sum(
        event.output_tokens for event in llm_events
    )

    # Generate detailed provider and model performance reports.
    provider_breakdown = build_breakdown(
        llm_events, "provider"
    )

    model_breakdown = build_breakdown(
        llm_events, "model"
    )

    # Return all calculated metrics in one response.
    return {
        "total_estimated_cost_usd": round(total_estimated_cost, 8),
        "unpriced_requests": unpriced_requests,
        "total_requests": total_requests,
        "successful_requests": successful_requests,
        "failed_requests": failed_requests,
        "success_rate": round(success_rate, 2),
        "failure_rate": round(failure_rate, 2),
        "average_latency_ms": round(average_latency, 2),
        "total_input_tokens": total_input_tokens,
        "total_output_tokens": total_output_tokens,
        "total_tokens": total_input_tokens + total_output_tokens,
        "provider_breakdown": provider_breakdown,
        "model_breakdown": model_breakdown
    }
