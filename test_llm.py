from backend.services.llm_service import generate_response
from backend.services.llm_monitoring_service import get_all_llm_events


print("Testing AgentOps LLM Observability...")

# Send one prompt to Gemini and automatically record its LLM event.
result = generate_response(
    "Explain what an AI agent is in two short sentences."
)

print("\nAI RESPONSE:")
print(result["text"])

print("\nREQUEST METRICS:")
print("Event ID:", result["event_id"])
print("Input tokens:", result["input_tokens"])
print("Output tokens:", result["output_tokens"])
print("Latency (ms):", result["latency_ms"])

# Retrieve stored events to verify that monitoring worked.
events = get_all_llm_events()

print("\nMONITORING:")
print("Total LLM events:", len(events))

# Display the most recently recorded event.
if events:
    latest_event = events[-1]

    print("Provider:", latest_event.provider)
    print("Model:", latest_event.model)
    print("Status:", latest_event.status)
    print("Timestamp:", latest_event.timestamp)
