# Communicates with Gemini and records traced LLM interactions.

import os
import time

from dotenv import load_dotenv
from google import genai

from opentelemetry.trace import Status, StatusCode

from backend.models.llm_event import LLMEvent
from backend.services.llm_monitoring_service import record_llm_event
from backend.services.tracing_service import tracer


# Load API credentials from the project .env file.
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from the .env file.")

# Initialize the Gemini client.
client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"


# Send a prompt to Gemini and trace the complete LLM operation.
def generate_response(
    prompt: str,
    agent_id=None,
    execution_id=None
):
    with tracer.start_as_current_span("gemini.generate_response") as span:

        # Attach identifiers and model information to the trace.
        span.set_attribute("llm.provider", "gemini")
        span.set_attribute("llm.model", MODEL_NAME)

        if agent_id:
            span.set_attribute("agent.id", str(agent_id))

        if execution_id:
            span.set_attribute("execution.id", str(execution_id))

        start_time = time.perf_counter()

        try:
            # Send the prompt to Gemini.
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            latency_ms = (
                time.perf_counter() - start_time
            ) * 1000

            # Extract token usage from Gemini's response.
            usage = response.usage_metadata

            input_tokens = (
                usage.prompt_token_count or 0 if usage else 0
            )

            output_tokens = (
                usage.candidates_token_count or 0 if usage else 0
            )

            # Add performance measurements to the trace.
            span.set_attribute("llm.input_tokens", input_tokens)
            span.set_attribute("llm.output_tokens", output_tokens)
            span.set_attribute("llm.latency_ms", latency_ms)
            span.set_attribute("llm.status", "success")

            # Create a successful monitoring event.
            event = LLMEvent(
                agent_id=agent_id,
                execution_id=execution_id,
                provider="gemini",
                model=MODEL_NAME,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                latency_ms=latency_ms,
                status="success"
            )

            # Save the event in PostgreSQL.
            record_llm_event(event)

            return {
                "text": response.text,
                "event_id": event.id,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "latency_ms": round(latency_ms, 2)
            }

        except Exception as error:
            latency_ms = (
                time.perf_counter() - start_time
            ) * 1000

            # Mark this span as failed.
            span.set_status(
                Status(StatusCode.ERROR, str(error))
            )

            span.record_exception(error)
            span.set_attribute("llm.status", "failure")
            span.set_attribute("llm.latency_ms", latency_ms)

            # Create a failed monitoring event.
            event = LLMEvent(
                agent_id=agent_id,
                execution_id=execution_id,
                provider="gemini",
                model=MODEL_NAME,
                input_tokens=0,
                output_tokens=0,
                latency_ms=latency_ms,
                status="failure",
                error_type=type(error).__name__,
                error_message=str(error)
            )

            # Persist the failure event.
            record_llm_event(event)

            raise
